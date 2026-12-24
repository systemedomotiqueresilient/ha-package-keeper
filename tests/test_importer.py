"""Importer une automatisation de l'éditeur dans un package (0.9.0), sans rien écrire."""

from __future__ import annotations

from pathlib import Path

from homeassistant.core import HomeAssistant
import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry
import yaml

from custom_components.package_keeper import importer
from custom_components.package_keeper.const import DOMAIN
from custom_components.package_keeper.importer import from_automation, suggested_name
from custom_components.package_keeper.store import PackageError

# Ce que renvoie l'API de l'éditeur pour une automatisation à l'ancienne syntaxe
EDITOR = {
    "id": "1700000000000",
    "alias": "Extinction forcée",
    "description": "",
    "trigger": [{"platform": "state", "entity_id": "light.essai", "to": "on"}],
    "condition": [],
    "action": [
        {"delay": {"seconds": 15}},
        {"service": "light.turn_off", "target": {"entity_id": "light.essai"}},
    ],
    "mode": "single",
}


def _body(text: str) -> dict:
    return yaml.safe_load(text)


def test_new_id_and_modern_syntax() -> None:
    result = from_automation(EDITOR, name="extinction", mode="include_dir_named", lang="fr", new_id="42")
    assert result["old_id"] == "1700000000000" and result["new_id"] == "42"
    assert result["alias"] == "Extinction forcée" and result["modernized"] == 5
    text = result["text"]
    assert text.startswith("# Importé depuis l'éditeur")
    assert "« Extinction forcée » (id 1700000000000), nouvel id : 42" in text
    auto = _body(text)["automation"][0]
    assert list(auto)[:2] == ["id", "alias"] and auto["id"] == "42"
    assert auto["triggers"] == [{"trigger": "state", "entity_id": "light.essai", "to": "on"}]
    assert auto["actions"][1]["action"] == "light.turn_off"
    assert "trigger" not in auto and "action" not in auto
    # L'entrée n'est pas modifiée
    assert EDITOR["id"] == "1700000000000" and "trigger" in EDITOR


def test_merge_named_wraps_and_english_header() -> None:
    result = from_automation(EDITOR, name="extinction", mode="include_dir_merge_named", lang="en", new_id="42")
    assert result["text"].startswith("# Imported from the automation editor")
    assert _body(result["text"])["extinction"]["automation"][0]["id"] == "42"


def test_generated_id_differs(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(importer.time, "time", lambda: 1700000000.0)
    with pytest.raises(PackageError) as err:
        from_automation(EDITOR, name="x", mode=None)
    assert err.value.code == "not_an_automation"
    monkeypatch.setattr(importer.time, "time", lambda: 1800000000.0)
    assert from_automation(EDITOR, name="x", mode=None)["new_id"] == "1800000000000"


@pytest.mark.parametrize("config", [{}, {"id": ""}, {"id": None}, {"id": []}])
def test_refuses_without_id(config: dict) -> None:
    with pytest.raises(PackageError) as err:
        from_automation(config, name="x", mode=None)
    assert err.value.code == "not_an_automation"


def test_unsafe_modernize_keeps_text(monkeypatch: pytest.MonkeyPatch) -> None:
    def boom(_text):
        raise PackageError("modernize_failed")

    monkeypatch.setattr(importer, "modernize", boom)
    result = from_automation(EDITOR, name="x", mode=None, new_id="42")
    assert result["modernized"] == 0 and "trigger:" in result["text"]


def test_unrepresentable_config() -> None:
    with pytest.raises(PackageError) as err:
        from_automation({"id": "1", "x": object()}, name="x", mode=None, new_id="2")
    assert err.value.code == "not_an_automation"


def test_suggested_name() -> None:
    assert suggested_name("automation.extinction_cuisine", "?") == "extinction_cuisine"
    assert suggested_name(None, "Éclairage du Salon !") == "eclairage_du_salon"
    assert suggested_name("", "???") == "automatisation"


async def test_ws_from_automation(hass: HomeAssistant, entry: MockConfigEntry, hass_ws_client,
                                  config_dir: Path, hass_read_only_access_token) -> None:
    client = await hass_ws_client(hass)
    await client.send_json_auto_id(
        {"type": f"{DOMAIN}/from_automation", "config": EDITOR, "name": "extinction"}
    )
    reply = await client.receive_json()
    assert reply["success"]
    assert _body(reply["result"]["text"])["automation"][0]["alias"] == "Extinction forcée"
    # Rien n'est écrit
    assert not list((config_dir / "packages").glob("*.yaml"))
    await client.send_json_auto_id(
        {"type": f"{DOMAIN}/from_automation", "config": {"alias": "x"}, "name": "x"}
    )
    reply = await client.receive_json()
    assert not reply["success"] and reply["error"]["code"] == "not_an_automation"
    user = await hass_ws_client(hass, hass_read_only_access_token)
    await user.send_json_auto_id(
        {"type": f"{DOMAIN}/from_automation", "config": EDITOR, "name": "x"}
    )
    reply = await user.receive_json()
    assert reply["error"]["code"] == "unauthorized"

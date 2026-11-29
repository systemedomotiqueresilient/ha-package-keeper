"""Vérification de tous les packages après une mise à jour de Home Assistant (0.7.0)."""

from __future__ import annotations

import os
from pathlib import Path
from unittest.mock import patch

from homeassistant.core import HomeAssistant, ServiceCall, SupportsResponse
from homeassistant.helpers import issue_registry as ir

from custom_components.package_keeper import audit as audit_mod
from custom_components.package_keeper.admin_phone import CONF_ADMIN_NOTIFY_TARGET
from custom_components.package_keeper.audit import (
    ISSUE_ID,
    audit_offset,
    version_key,
)
from custom_components.package_keeper.const import DOMAIN
from custom_components.package_keeper.websocket import hub_status

OLD = """\
automation:
  - trigger:
      - platform: state
        entity_id: input_boolean.a
    action:
      - service: light.turn_on
"""
BROKEN = """\
automation:
  - triggers: []
    actions:
      - action: light.turn_on
        target:
          entity_id: light.disparue
"""
CLEAN = "input_boolean:\n  a:\n    name: A\n"


def _brief(hass: HomeAssistant) -> list[str]:
    """Entity Brief factice : avertit sur « service: », erreur sur light.disparue."""
    seen: list[str] = []

    async def validate(call: ServiceCall) -> dict:
        text = call.data["yaml"]
        seen.append(text)
        errors = ["entité introuvable : light.disparue"] if "light.disparue" in text else []
        warnings = ["Syntaxe ancienne : « service: » → « action: »"] if "service:" in text else []
        cited = int("light." in text or "input_boolean." in text)
        return {
            "errors": errors,
            "warnings": warnings,
            "entities_checked": cited,
            "actions_checked": cited,
        }

    hass.services.async_register(
        "entity_brief", "validate", validate, supports_response=SupportsResponse.ONLY
    )
    return seen


def _phone(hass: HomeAssistant) -> list[ServiceCall]:
    calls: list[ServiceCall] = []

    async def handler(call: ServiceCall) -> None:
        calls.append(call)

    hass.services.async_register("notify", "mobile_app_pixel_9", handler)
    return calls


def _write(config_dir: Path, name: str, text: str) -> Path:
    path = config_dir / "packages" / f"{name}.yaml"
    path.write_text(text, encoding="utf-8")
    return path


def _issue(hass: HomeAssistant):
    return ir.async_get(hass).async_get_issue(DOMAIN, ISSUE_ID)


def test_version_key_and_offset() -> None:
    assert version_key("2026.12.3", "major") == "2026.12"
    assert version_key("2026.12.3", "all") == "2026.12.3"
    assert audit_offset({}) == 4
    assert audit_offset({"audit_offset": 0}) == 1  # bornes non contournables
    assert audit_offset({"audit_offset": 12}) == 8
    assert audit_offset({"audit_offset": "x"}) == 4


async def test_no_advisor_stays_due(hass: HomeAssistant, entry, config_dir: Path) -> None:
    _write(config_dir, "entree_porte", OLD)
    audit = entry.runtime_data.audit
    assert audit.due
    assert await audit.async_run() == {"ok": False, "error": "no_advisor"}
    assert audit.due  # tournera la première nuit où Entity Brief sera là
    assert (await entry.runtime_data.async_overview())["audit"]["advisor"] is False


async def test_run_flags_files_and_alerts_once(
    hass: HomeAssistant, entry, config_dir: Path
) -> None:
    hass.config_entries.async_update_entry(
        entry, data={CONF_ADMIN_NOTIFY_TARGET: "notify.mobile_app_pixel_9"}
    )
    calls = _phone(hass)
    _brief(hass)
    old = _write(config_dir, "entree_porte", OLD)
    _write(config_dir, "cuisine", BROKEN)
    _write(config_dir, "propre", CLEAN)
    before = {p: p.read_bytes() for p in (config_dir / "packages").iterdir()}

    audit = entry.runtime_data.audit
    result = await audit.async_run()
    await hass.async_block_till_done()
    assert result["ok"] and result["total"] == 3
    assert set(result["results"]) == {"entree_porte", "cuisine"}
    assert result["results"]["entree_porte"] == {
        "warnings": ["Syntaxe ancienne : « service: » → « action: »"]
    }
    assert result["errors"] == ["cuisine"]
    assert not audit.due
    # Lecture seule : aucun fichier touché
    assert {p: p.read_bytes() for p in (config_dir / "packages").iterdir()} == before

    # Réparation pour la vraie erreur seulement, téléphone une fois
    issue = _issue(hass)
    assert issue is not None and not issue.is_fixable
    assert issue.translation_placeholders["files"] == "cuisine"
    assert len(calls) == 1 and "cuisine" in calls[0].data["message"]

    # Même situation : pas de relance
    await audit.async_run()
    await hass.async_block_till_done()
    assert len(calls) == 1

    # Fichier modifié ailleurs : plus signalé (son avis n'est plus à jour)
    stat = old.stat()
    os.utime(old, (stat.st_atime, stat.st_mtime + 60))
    overview = await entry.runtime_data.async_overview()
    assert set(overview["audit"]["results"]) == {"cuisine"}


async def test_issue_removed_when_error_file_changes(
    hass: HomeAssistant, entry, config_dir: Path
) -> None:
    _brief(hass)
    _write(config_dir, "cuisine", BROKEN)
    await entry.runtime_data.audit.async_run()
    assert _issue(hass) is not None
    # Corrigé dans le panneau : l'enregistrement change le fichier
    assert (await entry.runtime_data.async_save("cuisine", CLEAN)).ok
    overview = await entry.runtime_data.async_overview()
    assert overview["audit"]["errors"] == []
    assert _issue(hass) is None


async def test_night_runs_only_when_version_changed(
    hass: HomeAssistant, entry, config_dir: Path
) -> None:
    seen = _brief(hass)
    _write(config_dir, "entree_porte", OLD)
    audit = entry.runtime_data.audit
    audit._on_night()
    await hass.async_block_till_done(wait_background_tasks=True)
    assert len(seen) == 1  # première nuit : due

    audit._on_night()
    await hass.async_block_till_done(wait_background_tasks=True)
    assert len(seen) == 1  # même version : rien

    with patch.object(audit_mod, "HA_VERSION", "2099.1.0"):
        assert audit.due
        audit._on_night()
        await hass.async_block_till_done(wait_background_tasks=True)
    assert len(seen) == 2

    # Correctif : ignoré en mode « majeures », vérifié en mode « toutes »
    with patch.object(audit_mod, "HA_VERSION", "2099.1.1"):
        assert not audit.due
        hass.config_entries.async_update_entry(
            entry, options={**entry.options, "audit_mode": "all"}
        )
        await hass.async_block_till_done(wait_background_tasks=True)
        assert audit.due


async def test_mode_off_never_scheduled(hass: HomeAssistant, entry) -> None:
    with patch.object(audit_mod, "async_track_sunset") as track:
        hass.config_entries.async_update_entry(
            entry, options={**entry.options, "audit_mode": "off", "audit_offset": 6}
        )
        await hass.async_block_till_done()
        track.assert_not_called()
        hass.config_entries.async_update_entry(
            entry, options={**entry.options, "audit_mode": "major"}
        )
        await hass.async_block_till_done()
        assert track.call_args.kwargs["offset"].total_seconds() == 6 * 3600
    assert not entry.runtime_data.audit.due or entry.runtime_data.audit.data.get("key") is None


async def test_audit_command_admin_only(
    hass: HomeAssistant, entry, config_dir: Path, hass_ws_client, hass_read_only_access_token
) -> None:
    _brief(hass)
    _write(config_dir, "cuisine", BROKEN)
    ws = await hass_ws_client(hass)
    await ws.send_json_auto_id({"type": f"{DOMAIN}/audit"})
    result = (await ws.receive_json())["result"]
    assert result["ok"] and result["errors"] == ["cuisine"]

    user_ws = await hass_ws_client(hass, hass_read_only_access_token)
    await user_ws.send_json_auto_id({"type": f"{DOMAIN}/audit"})
    assert (await user_ws.receive_json())["error"]["code"] == "unauthorized"


def test_hub_status_with_audit() -> None:
    base = {"enabled": True, "packages": [{}, {}, {}], "git": {"status": "ok"}}
    warn_only = {**base, "audit": {"results": {"a": {"warnings": ["x"]}}, "errors": []}}
    status = hub_status(warn_only, "fr")
    assert status["state"] == "ok" and "1 à moderniser" in status["text"]
    both = {
        **base,
        "audit": {"results": {"a": {"warnings": ["x"]}, "b": {"errors": ["y"]}}, "errors": ["b"]},
    }
    status = hub_status(both, "fr")
    assert status["state"] == "warning"
    assert "1 à corriger" in status["text"] and "1 à moderniser" in status["text"]

"""0.6.0 : Package Keeper, brique du Hub SDR (socle hub_sdr copié depuis ha-sdr)."""

from __future__ import annotations

from datetime import timedelta
import hashlib
from pathlib import Path

from pytest_homeassistant_custom_component.common import MockConfigEntry, async_fire_time_changed

from homeassistant.components.frontend import DATA_PANELS
from homeassistant.core import HomeAssistant
from homeassistant.setup import async_setup_component
from homeassistant.util import dt as dt_util

from custom_components.package_keeper import hub_sdr
from custom_components.package_keeper.const import DOMAIN, VERSION
from custom_components.package_keeper.repairs import async_create_fix_flow
from custom_components.package_keeper.websocket import hub_status

ROOT = Path(__file__).parents[1] / "custom_components" / DOMAIN

# hub_sdr 0.3.2 (ha-sdr 75eaf0b), empreintes de CHANGELOG_hub_sdr.md
HUB_FILES = {
    "hub_sdr/__init__.py": "fe543ccf6551fbc59540707a8b42008dababc542aa591b23ad686ba88632084e",
    "hub_sdr/www/hub-sdr-panel.js": "c0c4cf71517fd0751c3ab3a5ee0764a9c5d9765e203066bc43ad4aac4c2b6d57",
    "hub_sdr/www/companion.html": "34a03df7f14f3a1c7012d75d4c8a8857b5bda600e9a925ba615c0478b2f92c8f",
    "hub_sdr/www/qrcode-generator.mjs": "ea91d7118a5395289170da848b7c6758b996163bfbccf312591ab65a4911b7c0",
    "hub_sdr/www/grouping_fr.svg": "74a5ad2ea72f034fab66413fbbc14d3c2fa5b440c8b547b45f6f84e7e2e1b121",
    "hub_sdr/www/grouping_en.svg": "7fbb14efa8b897d9a44223e24ed16af3aa63292776762a6c958fafb42ab2e4ac",
}


def test_hub_copy_identical() -> None:
    assert hub_sdr.HUB_CORE_VERSION == "0.3.2"
    for name, digest in HUB_FILES.items():
        assert hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == digest, name


async def _setup(hass: HomeAssistant) -> MockConfigEntry:
    hass.config.components.add("frontend")
    assert await async_setup_component(hass, "http", {})
    entry = MockConfigEntry(domain=DOMAIN, version=1, minor_version=1, data={})
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    async_fire_time_changed(hass, dt_util.utcnow() + timedelta(seconds=hub_sdr.APPLY_DELAY + 1))
    await hass.async_block_till_done()
    return entry


async def test_brick_registered(hass: HomeAssistant, config_dir: Path) -> None:
    entry = await _setup(hass)
    brick = hass.data[hub_sdr.DATA_KEY]["bricks"][DOMAIN]
    assert brick["legacy_url"] == "package-keeper"
    assert brick["admin_only"] is True and brick["config_panel"] is False
    assert brick["element"] == "package-keeper-panel"
    assert brick["module_url"].endswith(f"package-keeper-panel.js?v={VERSION}")
    assert brick["status_command"] == f"{DOMAIN}/hub_status"
    # Seule brique : son entrée de menu garde son nom, à l'adresse habituelle
    panel = hass.data[DATA_PANELS]["package-keeper"]
    assert panel.sidebar_title == "Package Keeper" and panel.require_admin is True
    assert panel.config_panel_domain is None  # la roue dentée garde les options

    assert await hass.config_entries.async_unload(entry.entry_id)
    await hass.async_block_till_done()
    assert DOMAIN not in hass.data[hub_sdr.DATA_KEY]["bricks"] or not hass.data[hub_sdr.DATA_KEY][
        "bricks"
    ][DOMAIN].get("entries")


async def test_hub_status_command(hass: HomeAssistant, config_dir: Path, hass_ws_client) -> None:
    await _setup(hass)
    (config_dir / "packages" / "salon.yaml").write_text("input_boolean:\n  a:\n", encoding="utf-8")
    ws = await hass_ws_client(hass)
    await ws.send_json_auto_id({"type": f"{DOMAIN}/hub_status"})
    result = (await ws.receive_json())["result"]
    assert result["state"] == "ok" and result["text"].startswith("1 packages")


def test_hub_status_texts() -> None:
    base = {"enabled": True, "packages": [{}] * 3}
    assert hub_status({"enabled": False, "packages": []}, "fr")["state"] == "todo"
    assert hub_status({**base, "git": {"status": "ok"}}, "fr") == {
        "state": "ok",
        "text": "3 packages · Git à jour",
    }
    assert (
        "2 commit" in hub_status({**base, "git": {"status": "pending", "pending": 2}}, "fr")["text"]
    )
    assert hub_status({**base, "git": {"status": "paused"}}, "fr")["state"] == "warning"
    error = hub_status({**base, "git": {"status": "error", "error": "auth_failed"}}, "en")
    assert error["state"] == "error" and "auth_failed" in error["text"]


async def test_repairs_delegate_to_hub(hass: HomeAssistant) -> None:
    flow = await async_create_fix_flow(hass, "autre_chose", None)
    assert flow is not None  # flow de confirmation générique
    assert await hub_sdr.async_create_fix_flow(hass, "autre_chose", None) is None


async def test_complements(hass: HomeAssistant, config_dir: Path) -> None:
    """0.7.0 : page « Compléments » du hub (socle 0.2.x)."""
    await _setup(hass)
    brick = hass.data[hub_sdr.DATA_KEY]["bricks"][DOMAIN]
    complements = {c["id"]: c for c in brick["complements"]}
    assert set(complements) == {"entity_brief"}
    assert complements["entity_brief"]["repository"] == "systemedomotiqueresilient/ha-entity-brief"
    assert not any(c.get("required") for c in complements.values())
    assert "sun" not in {c.get("domain") for c in complements.values()}
    assert brick["substack_url"] == "https://www.systemedomotiqueresilient.fr/integrations/package-keeper/"

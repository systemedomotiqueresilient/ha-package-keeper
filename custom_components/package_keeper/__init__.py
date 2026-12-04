"""Package Keeper : enregistrer les packages YAML proposés par une IA, sans File Editor."""

from __future__ import annotations

import logging
from pathlib import Path

from homeassistant.components.http import StaticPathConfig
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.typing import ConfigType

from . import hub_sdr, websocket
from .audit import PackageAudit
from .const import (
    DOMAIN,
    FRONTEND_URL,
    PANEL_ELEMENT,
    PANEL_ICON,
    PANEL_URL_PATH,
    SUBSTACK_URL,
    VERSION,
)
from .git_sync import GitSync
from .manager import PackageManager

_LOGGER = logging.getLogger(__name__)

PLATFORMS: list[Platform] = [Platform.SENSOR]
CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)

type PackageKeeperConfigEntry = ConfigEntry[PackageManager]


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    websocket.async_register(hass)
    return True


async def async_setup_entry(hass: HomeAssistant, entry: PackageKeeperConfigEntry) -> bool:
    manager = PackageManager(hass, entry)
    manager.git = GitSync(hass, entry, manager.async_setup_info)
    manager.audit = PackageAudit(hass, entry, manager)
    entry.runtime_data = manager
    await manager.git.async_start()
    await manager.audit.async_start()
    entry.async_on_unload(entry.add_update_listener(_async_entry_updated))
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    await _async_join_hub(hass, entry)
    return True


async def _async_entry_updated(hass: HomeAssistant, entry: PackageKeeperConfigEntry) -> None:
    """Réglages Git modifiés : l'entrée est rechargée, la synchronisation repart.

    Sinon, la vérification nocturne reprend avec son nouveau décalage (0.7.0).
    """
    if entry.runtime_data.git is not None and entry.runtime_data.git.settings_changed(entry):
        hass.config_entries.async_schedule_reload(entry.entry_id)
        return
    if entry.runtime_data.audit is not None:
        entry.runtime_data.audit.async_reschedule()


async def async_unload_entry(hass: HomeAssistant, entry: PackageKeeperConfigEntry) -> bool:
    if entry.runtime_data.audit is not None:
        entry.runtime_data.audit.async_stop()
    if entry.runtime_data.git is not None:
        await entry.runtime_data.git.async_stop()
    await hub_sdr.async_unregister_brick(hass, entry)
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)


async def async_remove_entry(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Désinstallation : le Hub SDR oublie la brique."""
    await hub_sdr.async_remove_brick(hass, entry)


async def async_migrate_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """1.1 = première version publiée : rien à migrer, une version plus récente est refusée."""
    return entry.version <= 1


# Page « Compléments » du Hub SDR (socle 0.2.0). Aucun n'est requis : Package Keeper
# enregistre et contrôle les packages sans eux. Pas de « Soleil » : l'heure du coucher
# du soleil vient de la position réglée dans Home Assistant, pas de l'entité sun.sun.
# L'application Companion (téléphone admin) est proposée par le hub lui-même.
COMPLEMENTS: list[dict] = [
    {
        "id": "entity_brief",
        "section": {"fr": "Avis sur les packages", "en": "Package advice"},
        "name": "Entity Brief",
        "description": {
            "fr": "Donne son avis sur les entités, les actions et la syntaxe d'un package "
            "(bouton « Vérifier »). Nécessaire pour la vérification de tous les packages "
            "après une mise à jour de Home Assistant.",
            "en": "Gives its advice on a package's entities, actions and syntax (“Check” "
            "button). Needed to check all packages after a Home Assistant update.",
        },
        "required": False,
        "domain": "entity_brief",
        "repository": "systemedomotiqueresilient/ha-entity-brief",
    },
]


async def _async_join_hub(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Page de Package Keeper, posée par le Hub SDR (0.6.0).

    Seule intégration SDR installée : entrée de menu « Package Keeper », comme
    avant. Avec d'autres : regroupement dans « Hub SDR » après accord de
    l'occupant (réparation). L'adresse /package-keeper reste valable.
    Réservée aux administrateurs ; la sécurité reste dans les commandes WebSocket.
    """
    if "frontend" not in hass.config.components:
        _LOGGER.info("Interface web absente : page Package Keeper non ajoutée")
        return
    if not hass.data.get(f"{DOMAIN}_static"):
        await hass.http.async_register_static_paths(
            [StaticPathConfig(FRONTEND_URL, str(Path(__file__).parent / "frontend"), False)]
        )
        hass.data[f"{DOMAIN}_static"] = True
    await hub_sdr.async_register_brick(
        hass,
        entry,
        {
            "domain": DOMAIN,
            "title": "Package Keeper",
            "icon": PANEL_ICON,
            "legacy_url": PANEL_URL_PATH,
            "element": PANEL_ELEMENT,
            "module_url": f"{FRONTEND_URL}/package-keeper-panel.js?v={VERSION}",
            "admin_only": True,
            "config_panel": False,  # Package Keeper a un options flow
            "sections": [],
            "status_command": f"{DOMAIN}/hub_status",
            "api": "package_keeper_api v1",
            "substack_url": SUBSTACK_URL,
            "version": VERSION,
            "complements": COMPLEMENTS,
        },
    )

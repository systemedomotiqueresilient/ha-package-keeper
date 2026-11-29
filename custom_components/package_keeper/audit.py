"""Vérification nocturne des packages (0.7.0).

Après une mise à jour de Home Assistant, chaque package est relu par Entity Brief
(même avis que le bouton « Vérifier »), la nuit, au coucher du soleil plus un
décalage réglable. Une seule fois par version : rien ne tourne tant que la
version installée ne change pas.

Ce qui en sort :
- un badge sur chaque package concerné dans le panneau, et l'avis à l'ouverture ;
- un résumé sur la carte du Hub SDR ;
- pour les VRAIES erreurs seulement (entité ou action introuvable) : une
  réparation d'information et une notification au téléphone admin, une fois
  par situation. Une syntaxe ancienne fonctionne encore : elle n'est que
  signalée dans le panneau, sans alerte.

Package Keeper ne corrige rien ici : il lit les fichiers, sans jamais les écrire.
"""

from __future__ import annotations

from collections.abc import Callable
from datetime import timedelta
import logging
from typing import TYPE_CHECKING, Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import __version__ as HA_VERSION
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import issue_registry as ir
from homeassistant.helpers.event import async_track_sunset
from homeassistant.helpers.storage import Store
from homeassistant.util import dt as dt_util

from . import store
from .admin_phone import CONF_ADMIN_NOTIFY_TARGET, async_notify_admin
from .const import (
    AUDIT_MODE_ALL,
    AUDIT_MODE_MAJOR,
    AUDIT_MODE_OFF,
    CONF_AUDIT_MODE,
    CONF_AUDIT_OFFSET,
    DEFAULT_AUDIT_MODE,
    DEFAULT_AUDIT_OFFSET,
    DOMAIN,
    MAX_AUDIT_OFFSET,
    MIN_AUDIT_OFFSET,
)
from .store import PackageError

if TYPE_CHECKING:
    from .manager import PackageManager

_LOGGER = logging.getLogger(__name__)

STORAGE_VERSION = 1
ISSUE_ID = "audit_errors"

_PHONE = {
    "fr": (
        "Package Keeper : packages à revoir",
        "Depuis Home Assistant {version}, {count} package(s) citent une entité ou une action "
        "introuvable : {files}. Détail dans le panneau Package Keeper.",
    ),
    "en": (
        "Package Keeper: packages to review",
        "Since Home Assistant {version}, {count} package(s) refer to a missing entity or "
        "action: {files}. Details in the Package Keeper panel.",
    ),
}


def audit_mode(options: dict[str, Any]) -> str:
    mode = options.get(CONF_AUDIT_MODE, DEFAULT_AUDIT_MODE)
    return (
        mode if mode in (AUDIT_MODE_OFF, AUDIT_MODE_MAJOR, AUDIT_MODE_ALL) else DEFAULT_AUDIT_MODE
    )


def audit_offset(options: dict[str, Any]) -> int:
    """Heures après le coucher du soleil, bornées à [1, 8] même si le formulaire est contourné."""
    try:
        hours = int(options.get(CONF_AUDIT_OFFSET, DEFAULT_AUDIT_OFFSET))
    except (TypeError, ValueError):
        hours = DEFAULT_AUDIT_OFFSET
    return min(max(hours, MIN_AUDIT_OFFSET), MAX_AUDIT_OFFSET)


def version_key(version: str, mode: str) -> str:
    """Ce qui déclenche une vérification : « 2026.12 » (majeures) ou la version complète."""
    if mode == AUDIT_MODE_ALL:
        return version
    return ".".join(version.split(".")[:2])


class PackageAudit:
    """Vérification de tous les packages, programmée ou à la demande."""

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry, manager: PackageManager) -> None:
        self.hass = hass
        self.entry = entry
        self.manager = manager
        self._store: Store[dict[str, Any]] = Store(hass, STORAGE_VERSION, f"{DOMAIN}.audit")
        self.data: dict[str, Any] = {}
        self._unsub: Callable[[], None] | None = None
        self.running = False

    # --- cycle de vie ------------------------------------------------------

    async def async_start(self) -> None:
        self.data = await self._store.async_load() or {}
        self._schedule()

    @callback
    def async_stop(self) -> None:
        if self._unsub is not None:
            self._unsub()
            self._unsub = None

    @callback
    def async_reschedule(self) -> None:
        """Réglages modifiés : nouveau décalage, nouveau mode."""
        self.async_stop()
        self._schedule()

    @callback
    def _schedule(self) -> None:
        if audit_mode(self.entry.options) == AUDIT_MODE_OFF:
            return
        self._unsub = async_track_sunset(
            self.hass,
            self._on_night,
            offset=timedelta(hours=audit_offset(self.entry.options)),
        )

    @property
    def due(self) -> bool:
        mode = audit_mode(self.entry.options)
        if mode == AUDIT_MODE_OFF:
            return False
        return self.data.get("key") != version_key(HA_VERSION, mode)

    @callback
    def _on_night(self) -> None:
        if self.due and not self.running:
            self.entry.async_create_background_task(
                self.hass, self.async_run(scheduled=True), f"{DOMAIN} vérification nocturne"
            )

    # --- vérification ------------------------------------------------------

    async def async_run(self, *, scheduled: bool = False) -> dict[str, Any]:
        """Relit chaque package avec Entity Brief. Ne modifie aucun fichier."""
        if self.manager.advice_domain() is None:
            # Pas d'avis possible : la vérification reste due, elle tournera
            # la première nuit où Entity Brief sera installée.
            return {"ok": False, "error": "no_advisor"}
        if self.running:
            return {"ok": False, "error": "busy"}
        self.running = True
        try:
            setup = await self.manager.async_setup_info()
            if not setup.enabled:
                return {"ok": False, "error": "packages_disabled"}
            packages = await self.hass.async_add_executor_job(store.list_packages, setup)
            results: dict[str, Any] = {}
            for item in packages:
                name = item["name"]
                try:
                    text = await self.hass.async_add_executor_job(store.read_package, setup, name)
                except (PackageError, OSError, UnicodeDecodeError):
                    continue
                advice = await self.manager.async_advice(text)
                if advice:
                    results[name] = {"modified": item["modified"], **advice}
        finally:
            self.running = False

        mode = audit_mode(self.entry.options)
        self.data = {
            **self.data,
            "version": HA_VERSION,
            # Une vérification à la demande ne remplace pas celle de la nuit si
            # le mode est désactivé : on garde la clé telle quelle.
            "key": version_key(HA_VERSION, mode)
            if mode != AUDIT_MODE_OFF
            else self.data.get("key"),
            "checked_at": dt_util.utcnow().isoformat(),
            "total": len(packages),
            "results": results,
        }
        await self._async_alert(packages)
        await self._store.async_save(self.data)
        _LOGGER.info(
            "Vérification %s des packages : %s sur %s à revoir",
            "nocturne" if scheduled else "à la demande",
            len(results),
            len(packages),
        )
        return {"ok": True, "total": len(packages), **self.summary(packages)}

    # --- lecture pour le panneau et le hub ---------------------------------

    def fresh_results(self, packages: list[dict[str, Any]]) -> dict[str, Any]:
        """Résultats encore valables : un fichier modifié depuis n'est plus signalé.

        Le panneau donne de toute façon un avis neuf à chaque enregistrement ;
        une modification faite ailleurs (Samba, File Editor) sera revue au
        prochain passage ou par « Vérifier tous les packages ».
        """
        current = {item["name"]: item["modified"] for item in packages}
        return {
            name: result
            for name, result in (self.data.get("results") or {}).items()
            if current.get(name) == result.get("modified")
        }

    def summary(self, packages: list[dict[str, Any]]) -> dict[str, Any]:
        results = self.fresh_results(packages)
        return {
            "mode": audit_mode(self.entry.options),
            "version": self.data.get("version"),
            "checked_at": self.data.get("checked_at"),
            "due": self.due,
            "running": self.running,
            "advisor": self.manager.advice_domain() is not None,
            "results": {
                name: {key: result[key] for key in ("errors", "warnings") if result.get(key)}
                for name, result in results.items()
            },
            "errors": sorted(name for name, result in results.items() if result.get("errors")),
        }

    # --- alertes -----------------------------------------------------------

    async def async_refresh_issue(self, packages: list[dict[str, Any]]) -> None:
        """Retire la réparation quand plus aucun package signalé n'a d'erreur."""
        if not self.summary(packages)["errors"]:
            await self._async_clear()

    async def _async_clear(self) -> None:
        ir.async_delete_issue(self.hass, DOMAIN, ISSUE_ID)
        if self.data.get("alerted"):
            self.data = {**self.data, "alerted": []}
            await self._store.async_save(self.data)

    async def _async_alert(self, packages: list[dict[str, Any]]) -> None:
        files = self.summary(packages)["errors"]
        if not files:
            ir.async_delete_issue(self.hass, DOMAIN, ISSUE_ID)
            self.data["alerted"] = []
            return
        listed = ", ".join(files[:10]) + (" …" if len(files) > 10 else "")
        ir.async_create_issue(
            self.hass,
            DOMAIN,
            ISSUE_ID,
            is_fixable=False,
            is_persistent=False,
            severity=ir.IssueSeverity.WARNING,
            translation_key=ISSUE_ID,
            translation_placeholders={
                "count": str(len(files)),
                "files": listed,
                "version": HA_VERSION,
            },
        )
        if self.data.get("alerted") == files:
            return  # même situation qu'au dernier passage : pas de relance
        self.data["alerted"] = files
        target = self.entry.data.get(CONF_ADMIN_NOTIFY_TARGET)
        if not target:
            return
        lang = "fr" if (self.hass.config.language or "").startswith("fr") else "en"
        title, message = _PHONE[lang]
        self.entry.async_create_task(
            self.hass,
            async_notify_admin(
                self.hass,
                target,
                title,
                message.format(version=HA_VERSION, count=len(files), files=listed),
            ),
            f"{DOMAIN} téléphone admin",
        )

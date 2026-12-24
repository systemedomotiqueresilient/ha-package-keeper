"""Importer une automatisation de l'éditeur dans un package (0.9.0).

Ce module ne lit ni n'écrit aucun fichier. Le panneau lit la configuration de
l'automatisation par l'API de l'éditeur de Home Assistant
(GET /api/config/automation/config/<id>), jamais en ouvrant automations.yaml,
et l'envoie ici. On renvoie le texte d'un package, avec un nouvel id : garder
l'ancien ferait un id en double avec automations.yaml, auquel Package Keeper ne
touche pas. L'utilisateur relit, enregistre, puis supprime l'ancienne dans
l'éditeur ; le panneau ne recharge les automatisations qu'après.
"""

from __future__ import annotations

import re
import time
from typing import Any
import unicodedata

import yaml

from .modernize import modernize
from .store import PackageError

_HEADER = {
    "fr": (
        "# Importé depuis l'éditeur d'automatisation par Package Keeper.\n"
        "# Automatisation d'origine : « {alias} » (id {old_id}), nouvel id : {new_id}.\n"
        "# Après l'enregistrement, supprimez l'ancienne dans l'éditeur,"
        " sinon les deux tourneront.\n"
    ),
    "en": (
        "# Imported from the automation editor by Package Keeper.\n"
        "# Original automation: \"{alias}\" (id {old_id}), new id: {new_id}.\n"
        "# After saving, delete the old one in the editor, or both will run.\n"
    ),
}
_SAFE = re.compile(r"[^a-z0-9_]+")


class _Dumper(yaml.SafeDumper):  # pylint: disable=too-many-ancestors
    """Listes indentées sous leur clé, comme dans les exemples de Home Assistant."""

    def increase_indent(self, flow: bool = False, indentless: bool = False) -> None:
        super().increase_indent(flow, False)


def suggested_name(entity_id: str | None, alias: str) -> str:
    """Nom de fichier proposé : l'identifiant de l'entité, sinon l'alias simplifié."""
    base = (entity_id or "").removeprefix("automation.") or alias
    base = unicodedata.normalize("NFKD", base).encode("ascii", "ignore").decode()
    return _SAFE.sub("_", base.lower()).strip("_")[:80] or "automatisation"


def from_automation(
    config: dict[str, Any],
    *,
    name: str,
    mode: str | None,
    lang: str = "en",
    new_id: str | None = None,
) -> dict[str, Any]:
    """Texte du package pour une automatisation de l'éditeur."""
    old_id = config.get("id")
    if not isinstance(old_id, (str, int)) or str(old_id) == "":
        raise PackageError("not_an_automation", "id manquant")
    new_id = new_id or str(int(time.time() * 1000))
    if new_id == str(old_id):
        raise PackageError("not_an_automation", "nouvel id identique à l'ancien")
    alias = str(config.get("alias") or old_id)
    automation = {"id": new_id, **{k: v for k, v in config.items() if k != "id"}}
    body: dict[str, Any] = {"automation": [automation]}
    if mode == "include_dir_merge_named":
        body = {name: body}
    try:
        text = yaml.dump(
            body, Dumper=_Dumper, sort_keys=False, allow_unicode=True, default_flow_style=False
        )
    except yaml.YAMLError as err:
        raise PackageError("not_an_automation", str(err)) from err
    try:
        modern, changes = modernize(text)
    except PackageError:  # réécriture pas sûre : on garde le texte tel quel
        modern, changes = text, []
    header = _HEADER["fr" if lang.startswith("fr") else "en"].format(
        alias=alias.replace("\n", " "), old_id=old_id, new_id=new_id
    )
    return {
        "text": header + modern,
        "old_id": str(old_id),
        "new_id": new_id,
        "alias": alias,
        "modernized": len(changes),
    }

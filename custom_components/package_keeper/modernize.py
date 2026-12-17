"""Bouton « Moderniser » (0.8.0) : réécrit la syntaxe ancienne d'un package.

Ce module ne lit ni n'écrit aucun fichier. Il reçoit le texte de l'éditeur et
renvoie un texte modernisé, que l'utilisateur relit puis enregistre comme
n'importe quelle modification : même contrôle, même retour arrière.

Trois remplacements, ceux que signale l'avis d'Entity Brief :
- « service: » → « action: » dans une étape d'action ;
- « platform: » → « trigger: » dans un déclencheur ;
- « trigger: », « condition: », « action: » (en liste) → « triggers: »,
  « conditions: », « actions: » dans une automatisation ou une entité template
  à déclencheurs.

La réécriture se fait ligne à ligne, à la position exacte de chaque clé, sans
repasser par un générateur YAML : commentaires, guillemets, indentation et
ordre des clés restent tels quels. Le contexte vient de l'arbre YAML, jamais
d'une recherche de texte : « platform: template » d'un capteur ou un
« service: » dans des données ne sont pas touchés. Enfin, le texte obtenu est
relu et comparé à l'original : s'il diffère sur autre chose que les clés
renommées, rien n'est proposé.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import yaml

from .store import PackageError

# Clés dont la valeur est une liste d'étapes d'action (ou une seule étape) : automatisations,
# scripts, et actions des entités template, Wake on LAN, lecteur universel… La même liste
# sert à l'avis d'Entity Brief (validator.py) : badge « à moderniser » et bouton concordent.
ACTION_KEYS = frozenset({
    "action", "actions", "sequence", "then", "else", "default", "parallel",
    "turn_on", "turn_off", "press", "set_value", "select_option", "open_cover", "close_cover",
    "stop_cover", "set_cover_position", "set_cover_tilt_position", "lock", "unlock", "open",
    "set_level", "set_percentage", "set_preset_mode", "set_oscillating", "set_direction",
    "set_temperature", "set_hvac_mode", "set_fan_mode", "set_swing_mode", "start", "pause",
    "stop", "return_to_base", "clean_spot", "locate", "set_fan_speed", "arm_away", "arm_home",
    "arm_night", "arm_vacation", "arm_custom_bypass", "disarm", "trigger_action",
})
# Clés dont la valeur est une liste de déclencheurs (ou un seul déclencheur)
TRIGGER_KEYS = frozenset({"trigger", "triggers", "wait_for_trigger"})
# Clés d'une automatisation (ou d'une entité template à déclencheurs) à mettre au pluriel
PLURALS = {"trigger": "triggers", "condition": "conditions", "action": "actions"}


class _Loader(yaml.SafeLoader):  # pylint: disable=too-many-ancestors
    """Lecture de la structure seulement : les tags (!secret, !include…) restent des tags."""


@dataclass(frozen=True)
class Change:
    """Un remplacement : ligne (à partir de 1), ancienne et nouvelle clé."""

    line: int
    old: str
    new: str

    def as_dict(self) -> dict[str, Any]:
        return {"line": self.line, "old": self.old, "new": self.new}


def _compose(text: str) -> list[yaml.Node]:
    try:
        return [node for node in yaml.compose_all(text, Loader=_Loader) if node is not None]
    except yaml.YAMLError as err:
        raise PackageError("yaml_error", str(err)) from err


def _scalar(node: yaml.Node) -> str | None:
    return node.value if isinstance(node, yaml.ScalarNode) else None


def _keys(node: yaml.MappingNode) -> dict[str, yaml.Node]:
    return {k.value: v for k, v in node.value if isinstance(k, yaml.ScalarNode)}


def _find(nodes: list[yaml.Node]) -> list[tuple[yaml.ScalarNode, str]]:
    """Clés à renommer : (nœud de la clé, nouveau nom)."""
    found: list[tuple[yaml.ScalarNode, str]] = []
    seen: set[int] = set()

    def walk(node: yaml.Node, parent: str | None) -> None:
        if id(node) in seen:  # ancre réutilisée : un seul passage
            return
        seen.add(id(node))
        if isinstance(node, yaml.SequenceNode):
            for item in node.value:
                walk(item, parent)
            return
        if not isinstance(node, yaml.MappingNode):
            return
        keys = _keys(node)
        service, platform = keys.get("service"), keys.get("platform")
        if parent in ACTION_KEYS and service is not None and _scalar(service) \
                and "action" not in keys:
            found.extend((k, "action") for k, _ in node.value if _scalar(k) == "service")
        if parent in TRIGGER_KEYS and platform is not None and _scalar(platform) \
                and "trigger" not in keys:
            found.extend((k, "trigger") for k, _ in node.value if _scalar(k) == "platform")
        if "trigger" in keys or "triggers" in keys:  # automatisation ou entité template
            for key, value in node.value:
                old = _scalar(key)
                if old in PLURALS and isinstance(value, yaml.SequenceNode) \
                        and PLURALS[old] not in keys:
                    found.append((key, PLURALS[old]))
        for key, value in node.value:
            walk(value, _scalar(key))

    for doc in nodes:
        walk(doc, None)
    return found


def _same(a: yaml.Node, b: yaml.Node, renames: set[tuple[int, str, str]]) -> bool:
    """Même arbre, à l'exception des clés renommées (ligne, ancien, nouveau)."""
    if type(a) is not type(b) or a.tag != b.tag:
        return False
    if isinstance(a, yaml.ScalarNode):
        return a.value == b.value
    if len(a.value) != len(b.value):
        return False
    if isinstance(a, yaml.SequenceNode):
        return all(_same(x, y, renames) for x, y in zip(a.value, b.value, strict=True))
    for (ka, va), (kb, vb) in zip(a.value, b.value, strict=True):
        if isinstance(ka, yaml.ScalarNode) and isinstance(kb, yaml.ScalarNode) \
                and ka.value != kb.value:
            if (ka.start_mark.line + 1, ka.value, kb.value) not in renames:
                return False
        elif not _same(ka, kb, renames):
            return False
        if not _same(va, vb, renames):
            return False
    return True


def modernize(text: str) -> tuple[str, list[Change]]:
    """Texte modernisé et liste des remplacements (liste vide : rien à faire)."""
    original = _compose(text)
    targets = _find(original)
    if not targets:
        return text, []
    lines = text.splitlines(keepends=True)
    changes: list[Change] = []
    # De la fin vers le début : les colonnes des clés suivantes restent justes
    for key, new in sorted(targets, key=lambda t: (t[0].start_mark.line, t[0].start_mark.column),
                           reverse=True):
        start, end = key.start_mark, key.end_mark
        if start.line != end.line:
            continue
        line = lines[start.line]
        segment = line[start.column:end.column]
        if key.value not in segment:
            continue
        lines[start.line] = line[:start.column] + segment.replace(key.value, new, 1) \
            + line[end.column:]
        changes.append(Change(start.line + 1, key.value, new))
    result = "".join(lines)
    renames = {(c.line, c.old, c.new) for c in changes}
    rewritten = _compose(result)
    if len(rewritten) != len(original) or not all(
        _same(a, b, renames) for a, b in zip(original, rewritten, strict=True)
    ):
        raise PackageError("modernize_failed")
    changes.reverse()
    return result, changes

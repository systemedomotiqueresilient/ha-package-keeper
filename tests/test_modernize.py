"""Bouton « Moderniser » (0.8.0) : réécriture de la syntaxe ancienne, sans rien écrire."""

from __future__ import annotations

from pathlib import Path

from homeassistant.core import HomeAssistant
import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.package_keeper import modernize as mod
from custom_components.package_keeper.const import DOMAIN
from custom_components.package_keeper.modernize import modernize
from custom_components.package_keeper.store import PackageError

OLD = """\
# Package : salon — lumière automatique
sensor:
  - platform: template   # un capteur : ne pas toucher
    sensors: {}
automation:
  - alias: "Allumer"
    trigger:
      - platform: state    # commentaire gardé
        entity_id: binary_sensor.porte
    condition:
      - condition: state
        entity_id: sun.sun
        state: "below_horizon"
    action:
      - service: light.turn_on
        target: {entity_id: light.salon}
        data:
          service: "une donnée, pas une action"
      - choose:
          - conditions: []
            sequence:
              - 'service': light.turn_off
      - wait_for_trigger:
          - platform: time
            at: "22:00"
script:
  test:
    sequence:
      - service: notify.x
        data: {message: !secret texte}
template:
  - trigger:
      - platform: time_pattern
        hours: "/1"
    sensor:
      - name: x
        state: "1"
"""

NEW = """\
# Package : salon — lumière automatique
sensor:
  - platform: template   # un capteur : ne pas toucher
    sensors: {}
automation:
  - alias: "Allumer"
    triggers:
      - trigger: state    # commentaire gardé
        entity_id: binary_sensor.porte
    conditions:
      - condition: state
        entity_id: sun.sun
        state: "below_horizon"
    actions:
      - action: light.turn_on
        target: {entity_id: light.salon}
        data:
          service: "une donnée, pas une action"
      - choose:
          - conditions: []
            sequence:
              - 'action': light.turn_off
      - wait_for_trigger:
          - trigger: time
            at: "22:00"
script:
  test:
    sequence:
      - action: notify.x
        data: {message: !secret texte}
template:
  - triggers:
      - trigger: time_pattern
        hours: "/1"
    sensor:
      - name: x
        state: "1"
"""


def test_modernize_rewrites_only_what_is_old() -> None:
    text, changes = modernize(OLD)
    assert text == NEW
    assert [(c.line, c.old, c.new) for c in changes] == [
        (7, "trigger", "triggers"),
        (8, "platform", "trigger"),
        (10, "condition", "conditions"),
        (14, "action", "actions"),
        (15, "service", "action"),
        (22, "service", "action"),
        (24, "platform", "trigger"),
        (29, "service", "action"),
        (32, "trigger", "triggers"),
        (33, "platform", "trigger"),
    ]
    assert changes[0].as_dict() == {"line": 7, "old": "trigger", "new": "triggers"}
    # Déjà moderne : rien à faire, texte identique
    assert modernize(NEW) == (NEW, [])


def test_modernize_leaves_mixed_or_single_forms() -> None:
    text = """\
automation:
  - triggers:
      - trigger: state
        entity_id: a.b
    trigger: []
    action:
      service: light.turn_on
"""
    # « trigger: » en liste à côté de « triggers: » : pas de doublon de clé, rien ne change ;
    # « action: » qui n'est pas une liste reste au singulier, mais son étape est modernisée.
    result, changes = modernize(text)
    assert result == text.replace("service: light", "action: light")
    assert [(c.line, c.old, c.new) for c in changes] == [(7, "service", "action")]


def test_modernize_errors() -> None:
    with pytest.raises(PackageError) as err:
        modernize("a: [b\n")
    assert err.value.code == "yaml_error"
    assert modernize("") == ("", [])


def test_modernize_refuses_an_unsafe_rewrite(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(mod, "_same", lambda *_: False)
    with pytest.raises(PackageError) as err:
        modernize(OLD)
    assert err.value.code == "modernize_failed"


def test_same_detects_differences() -> None:
    def nodes(text: str):
        return mod._compose(text)[0]

    assert not mod._same(nodes("a: 1"), nodes("a: 2"), set())
    assert not mod._same(nodes("a: 1"), nodes("b: 1"), set())
    assert mod._same(nodes("a: 1"), nodes("b: 1"), {(1, "a", "b")})
    assert not mod._same(nodes("a: [1]"), nodes("a: [1, 2]"), set())
    assert not mod._same(nodes("a: [1]"), nodes("a: {b: 1}"), set())
    assert not mod._same(nodes("{[1]: 1}"), nodes("{[2]: 1}"), set())
    assert mod._same(nodes("[1, 2]"), nodes("[1, 2]"), set())


def test_modernize_skips_keys_it_cannot_place(monkeypatch: pytest.MonkeyPatch) -> None:
    """Une clé sur plusieurs lignes, ou dont le texte ne correspond pas, n'est pas touchée."""
    text = 'automation:\n  - trigger:\n      - platform: state\n'
    nodes = mod._compose(text)
    key = mod._find(nodes)[0][0]
    multiline = type(key.end_mark)(key.end_mark.name, 0, key.end_mark.line + 1, 0, None, None)
    monkeypatch.setattr(mod, "_find", lambda _: [(type(key)(key.tag, key.value, key.start_mark,
                                                             multiline), "triggers")])
    assert modernize(text) == (text, [])
    wrong = type(key)(key.tag, "autre", key.start_mark, key.end_mark)
    monkeypatch.setattr(mod, "_find", lambda _: [(wrong, "x")])
    assert modernize(text) == (text, [])


async def test_ws_modernize(hass: HomeAssistant, entry: MockConfigEntry, hass_ws_client,
                            config_dir: Path) -> None:
    client = await hass_ws_client(hass)
    await client.send_json_auto_id({"type": f"{DOMAIN}/modernize", "text": OLD})
    reply = await client.receive_json()
    assert reply["success"]
    assert reply["result"]["text"] == NEW and len(reply["result"]["changes"]) == 10
    # Rien n'est écrit : le dossier des packages ne contient toujours rien de nouveau
    assert not list((config_dir / "packages").glob("*.yaml"))
    await client.send_json_auto_id({"type": f"{DOMAIN}/modernize", "text": "a: [b"})
    reply = await client.receive_json()
    assert not reply["success"] and reply["error"]["code"] == "yaml_error"


def test_modernize_anchor_used_twice() -> None:
    """Une ancre réutilisée n'est réécrite qu'une fois, à l'endroit où elle est définie."""
    text = """\
script:
  a:
    sequence: &etapes
      - service: light.turn_on
  b:
    sequence: *etapes
"""
    result, changes = modernize(text)
    assert result == text.replace("service:", "action:")
    assert [(c.line, c.old, c.new) for c in changes] == [(4, "service", "action")]


def test_modernize_template_entity_actions() -> None:
    """Les actions d'une entité template (turn_on, turn_off…) sont des étapes d'action."""
    text = """\
switch:
  - platform: template
    switches:
      pc:
        turn_off:
          - service: shell_command.eteindre
        turn_on:
          service: system_log.write
"""
    result, changes = modernize(text)
    assert result == text.replace("- service:", "- action:").replace(
        "  service: system_log", "  action: system_log"
    )
    assert [c.line for c in changes] == [6, 8]
    assert "platform: template" in result

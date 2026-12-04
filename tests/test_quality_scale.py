"""Barème de qualité de Home Assistant, norme SDR (modèle commun de ha-sdr/quality_scale).

Copier en tests/test_quality_scale.py, remplacer <domaine>, et copier
quality_scale/iqs_check.py de ha-sdr dans tools/ sans le modifier.
"""

from __future__ import annotations

import hashlib
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
DOMAIN = "package_keeper"

# Empreinte publiée dans ha-sdr (CHANGELOG_quality_scale.md) pour la version copiée.
IQS_CHECK_VERSION = "1.1.0"
IQS_CHECK_SHA256 = "f4039d561eb45567d8b57dc568438434aa3bf8f680ea65c1f4b83b4cdf904376"

sys.path.insert(0, str(ROOT / "tools"))
import iqs_check  # noqa: E402


def test_iqs_check_copied_unchanged() -> None:
    path = ROOT / "tools" / "iqs_check.py"
    assert iqs_check.IQS_CHECK_VERSION == IQS_CHECK_VERSION
    assert hashlib.sha256(path.read_bytes()).hexdigest() == IQS_CHECK_SHA256


def test_quality_scale_silver() -> None:
    """Aucun todo en bronze ni en argent, format du cœur, contrôles SDR."""
    errors = iqs_check.run(ROOT / "custom_components" / DOMAIN, tier="silver")
    assert errors == [], "\n".join(errors)


# --- Contrôles en plus du vérificateur commun (proposés au référent ha-sdr) ---------

import json  # noqa: E402
import re  # noqa: E402

import yaml  # noqa: E402

INTEGRATION = ROOT / "custom_components" / DOMAIN


def _rules() -> dict[str, dict[str, str]]:
    data = yaml.safe_load((INTEGRATION / "quality_scale.yaml").read_text(encoding="utf-8"))
    return {
        name: value if isinstance(value, dict) else {"status": value}
        for name, value in data["rules"].items()
    }


def test_readme_sections_cited_exist() -> None:
    """Un commentaire qui renvoie au README cite une section qui existe vraiment."""
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    headings = set(re.findall(r"^#+ (.+)$", readme, re.M))
    for name, rule in _rules().items():
        if "README" in rule.get("comment", ""):
            for title in re.findall(r'"([^"]+)"', rule["comment"]):
                assert any(title in h for h in headings), f"{name} : section « {title} » absente"


def test_manifest_and_files_back_the_claims() -> None:
    rules = _rules()
    manifest = json.loads((INTEGRATION / "manifest.json").read_text(encoding="utf-8"))
    if rules["unique-config-entry"]["status"] == "done":
        assert manifest.get("single_config_entry") is True
    if rules["dependency-transparency"]["status"] == "exempt":
        assert manifest["requirements"] == []
    if rules["brands"]["status"] == "done":
        assert (INTEGRATION / "brand" / "icon.png").is_file()
    if rules["icon-translations"]["status"] == "done":
        assert (INTEGRATION / "icons.json").is_file()
    if rules["reauthentication-flow"]["status"] == "exempt":
        assert not re.search(r"token|password|api_key", json.dumps(manifest))

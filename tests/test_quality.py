"""0.7.0 : règles du barème de qualité (réauthentification, journal une fois, inotify)."""

from __future__ import annotations

import asyncio
import logging
from pathlib import Path

from homeassistant.config_entries import SOURCE_REAUTH
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType
import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.package_keeper import config_flow, git_sync, watcher as watcher_module
from custom_components.package_keeper.admin_phone import CONF_ADMIN_NOTIFY_TARGET
from custom_components.package_keeper.const import DOMAIN
from custom_components.package_keeper.git_sync import GitError
from custom_components.package_keeper.watcher import PackagesWatcher, WatchUnavailable

URL = "https://github.com/moi/packages"


def _remote_entry(hass: HomeAssistant) -> MockConfigEntry:
    entry = MockConfigEntry(
        domain=DOMAIN,
        version=1,
        minor_version=1,
        data={CONF_ADMIN_NOTIFY_TARGET: None, "git_token": "ancien"},
        options={"git_mode": "remote", "git_url": URL, "git_branch": "main", "git_username": "git"},
    )
    entry.add_to_hass(hass)
    return entry


@pytest.mark.parametrize(
    ("visibility", "error"),
    [
        ("public", "public_repo"),
        ("unknown", "visibility_unknown"),
        (GitError("auth_failed"), "auth_failed"),
    ],
)
async def test_reauth_refuses(
    hass: HomeAssistant, config_dir: Path, monkeypatch, visibility, error
) -> None:
    entry = _remote_entry(hass)

    async def fake(*_args):
        if isinstance(visibility, Exception):
            raise visibility
        return visibility

    monkeypatch.setattr(config_flow, "async_visibility", fake)
    result = await entry.start_reauth_flow(hass)
    assert result["step_id"] == "reauth_confirm"
    result = await hass.config_entries.flow.async_configure(result["flow_id"], {"git_token": "x"})
    assert result["errors"] == {"base": error}
    assert entry.data["git_token"] == "ancien"


async def test_reauth_saves_new_token(hass: HomeAssistant, config_dir: Path, monkeypatch) -> None:
    entry = _remote_entry(hass)
    seen = []

    async def private(_hass, url, username, token):
        seen.append((url, username, token))
        return "private"

    monkeypatch.setattr(config_flow, "async_visibility", private)
    monkeypatch.setattr(git_sync, "git_available", lambda: False)  # pas de vrai dépôt ici
    result = await entry.start_reauth_flow(hass)
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {"git_token": " nouveau "}
    )
    assert result["type"] is FlowResultType.ABORT and result["reason"] == "reauth_successful"
    assert entry.data["git_token"] == "nouveau"
    assert seen == [(URL, "git", "nouveau")]
    assert entry.options["git_url"] == URL  # rien d'autre ne change


async def test_auth_failure_starts_reauth_and_logs_once(
    hass: HomeAssistant, config_dir: Path, monkeypatch, caplog
) -> None:
    monkeypatch.setattr(git_sync, "git_available", lambda: False)
    entry = _remote_entry(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    sync = entry.runtime_data.git
    caplog.set_level(logging.INFO, logger=git_sync.__name__)
    for _ in range(3):
        sync._fail(GitError("auth_failed"))
    await hass.async_block_till_done()
    assert sum("Synchronisation Git" in r.message for r in caplog.records) == 1
    flows = hass.config_entries.flow.async_progress_by_handler(DOMAIN)
    assert [flow["context"]["source"] for flow in flows] == [SOURCE_REAUTH]
    sync._set(git_sync.STATUS_OK)
    assert any("rétablie" in r.message for r in caplog.records)


async def test_watcher_unavailable_paths(tmp_path: Path, monkeypatch) -> None:
    loop = asyncio.get_running_loop()
    watcher = PackagesWatcher(loop, 30, lambda: None)

    def no_libc():
        raise OSError("pas de libc")

    monkeypatch.setattr(watcher_module, "_libc", no_libc)
    with pytest.raises(WatchUnavailable):
        watcher.start([tmp_path])
    assert watcher_module.list_dirs(tmp_path / "absent") == []


async def test_watcher_missing_folder_and_new_subfolder(tmp_path: Path) -> None:
    loop = asyncio.get_running_loop()
    calls: list[int] = []
    watcher = PackagesWatcher(loop, 0.2, lambda: calls.append(1))
    with pytest.raises(WatchUnavailable):
        watcher.start([tmp_path / "absent"])  # dossier introuvable : refus propre
    assert watcher.watched == 0
    watcher.start([tmp_path])
    try:
        (tmp_path / "salon").mkdir()
        await asyncio.sleep(0.1)
        (tmp_path / "salon" / "lumiere.yaml").write_text("a: 1\n")
        await asyncio.sleep(0.6)
        assert calls and watcher.watched == 2  # sous-dossier surveillé à son tour
        (tmp_path / "salon" / "lumiere.yaml").unlink()
        (tmp_path / "salon").rmdir()
        await asyncio.sleep(0.4)
        assert watcher.watched == 1  # surveillance retirée avec le dossier
    finally:
        watcher.stop()


async def test_list_skips_odd_files_and_reads_description(
    hass: HomeAssistant, config_dir: Path
) -> None:
    from custom_components.package_keeper import store

    packages = config_dir / "packages"
    (packages / "Nom Invalide.yaml").write_text("a: 1\n")  # nom non géré : ignoré
    (packages / "binaire.yaml").write_bytes(b"\xff\xfe")  # illisible : listé sans description
    (packages / "lien.yaml").symlink_to(packages / "binaire.yaml")  # lien : ignoré
    (packages / "decrit.yaml").write_text("# Lumières du salon\n\n# - liste\na: 1\n")
    (packages / "code.yaml").write_text("# sensor:\na: 1\n")
    setup = store.detect_setup(str(config_dir))
    listed = {item["name"]: item for item in store.list_packages(setup)}
    assert set(listed) == {"binaire", "decrit", "code"}
    assert listed["binaire"]["description"] is None
    assert listed["decrit"]["description"] == "Lumières du salon"
    assert listed["code"]["description"] is None


async def test_unreadable_package_is_still_deleted(
    hass: HomeAssistant, config_dir: Path, monkeypatch
) -> None:
    from pytest_homeassistant_custom_component.common import MockConfigEntry

    entry = MockConfigEntry(domain=DOMAIN, version=1, minor_version=1, data={})
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    (config_dir / "packages" / "casse.yaml").write_text("a: [1\n")  # YAML illisible
    outcome = await entry.runtime_data.async_delete("casse")
    assert outcome.ok and not (config_dir / "packages" / "casse.yaml").exists()


async def test_advice_unavailable_is_silent(hass: HomeAssistant, config_dir: Path) -> None:
    from homeassistant.core import SupportsResponse
    from homeassistant.exceptions import HomeAssistantError
    from pytest_homeassistant_custom_component.common import MockConfigEntry

    async def broken(_call):
        raise HomeAssistantError("indisponible")

    hass.services.async_register(
        "entity_brief", "validate", broken, supports_response=SupportsResponse.ONLY
    )
    entry = MockConfigEntry(domain=DOMAIN, version=1, minor_version=1, data={})
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    assert await entry.runtime_data.async_advice("light:\n") == {}


async def test_options_audit_step(hass: HomeAssistant, config_dir: Path) -> None:
    entry = MockConfigEntry(domain=DOMAIN, version=1, minor_version=1, data={})
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    result = await hass.config_entries.options.async_init(entry.entry_id)
    result = await hass.config_entries.options.async_configure(
        result["flow_id"], {"next_step_id": "audit"}
    )
    assert result["step_id"] == "audit"
    result = await hass.config_entries.options.async_configure(
        result["flow_id"], {"audit_mode": "all", "audit_offset": 6}
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert entry.options["audit_mode"] == "all"
    assert entry.options["audit_offset"] == 6


async def test_options_remote_unknown_host_refused(
    hass: HomeAssistant, config_dir: Path, monkeypatch
) -> None:
    async def unknown(*_args):
        return "unknown"

    monkeypatch.setattr(config_flow, "async_visibility", unknown)
    monkeypatch.setattr(config_flow, "git_available", lambda: True)
    entry = MockConfigEntry(domain=DOMAIN, version=1, minor_version=1, data={})
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    result = await hass.config_entries.options.async_init(entry.entry_id)
    result = await hass.config_entries.options.async_configure(
        result["flow_id"], {"next_step_id": "git_remote"}
    )
    result = await hass.config_entries.options.async_configure(
        result["flow_id"],
        {
            "git_url": "https://forge.example/moi/pk",
            "git_branch": "main",
            "git_username": "git",
            "git_token": "t",
        },
    )
    assert result["errors"] == {"base": "visibility_unknown"}

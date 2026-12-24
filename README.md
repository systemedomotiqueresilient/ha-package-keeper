# Package Keeper

🇬🇧 **English** · 🇫🇷 [Français](README.fr.md)

<!-- ha-marketplace:exclude-start -->
[![Validate](https://github.com/systemedomotiqueresilient/ha-package-keeper/actions/workflows/validate.yml/badge.svg)](https://github.com/systemedomotiqueresilient/ha-package-keeper/actions/workflows/validate.yml)
[![Release](https://img.shields.io/github/v/release/systemedomotiqueresilient/ha-package-keeper)](https://github.com/systemedomotiqueresilient/ha-package-keeper/releases)
<!-- ha-marketplace:exclude-end -->

Save the **YAML packages proposed by an AI** without File Editor or SSH. You paste the package into a sidebar panel, and Package Keeper checks it, saves it to `/config/packages/` and runs Home Assistant's configuration check. **If the package breaks the configuration, the previous version is put back automatically.**

It complements [Entity Brief](https://github.com/systemedomotiqueresilient/ha-entity-brief): Entity Brief gives the AI the structure of your installation, read-only, and Package Keeper saves what the AI proposes. They are installed separately.

**Status:** Custom repository: it will not be in the Marketplace catalog, because it writes YAML files in your packages folder, which the catalog does not accept.

📖 **Integration page** (in French): [https://www.systemedomotiqueresilient.fr/integrations/package-keeper/](https://www.systemedomotiqueresilient.fr/integrations/package-keeper/)

## What Package Keeper does, and never does

- It writes **only** to the packages folder and to its backup folder (`/config/.package_keeper/backups`).
- It **never modifies `configuration.yaml`**, or any other file.
- It never restarts Home Assistant on its own.
- The panel and its API are **restricted to administrators**. The check is done by the server, not just by the interface.
- `!secret` tags stay references: their values are never shown or logged.

## Prerequisite: enable packages

Package Keeper needs packages to be enabled in `configuration.yaml`. Since it never modifies that file, you add these lines yourself at the top of `/config/configuration.yaml`, then restart:

```yaml
homeassistant:
  packages: !include_dir_named packages
```

If a `homeassistant:` section already exists, only add the `packages:` line inside it, with the same indentation as the other lines.

**To edit `configuration.yaml` safely:**
1. **Install the Samba share add-on** if not done yet: *Settings → Add-ons → Add-on store*.
2. **Open the `config` share** from your computer, for example `\\homeassistant.local\config` on Windows.
3. **Make a copy of `configuration.yaml`** before any change.
4. **Edit the file with a text editor** such as **Notepad++**. Save as UTF-8, and indent with spaces, never tabs.
5. In Home Assistant, run **Developer tools → YAML → Check configuration**, then **restart**.

As long as packages are not enabled, the panel shows these same instructions.

## Installation

<!-- ha-marketplace:exclude-start -->
### Marketplace (Home Assistant 2026.11+)

Package Keeper is a **custom repository**: it is not, and will not be, in the default catalog, which does not accept integrations that write user YAML (packages included).

*Settings → Marketplace* → **Add from link** (top right) → `https://github.com/systemedomotiqueresilient/ha-package-keeper` → Add. The Marketplace asks you to connect a GitHub account to add a custom repository (no access to your private repositories, no write access).

### HACS (before 2026.11)

[![Open in HACS](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=systemedomotiqueresilient&repository=ha-package-keeper&category=integration)

Or *HACS → ⋮ → Custom repositories* → the repository URL, type **Integration**, install, then restart.
<!-- ha-marketplace:exclude-end -->

Then *Settings → Devices & services → Add integration → Package Keeper*.

## Configuration

| Option | Default | Effect |
|---|---|---|
| Admin phone | pre-filled if another SDR integration already has one | `notify.mobile_app_*` service or `notify.*` entity notified of changes |
| Notify every change | yes | a notification for each save, deletion or restore (an automatic rollback is always notified) |
| Backups kept per package | 10 | older versions are deleted beyond this number |
| Delay before committing outside changes (Git) | 30 s | quiet delay before a change made with Samba or File Editor is committed; 30 s minimum |
| Nightly check: check after | each major release | when to read all packages again: each major release, every update, or never |
| Nightly check: run time | sunset + 4 h | from 1 to 8 hours after sunset |
| Git: off / local / local + remote | off | see *Git synchronisation*; the remote screen asks for the repository address, the branch, the user name and a token |

Each line is in *Settings → Devices & services → Package Keeper → Configure*: general settings, nightly check, Git.

## Usage

The **Package Keeper** panel appears in the sidebar, for administrators only. If other SDR integrations are installed (Entity Brief, Partition Map…), Home Assistant offers, through a repair, to group them under a single **Hub SDR** entry; the `/package-keeper` address keeps working.

1. **New package**: give a file name (lowercase letters, digits, `_`), then paste the YAML proposed by the AI. Follow Entity Brief's convention: **area first, then purpose** (`living_room_derivatives`, `flat_average_temperature`), and a first comment line describing the package.
2. **Check**: the YAML is read with Home Assistant's loader, using the same `!secret` and `!include`. If **Entity Brief** is installed, its `validate` action also gives its advice on entities and actions. That advice is indicative: an entity the package creates itself does not exist yet and may be reported. Nothing is written at this stage.
3. **Save**: Package Keeper backs up the previous version, writes the file atomically, then runs the configuration check, the same as the *Check configuration* button.
   - **If a new problem appears** (YAML error, misconfigured integration, entity defined twice…), **the change is cancelled** and the problem is shown.
   - A problem that already existed before your change does not block saving: otherwise a configuration already broken elsewhere could never be fixed.
   - **Before writing anything**, Package Keeper checks what Home Assistant only checks at startup: Jinja templates, automations and scripts, and `unique_id` values already used by another package.
4. **Apply**: only the domains that actually changed are offered. For example, removing an automation only offers `automation.reload`. The panel also says which entities will no longer be provided and, after reloading, which ones remain marked “not provided” in *Settings → Entities*, where you can remove them.
   - for domains that can be reloaded (automation, script, template, input_*…), a **Reload now** button is enough;
   - for the others (`sensor` with `platform: derivative`, `climate_template`…), the panel says a **restart** is needed. Do it from *Settings → System → Restart*, or with Deferred Restart if you use it.
5. **History**: each package keeps its previous versions, which you can view and restore.
6. **Delete**: the file is moved to the backups, after confirmation. If other packages use the entities it creates, they are listed before the confirmation. It can still be restored from the panel's *Deleted* section.
7. **Rename**: moves the package to a new name or into a subfolder (`living_room` → `ground_floor/living_room_windows`), with its history, without touching its content or its entities: nothing to reload. Same configuration check and same rollback as a save. A relative `!include` that would no longer point anywhere from the new folder is refused.
   - With `!include_dir_named`, Home Assistant names a package after its file **without the folder**: `living_room/lights` and `kitchen/lights` would silently overwrite each other. Package Keeper therefore refuses a name already used by another file, both when saving a new package and when renaming.
8. **Search**: the field above the list filters by name and description. On a narrow screen, the list becomes a drop-down menu.
9. **Modernise** (0.8.0): rewrites the old syntax of the package open in the editor: `service:` → `action:` in an action step (including template entity actions such as `turn_on`), `platform:` → `trigger:` in a trigger, and list `trigger:` / `condition:` / `action:` → `triggers:` / `conditions:` / `actions:` in an automation or a trigger-based template entity.
   - The rewrite is done **in the editor only**: nothing is saved. The panel lists each replaced line; *Undo the modernisation* puts the previous text back. Then *Check* and *Save* as usual, with the same configuration check and rollback.
   - Only these keys change, in place: comments, quotes, indentation and key order stay as they are. The context comes from the YAML structure, not from a text search: a sensor's `platform: template` or a `service:` inside `data:` is never touched.
   - The result is read again and compared with the original: if anything other than these keys would differ, nothing is proposed.
10. **Import from the editor** (0.9.0): turns an automation created in Home Assistant's automation editor into a new package. Pick it in the list (unavailable ones first), or use Entity Brief's *Open in Package Keeper* link.
    - Its configuration is read through the editor's own API; `automations.yaml` is never opened nor modified.
    - The package gets a **new id**, otherwise it would clash with the one in the editor, and its old syntax is already modernised. Review it, choose the file name, then *Save* as usual.
    - Then **delete the old automation in the editor**. Until you do, Package Keeper does not reload automations, or both would run: *Check and reload* only reloads once it is gone.
    - The area, labels and category of the old automation do not follow: note them before deleting it, then set them again on the new one.

## Checking all packages after a Home Assistant update

Home Assistant keeps evolving: a package written a year ago may use an old syntax (`service:` instead of `action:`, `platform:` in a trigger…) or refer to an entity that no longer exists. Package Keeper reads all your packages again with **Entity Brief**, the same advice as the *Check* button:

- **When**: once, the night after Home Assistant changes version, at **sunset + 4 hours** (adjustable from 1 to 8 hours, so the time follows the seasons). By default, only for major releases (`2026.12.0`); fixes (`2026.12.3`) as an option; or never. Set in the options, *Nightly check*.
- **On demand**: the **Check all packages** button, above the list.
- **What you see**: a badge on each package concerned (*to fix* or *to modernise*), Entity Brief's advice when you open it, and a summary on the Hub SDR card. A package changed afterwards is no longer flagged: saving it gives fresh advice.
- **Alerts**: only for real errors (missing entity or action): an information repair and a notification on the admin phone, once per situation. An old syntax still works: it is only flagged in the panel.
- **Nothing is changed**: Package Keeper only reads the files. For an old syntax, open the package and use **Modernise**. For an error, give its content and the advice to your AI, then paste its proposal in the panel.
- Requires Entity Brief. Without it, nothing runs.

## Git synchronisation

Off by default, it is set in the integration options. Every **accepted** change (after the configuration check) becomes a commit; a cancelled change never does.

- **Local**: mirror repository in `/config/.package_keeper/git`, reachable through Samba. The packages folder itself is never turned into a repository.
- **Remote**: also pushed to a **private** GitHub, Gitea, Forgejo or GitLab repository over HTTPS, with an access token limited to that repository (read and write access to its contents), or to a local repository `file:///share/…` or `file:///media/…` (a mounted NAS, for example).
- **Public repositories are refused**, without exception: a package may contain an identifier or a password written in clear text, for example by an AI that did not use `!secret`. Visibility is checked when configuring and before every push; a host whose visibility Package Keeper cannot read is refused.
- **First connection**: an empty repository receives the initial state of your packages; a repository holding exactly your packages is taken over as is; any other non-empty repository pauses the synchronisation, with a repair and a notification to the admin phone.
- **Only the `.yaml` files of the packages folder** are synchronised. Never `secrets.yaml`.
- **Do not point the *Git pull* app at the same repository**: it would rewrite `/config` from what Package Keeper has just pushed.
- **Changes made outside Package Keeper** (Samba, File Editor…): detected right away by inotify and committed separately, as “Changes made outside Package Keeper”, after an adjustable quiet delay (30 seconds minimum, without exception, so as not to multiply commits or keep Git busy in a loop). If inotify is unavailable, files are re-read every 15 minutes.
- The **Git synchronisation** sensor and an indicator in the panel show the state: up to date, commits waiting, paused, error.
- Requires `git`, included in the official Home Assistant image (HAOS, Supervised, Container).

## Admin phone

Like Entity Brief, Sentinel Report, Deferred Restart and Partition Map, Package Keeper creates its own **Admin phone** entity, a diagnostic sensor.

- **At installation**, the field is pre-filled with the phone already chosen in another SDR integration. Package Keeper reads that value without ever modifying the other integration.
- **The value is copied** into Package Keeper: it stays valid if the other integration is removed.

## Hub SDR

When several SDR integrations are installed, Home Assistant offers, through a repair, to group their panels under a single **Hub SDR** sidebar entry. Package Keeper then has its own page there (the `/package-keeper` address keeps working), with a **Complements** page that suggests Entity Brief.

## Removal

1. *Settings → Devices & services → Package Keeper → ⋮ → Delete*. The panel, the sensors and Package Keeper's repairs disappear.
2. Uninstall it from the Marketplace (or delete `custom_components/package_keeper`), then restart Home Assistant.
3. **Your packages stay where they are**, in the packages folder, and keep working: Package Keeper never owned them. Delete `/config/.package_keeper` if you no longer need the backups and the Git mirror. The `packages:` line in `configuration.yaml` is yours: Package Keeper never touched it.

## Development

```bash
pip install -r requirements_test.txt
pytest --cov
ruff check custom_components/ tests/
python tools/iqs_check.py custom_components/package_keeper
```

Releasing a version: set the version in `manifest.json`, `const.py`, `VERSION` and the panel, then create a GitHub release tagged `vX.Y.Z` with the same number. The `release.yml` workflow checks that the tag matches `manifest.json` and attaches `package_keeper.zip`.

## Contributing

Issues are welcome. Pull requests only after the maintainer's explicit approval in an issue: see [CONTRIBUTING.md](CONTRIBUTING.md).

## License

MIT — see [LICENSE](LICENSE).

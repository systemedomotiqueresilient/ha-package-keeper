# Package Keeper : consignes pour les agents

Intégration Home Assistant (domaine `package_keeper`). Elle enregistre les packages YAML proposés par une IA depuis un panneau latéral réservé aux administrateurs, avec un contrôle de configuration et un retour arrière automatique. C'est le complément d'Entity Brief, qui reste en lecture seule.

## Règles
- **On n'écrit QUE dans le dossier des packages et dans `/config/.package_keeper`** (sauvegardes, et depuis la 0.5.0 le dépôt Git miroir `git/`). Un envoi Git ne part que vers le dépôt choisi par l'occupant : HTTPS privé, ou `file://` sous `/share` ou `/media`. On ne modifie jamais `configuration.yaml` : si les packages ne sont pas activés, on explique comment faire (Samba share, puis Notepad++).
- **Toute écriture passe par `PackageManager`** : sauvegarde, écriture atomique, contrôle de configuration, puis restauration en cas de nouveau problème.
- **Toutes les commandes WebSocket portent `@websocket_api.require_admin`.** Le panneau est enregistré avec `require_admin=True`.
- **Dépôt Git public : refus ferme**, sans option (décision de Mathieu). Le jeton ne va jamais sur la ligne de commande ni dans un journal.
- **Niveaux de log** : WARNING seulement pour un vrai problème à remonter (Bug Beacon en fait une réparation) ; un comportement prévu (retour arrière, échec réseau Git) est en INFO.
- **Aucun contenu de package ni valeur de secret dans les journaux.** Le panneau insère tout texte venant d'un fichier avec `textContent`, jamais en HTML.
- **Pas de suppression définitive** : un package supprimé est déplacé dans les sauvegardes.
- **Aucune donnée personnelle dans le dépôt public**, ni dans les README, les tests ou les messages de commit. Les commits utilisent l'adresse GitHub noreply.
- **Ne jamais modifier le code de Sentinel ni de Spook.**
- **Mathieu pousse lui-même les commits** (à partir d'un patch ou d'un bundle).

## Module commun `admin_phone.py`
- **Référence** : dépôt privé `systemedomotiqueresilient/ha-sdr`. Le fichier est copié **tel quel** et n'est jamais modifié ici. Le test `test_module_copy_and_versions` vérifie son SHA-256.
- **Convention** :
  - capteur de diagnostic, unique_id `<entry_id>_admin_notify_target` ;
  - valeur rangée dans `entry.data["admin_notify_target"]` ;
  - envoi par `async_notify_admin`.
- **Synchronisation entre agents** : carnet Evernote dédié (00 : le protocole, 01 : la spécification, 02 : le journal, où l'on ajoute ses entrées à la fin).

## Socle `hub_sdr` (Hub SDR, 0.3.3 depuis Package Keeper 0.8.2)
- **Référence** : `ha-sdr/hub_sdr/` (spec : note 03 du carnet Evernote). Copié **tel quel** dans `custom_components/package_keeper/hub_sdr/`, jamais modifié ici ; le test `test_hub_copy_identical` vérifie les SHA-256 du `CHANGELOG_hub_sdr.md`.
- La page n'est plus enregistrée par `panel_custom` : c'est le hub qui la pose à `/package-keeper` (`async_register_brick` dans `__init__.py`). En mode intégré (`hub.embedded`), pas de barre de titre ; le rechargement après mise à jour est géré par le hub.
- `config_panel` reste False (Package Keeper a un options flow).

## Barème de qualité (`quality_scale.yaml`)
- Auto-évaluation selon le barème de qualité de Home Assistant, **niveau argent** visé. Chaque règle : `done`, `exempt` avec une raison vérifiable, ou `todo`. Aucune règle bronze ou argent ne doit rester `todo` (test `tests/test_quality_scale.py`).
- Toute évolution qui touche une règle met le fichier à jour dans le même commit. Une affirmation qu'on peut contester doit pouvoir être prouvée par le code ou un test.
- Vérification des règles automatisables avec les validateurs de hassfest : outil `quality_scale/iqs_check.py` de ha-sdr.
- Couverture ≥ 95 % du code propre (`.coveragerc`, hors modules copiés de ha-sdr), exigée en CI.

## Versions
La version doit être identique dans `manifest.json`, `const.py` (`VERSION`), `VERSION` et `PANEL_VERSION` en tête de `frontend/package-keeper-panel.js` (sinon le panneau se croit périmé et recharge la page). Un test le vérifie. Il faut aussi tenir à jour `CHANGELOG.md` et `ROADMAP.md`.

## Vérifications
```bash
python3 -m pytest -q --cov=custom_components/package_keeper   # couverture ≥ 50 %
ruff check custom_components/
cd ../ha-core && python3 -m script.hassfest --action validate --integration-path ../ha-package-keeper/custom_components/package_keeper
node --check custom_components/package_keeper/frontend/package-keeper-panel.js
```

## Lien « Fiche de l'intégration » (2026-12-14)
- La clé `substack_url` du descripteur du hub pointe vers la page du site SDR : https://www.systemedomotiqueresilient.fr/integrations/package-keeper/ (renommage de la clé prévu dans hub_sdr 0.4.0). Le même lien figure en tête des deux README.

## Liste de fin de version obligatoire (note 00, mise à jour du 2026-12-19)
Une version n'est terminée que si tout est fait dans le même tour de travail que le code :
1. CHANGELOG et versions cohérents partout (manifest, const, VERSION, panneau).
2. **Fiche du site** : `src/content/integrations/package-keeper.md` dans le dépôt `systemedomotiqueresilient/sdr-site` (accès en écriture par add_repo push, seulement cette fiche) : version, miseAJour, texte, ligne du journal des versions. Pas de tableau. Les fiches Notion n'existent plus.
3. **Suivi** : ligne « Package Keeper » de `SUIVI.md` dans `systemedomotiqueresilient/sdr-suivi-integrations` ; `git pull --rebase` avant ; commit « Package Keeper : <changement> », une intégration par commit.
4. Entrée dans la note 02 : version, commit, points 2 et 3 faits ou impossibles.
5. Bundle avec HEAD (`git bundle list-heads` doit montrer HEAD et main), identité Git conforme.
Un changement de statut sans version (PR, refus, nouvelle exigence de HA) déclenche les points 2 à 4.

## Leçons de la revue du catalogue (note 00, 2026-12-18)
- Pas d'`allowlist_external_dirs`.
- Aucune donnée interne d'une autre intégration (`hass.data` d'une autre intégration, signaux privés).
- Aucun rechargement de page sans geste de l'utilisateur ; aucun `innerHTML` (construction par `createElement` / `textContent` ; `replaceChildren()` pour vider). Un test l'interdit dans le panneau.
- Imports de `homeassistant.components.<x>` limités aux noms de son `__all__` dans la version courante de HA.
- **Aucun accès disque sur la boucle d'événements** (stat, realpath, resolve, exists, is_file, open…) : tout passe par `hass.async_add_executor_job`. La garde `no_disk_access_in_event_loop` de `tests/conftest.py` fait échouer tout test qui en fait.

## Règles communes à retenir (note 00)
- **Identité Git** : auteur et committer `systemedomotiqueresilient <317274367+systemedomotiqueresilient@users.noreply.github.com>` ; Claude comme co-auteur accepté ; jamais l'ancienne adresse noreply sans l'id, ni une adresse personnelle. Contrôle : `git log --all --format='%an <%ae> | %cn <%ce>' | sort -u`.
- **CHANGELOG** : phrase d'en-tête Keep a Changelog 1.1.0 (fr) et SemVer ; rubriques Ajouté, Modifié, Obsolète, Supprimé, Corrigé, Sécurité.
- **Dépôt GitHub** : description en anglais ; zip construit à chaque push sur main (job `build-zip` de `validate.yml`) ; topics fixés par Mathieu avec `gh repo edit`, contrôlés par le job `repository`.
- **Ressources proposées, jamais copiées** : blueprints, modèles et entrées sont proposés par un bouton natif de HA ou un texte à copier, jamais écrits par l'intégration.
- **README, ROADMAP, CONTRIBUTING, workflows** : modèles SDR de `ha-sdr/templates` (1.1.0) appliqués en 0.8.2. README.md et README.fr.md ont les mêmes titres dans le même ordre ; ROADMAP sans rubrique « Fait » ; CONTRIBUTING.md copié tel quel. La clé `documentation` du manifest pointe vers le dépôt GitHub (invitation à l'étoile du hub 0.3.3).
- **Import depuis l'éditeur (0.9.0)** : la configuration d'une automatisation de l'éditeur est lue par le panneau avec l'API de l'éditeur de HA (`GET config/automation/config/<id>`), jamais en lisant `automations.yaml`, auquel on ne touche pas (décision du référent, 2026-12-24 ; la spec 05 v0.1 qui l'écrivait est abandonnée). Nouvel id obligatoire ; le panneau ne recharge `automation` qu'après la suppression de l'ancienne par l'utilisateur. Le lien d'Entity Brief arrive par `/package-keeper?automation=<id>` : paramètre retiré de l'adresse dès sa lecture.
- **Jamais de numéro de PR ou d'issue d'un autre dépôt** (owner/dépôt#n, adresse, ni même « #n ») dans un message de commit ou le CHANGELOG (note 00, 2026-12-24).
- **Mise en page du panneau** : requête de conteneur (`container: pk / inline-size` sur `:host`), jamais la largeur de l'écran ; sous 900 px, la liste passe au-dessus de l'éditeur. Vérifier dans Chrome à 1280 × 800 dans le Hub (spec 03, section 17).

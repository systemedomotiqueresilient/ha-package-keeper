# Changelog

Format inspiré de [Keep a Changelog](https://keepachangelog.com/fr/1.1.0/), versions selon [SemVer](https://semver.org/lang/fr/).

## [0.9.0] - 2026-12-24

### Ajouté
- **Importer une automatisation de l'éditeur** dans un nouveau package : bouton « Importer depuis l'éditeur » sous la liste (les automatisations indisponibles en tête), ou lien « Ouvrir dans Package Keeper » d'Entity Brief 0.13.0 (adresse `/package-keeper?automation=<id>`).
  - La configuration est lue par l'API de l'éditeur de Home Assistant, jamais en ouvrant `automations.yaml`, auquel Package Keeper ne touche toujours pas.
  - Le package reçoit un **nouvel id** (sinon il serait en double avec l'automatisation de l'éditeur) et la syntaxe ancienne est déjà modernisée. Rien n'est écrit avant « Enregistrer », avec le contrôle et le retour arrière habituels.
  - **Les automatisations ne sont rechargées qu'une fois l'ancienne supprimée dans l'éditeur** (bouton « Vérifier et recharger ») : sinon les deux tourneraient. Le panneau prévient que la pièce, les étiquettes et la catégorie ne suivent pas, et ouvre la nouvelle pour les redonner.
  - Nouvelle commande WebSocket `package_keeper/from_automation` (administrateurs), qui ne lit ni n'écrit aucun fichier.

### Modifié
- CHANGELOG et ROADMAP : plus de numéro de demande d'un autre dépôt (règle commune SDR du 2026-12-24).

## [0.8.2] - 2026-12-22

### Ajouté
- **CONTRIBUTING.md** commun aux dépôts SDR (ha-sdr templates 1.1.0) : les issues sont bienvenues, les pull requests seulement après l'accord du mainteneur dans une issue. Sections « Contributing » / « Contribuer » et « License » / « Licence » dans les deux README.
- **Socle `hub_sdr` 0.3.3** (ha-sdr `c257830`, empreintes vérifiées par un test) : une invitation discrète à mettre une étoile sur GitHub, affichée aux administrateurs après 7 jours, qui disparaît pour de bon au premier clic. Jamais de réparation ni de notification.

### Modifié
- **Mise en page selon la place réellement disponible** (requête de conteneur CSS au lieu de la largeur de l'écran) : sous 900 px pour le panneau, la liste passe au-dessus de l'éditeur, qui garde toute la largeur, et la liste défile dans sa carte. Constat de Mathieu sur un MacBook Pro 13 pouces (1280 × 800) : dans le Hub SDR, le menu du hub, la liste et l'éditeur tenaient sur trois colonnes et l'éditeur était trop étroit (spec 03, section 17).
- **README au plan commun SDR** (templates 1.0.0), mêmes titres dans le même ordre en anglais et en français : badges, ligne « Statut » (dépôt personnalisé, et pourquoi), description traduite en tête du README français, plus de numéro de version dans les titres, section « Hub SDR », commandes de développement du modèle.
- **ROADMAP au modèle SDR** : plus de rubrique « Fait » (l'historique est ici), rubriques Prévu, Idées, Écarté et Jalons.
- **Workflows du modèle SDR** : la release vérifie que le tag correspond à la version de `manifest.json` au lieu de la réécrire.

### Corrigé
- Le panneau affichait le mot « null » au-dessus de la recherche quand aucune vérification de tous les packages n'avait encore eu lieu.

## [0.8.1] - 2026-12-19

### Corrigé
- **Plus aucun accès disque sur la boucle d'événements** (leçon de la revue du catalogue, 2026-12-18) : le chemin du dossier des packages affiché par le panneau et le contrôle du dépôt Git miroir au démarrage de la synchronisation passent par l'exécuteur. Une garde dans les tests fait désormais échouer tout appel de ce genre.
- **Socle `hub_sdr` 0.3.2** (ha-sdr `75eaf0b`, empreintes vérifiées par un test) : plus aucun rechargement automatique de la page quand une nouvelle version est installée ; le bandeau propose un bouton « Recharger la page ».

### Modifié
- Le panneau vide ses éléments avec `replaceChildren()` : plus aucun `innerHTML`. Un test interdit `innerHTML`, `outerHTML`, `insertAdjacentHTML`, `document.write`, `location.reload` et `sessionStorage` dans le panneau.

## [0.8.0] - 2026-12-17

### Ajouté
- **Bouton « Moderniser »** dans la barre de l'éditeur : réécrit la syntaxe ancienne signalée par l'avis d'Entity Brief (badge « à moderniser » de la vérification nocturne) :
  - `service:` → `action:` dans une étape d'action (listes `action`, `actions`, `sequence`, `then`, `else`, `default`, `parallel`, et actions des entités template ou Wake on LAN : `turn_on`, `turn_off`, `press`…) ;
  - `platform:` → `trigger:` dans un déclencheur (listes `trigger`, `triggers`, `wait_for_trigger`) ;
  - `trigger:`, `condition:`, `action:` en liste → `triggers:`, `conditions:`, `actions:` dans une automatisation ou une entité template à déclencheurs, sans jamais créer de clé en double.
- **Rien n'est écrit** : la commande WebSocket `package_keeper/modernize` (réservée aux administrateurs) renvoie le texte réécrit et la liste des lignes changées. Le panneau le place dans l'éditeur, non enregistré, avec un bouton « Annuler la modernisation » ; l'enregistrement passe ensuite par le contrôle et le retour arrière habituels.
- **Réécriture sur place** : seule la clé change, à sa position exacte (tirée de l'arbre YAML, pas d'une recherche de texte) ; commentaires, guillemets, indentation et ordre des clés sont gardés. Le `platform:` d'un capteur ou un `service:` dans `data:` ne sont jamais touchés. Le texte obtenu est relu et comparé à l'original : s'il diffère sur autre chose que les clés renommées, rien n'est proposé (erreur `modernize_failed`).

### Modifié
- Mêmes règles de contexte que l'avis d'Entity Brief 0.12.4 : un package marqué « à moderniser » est un package que le bouton sait réécrire. Vérifié sur un jeu réel de 41 packages : 14 signalés, 14 réécrits, plus aucun signalement après. Avec une Entity Brief plus ancienne, des packages qui ne citent que des plateformes (`platform: derivative`…) peuvent encore être marqués à tort ; « Moderniser » répond alors « Rien à moderniser ».
- Conseil de l'avis enregistré par la vérification nocturne : pour une syntaxe ancienne, il renvoie vers « Moderniser » ; l'IA reste la voie pour une vraie erreur.

## [0.7.2] - 2026-12-17

### Modifié
- **Lien « Fiche de l'intégration »** du Hub SDR : il ouvre la page de Package Keeper sur le site SDR (https://www.systemedomotiqueresilient.fr/integrations/package-keeper/) au lieu de l'accueil du Substack (décision de Mathieu du 2026-12-14). Le même lien figure en tête des deux README.
- **Socle `hub_sdr` 0.3.1** (ha-sdr `637b56c`, empreintes vérifiées par un test) : lien vers le site SDR dans les pages « À propos ».
- **Workflow de validation** : zip de l'intégration construit à chaque push sur main (artefact du run, même contenu que le zip des releases) ; contrôle de la description et des topics du dépôt GitHub (règle SDR du 2026-12-14).

## [0.7.1] - 2026-12-08

### Ajouté
- **Réauthentification** : un jeton Git refusé (expiré ou révoqué) ouvre la réauthentification de Home Assistant, qui ne demande que le nouveau jeton. Les commits en attente repartent ensuite d'eux-mêmes.
- **Barème de qualité de Home Assistant** : auto-évaluation `quality_scale.yaml`, niveau argent atteint. Vérificateur commun `tools/iqs_check.py` (ha-sdr quality_scale 1.1.0, copié tel quel, empreinte vérifiée) en test et en CI ; couverture de tests ≥ 95 % du code propre à l'intégration exigée en CI (`.coveragerc`).
- **Socle `hub_sdr` 0.3.0** (ha-sdr `b55304c`, empreintes vérifiées par un test) : page **Compléments** de Package Keeper (Entity Brief, non requise), et l'application Companion proposée par le hub lui-même (QR code, liens des stores).

### Modifié
- **Journal** : une seule ligne quand la synchronisation Git échoue, une quand elle repart, plus une par nouvel essai.
- **Alignement sur les règles du Marketplace** : plus de `strings.json` (traductions complètes dans `translations/en.json` et `fr.json`) ; version minimale de Home Assistant **2026.3.0** (`hacs.json`) ; README : section Installation (Marketplace, puis HACS avant 2026.11) masquée dans le Marketplace par les marqueurs `ha-marketplace:exclude`, tableau complet des réglages dans une section « Configuration », nouvelle section « Désinstallation ».
- **Dépôt personnalisé** : le catalogue par défaut n'accepte pas les intégrations qui écrivent du YAML de l'utilisateur (demande refusée sur le principe le 2026-12-08). Le README l'indique et ne présente plus que l'installation par lien (Marketplace) ou par HACS.
- `PARALLEL_UPDATES` déclaré sur les capteurs.
- Catégories du Marketplace : `computers_network.cloud_developer_tools` (principale), puis `ai_voice`, pour apparaître aussi à côté d'Entity Brief dans « IA et voix ».

## [0.7.0] - 2026-11-29

### Ajouté
- **Vérification de tous les packages après une mise à jour de Home Assistant.** Chaque package est relu avec `entity_brief.validate` (le même avis que « Vérifier »), sans jamais être modifié.
  - Programmée : une fois, la nuit qui suit un changement de version, au coucher du soleil + décalage (1 à 8 h, 4 h par défaut). Mode : versions majeures (année.mois, par défaut), toutes les mises à jour, ou jamais. Nouvelle entrée du menu des options : *Vérification nocturne*.
  - À la demande : bouton « Vérifier tous les packages » (commande WebSocket `package_keeper/audit`, réservée aux administrateurs).
  - Panneau : badge « à corriger » ou « à moderniser » dans la liste, avis affiché à l'ouverture du package. Un fichier modifié depuis la vérification n'est plus signalé.
  - Hub SDR : « N à corriger · N à moderniser » sur la carte ; seules les erreurs passent la carte en avertissement.
  - Erreurs seulement (entité ou action introuvable) : réparation d'information `audit_errors` et notification au téléphone admin, une fois par situation. La réparation disparaît quand plus aucun package signalé n'a d'erreur.
  - Sans Entity Brief, rien ne tourne ; la vérification reste due et part la première nuit où Entity Brief est installée.

## [0.6.2] - 2026-11-28

### Modifié
- **Entity Inventory devient Entity Brief** (domaine `entity_brief`) : l'avis indicatif avant enregistrement vient désormais de `entity_brief.validate`. Pendant la transition, l'ancienne Entity Inventory SDR (`entity_inventory.validate`) sert encore si Entity Brief n'est pas installée ; une autre intégration de même domaine `entity_inventory`, sans rapport, n'est jamais appelée (codeowner SDR exigé). `after_dependencies` : ajout d'`entity_brief`.

## [0.6.1] - 2026-11-28

### Corrigé
- **Barre de boutons collante dans le Hub SDR** (constaté par Mathieu sur le RPi 4) : en faisant défiler un long package, Vérifier, Enregistrer et les résultats disparaissaient. Dans le hub, la page avait une hauteur libre et c'était la page entière qui défilait, alors que la barre colle au défilement de sa carte. La page reprend une hauteur fixe sur grand écran, comme en page autonome : chaque colonne défile dans sa carte et la barre reste en haut.
- **Écran étroit** (téléphone) : c'est la page qui défile ; les cartes ne créent plus leur propre défilement, et la barre reste collée en haut là aussi.

## [0.6.0] - 2026-11-28

### Ajouté
- **Brique du Hub SDR.** Socle `hub_sdr` **0.1.4** copié tel quel depuis `ha-sdr` (commit `934839f`), empreintes SHA-256 vérifiées par un test.
  - Seule intégration SDR installée : l'entrée de menu reste « Package Keeper », à la même adresse `/package-keeper`.
  - Avec d'autres intégrations SDR : une réparation propose de les regrouper sous une seule entrée « Hub SDR ». Rien ne change tant qu'elle n'est pas validée. L'adresse `/package-keeper` reste valable dans tous les cas (et le lien « Ouvrir Package Keeper » d'Entity Inventory).
  - Carte de Package Keeper dans la vue d'ensemble du hub : nombre de packages et état de la synchronisation Git (commande WebSocket `package_keeper/hub_status`, réservée aux administrateurs).
  - Page « À propos » fournie par le hub.
  - La roue dentée de l'intégration ouvre toujours ses options (`config_panel` à False).

### Modifié
- **Page en mode intégré** : dans le hub, la page ne dessine plus sa propre barre de titre ; la version et l'état Git restent affichés en tête.
- **Rechargement après une mise à jour** : géré par le hub ; le mécanisme propre à Package Keeper (rechargement automatique et bandeau) est retiré.
- Manifest : `repairs` remplace `panel_custom` dans `after_dependencies`. Nouveau `repairs.py` (réparation de regroupement du hub).
- Absence d'interface web : message en INFO (consigne Bug Beacon).

## [0.5.2] - 2026-11-27

### Ajouté
- **Modifications faites hors Package Keeper commitées sans attendre** (Samba, File Editor, VS Code…), quand la synchronisation Git est active. Le dossier des packages et ses sous-dossiers, y compris ceux créés après coup, sont surveillés par **inotify**, appelé directement dans la libc (glibc ou musl), sans dépendance. Seuls les fichiers `.yaml` non cachés comptent. Le commit « Modifications hors Package Keeper » part après un **délai de calme** : une série d'écritures rapprochées donne un seul commit.
- **Délai réglable** dans *Réglages généraux* (et à l'installation) : 30 secondes par défaut, **30 secondes au minimum, sans exception** (refusé par le formulaire, et ramené à 30 s s'il est contourné), une heure au maximum. Explication affichée : un éditeur enregistre souvent en plusieurs étapes et chaque contrôle relit tous les packages ; plus court, on aurait plusieurs commits pour une modification, et un programme qui réécrit un fichier en continu ferait tourner Git en boucle.
- **Repli automatique** sur une relecture toutes les 15 minutes si inotify est indisponible (limite de surveillances du système atteinte, par exemple). Le capteur *Synchronisation Git* indique `watch` (`inotify` ou `poll`) et `debounce_seconds`.
- **Fichiers réservés** : un fichier en cours d'écriture par le panneau, ou dont le commit est en attente, n'est jamais pris pour une modification extérieure. Son commit garde son propre message, même si le contrôle de configuration dure plus longtemps que le délai.

## [0.5.1] - 2026-11-27

### Modifié
- **Options en menu** : *Réglages généraux*, *Git : désactivée*, *Git : dépôt local seulement*, *Git : dépôt local + dépôt distant*. Chaque écran se termine par le bon bouton : « Valider » quand c'est le dernier, et un écran de plus seulement pour le dépôt distant (avant, le bouton « Valider » s'affichait alors qu'un écran suivait). Désactiver Git ou passer en local se fait d'un clic, sans formulaire. Passer en local oublie l'ancien jeton.

### Corrigé
- **Prise en compte des réglages Git** : l'entrée est rechargée quand les réglages Git changent réellement (mode, adresse, branche, utilisateur, jeton), une fois les options enregistrées. Avant, le rechargement pouvait partir avant l'enregistrement des options et garder les anciens réglages jusqu'au redémarrage suivant.

## [0.5.0] - 2026-11-26

### Ajouté
- **Synchronisation Git** (options de l'intégration, désactivée par défaut). Elle utilise le `git` du système, présent dans l'image officielle de Home Assistant, sans dépendance Python.
  - **Dépôt miroir** dans `/config/.package_keeper/git` : le dossier des packages n'est jamais transformé en dépôt. Seuls ses fichiers `.yaml` gérés par Package Keeper y sont copiés.
  - **Modes** : local seul, ou local + distant en HTTPS avec un jeton (GitHub, Gitea, Forgejo, GitLab), ou vers un dépôt local `file://` sous `/share` ou `/media`.
  - **Commit seulement après acceptation définitive** d'un enregistrement, d'une restauration, d'une suppression ou d'un renommage. Une modification annulée par le retour arrière n'est jamais commitée. Les changements faits hors Package Keeper (Samba, File Editor) sont commités à part, avant.
  - **En tâche de fond** : une file traite les commits un par un ; le panneau n'attend pas. Un envoi raté est réessayé toutes les 15 minutes ; les commits restent gardés.
  - **Premier branchement** : dépôt distant vide → état initial de tous les packages ; dépôt au contenu identique → historique repris ; dépôt non vide et différent → pause, réparation dans HA et notification au téléphone admin. Rien n'est commité pendant la pause.
  - **Dépôt public : refus ferme**, sans option, à la configuration comme avant chaque envoi (API de GitHub, Gitea, Forgejo et GitLab ; un dépôt « interne » compte comme public). Une visibilité impossible à vérifier est refusée aussi. Un dépôt devenu public met la synchronisation en pause.
  - **Jeton** : rangé dans les données de l'entrée, jamais réaffiché, jamais sur la ligne de commande (transmis à git par l'environnement), retiré de tout message d'erreur. Une adresse contenant des identifiants est refusée.
  - **Capteur « Synchronisation Git »** (diagnostic) : désactivée, à jour, commits en attente, en pause, erreur, git absent ; attributs `pending_commits`, `last_commit`, `last_push`, `error`. Indicateur dans la barre du panneau.
  - **Téléphone admin** : une seule notification par cause (pause, échec d'envoi), de nouveau possible après un retour à la normale.

### Modifié
- **Retour arrière automatique journalisé en INFO** (au lieu de WARNING) : c'est un comportement prévu, déjà affiché et notifié, pas un bug à remonter par Bug Beacon.

## [0.4.0] - 2026-11-24

### Ajouté
- **Renommer un package** (bouton *Renommer*, commande WebSocket `package_keeper/rename`). Le fichier change de nom ou de sous-dossier en une seule opération ; son historique de sauvegardes le suit ; le contenu et les entités ne changent pas, donc rien à recharger. Contrôle de configuration avant et après, retour arrière complet (fichier, historique, dossiers) si un nouveau problème apparaît. Un `!include` relatif cassé par le changement de dossier est refusé avant toute écriture. Les sous-dossiers devenus vides sont retirés. Le téléphone admin est prévenu (option *notifier les modifications*).
- **Conflit de noms** (`name_conflict`) : avec `!include_dir_named`, Home Assistant nomme un package d'après son fichier sans le dossier, et deux fichiers `salon/lumieres` et `cuisine/lumieres` s'écrasent sans erreur. Un nouveau package ou un renommage qui créerait ce conflit est refusé. Un conflit déjà présent n'empêche pas de modifier les fichiers existants.

### Corrigé
- **Nom `secrets` refusé** : `!include_dir_named` ignore tout fichier `secrets.yaml`, un tel package n'aurait jamais été chargé.

## [0.3.6] - 2026-11-24

### Modifié
- **Module commun `admin_phone.py` 1.3.0** (dépôt `ha-sdr`, commit `bdbe0ec`, SHA-256 `38f74609…8ddf8`), copié tel quel.
  - Le capteur « Téléphone admin » porte le marqueur `admin_phone_convention: 1` (via `admin_sensor_attributes`). Une future intégration SDR sera reconnue sans republier le module.
  - Les intégrations SDR absentes de la liste fermée mais qui suivent la convention (manifest signé `@systemedomotiqueresilient`, marqueur, cible existante) sont proposées à l'installation.
  - Si le téléphone admin est une entité notify de l'application mobile, une notification avec image, tag ou lien passe par le service `notify.mobile_app_*` du même appareil. Package Keeper n'en envoie pas encore : rien ne change à l'écran.

## [0.3.5] - 2026-11-21

### Modifié
- **Module commun `admin_phone.py` 1.2.0** (dépôt `ha-sdr`, commit `77a8992`, SHA-256 `1d720150…545b`), copié tel quel : le téléphone admin choisi dans **Outdoor Brief** est désormais proposé à l'installation, comme celui des autres intégrations SDR.

## [0.3.4] - 2026-11-21

### Ajouté
- **Version affichée** à côté du titre du panneau (« Package Keeper v0.3.4 »). L'entrée de la barre latérale de HA ne change pas.

### Corrigé
- **Rechargement automatique après une mise à jour** : en 0.3.2, la version n'était vérifiée qu'à l'ouverture du panneau ou après une action. Elle l'est maintenant aussi quand Home Assistant se reconnecte après son redémarrage et quand l'onglet redevient visible.

## [0.3.3] - 2026-11-21

### Corrigé
- **Le nom de fichier proposé en exemple suit maintenant la convention d'Entity Inventory**, c'est-à-dire la pièce d'abord, puis la fonction : `salon_derivees`. L'ancien exemple, `derivee_salon`, faisait l'inverse. Les README rappellent cette convention.
- C'est aussi la première mise à jour à profiter du rechargement automatique du panneau ajouté en 0.3.2.

## [0.3.2] - 2026-11-21

### Corrigé
- **Panneau périmé après une mise à jour.** Jusqu'ici, le navigateur gardait l'ancien panneau en mémoire tant qu'on ne rechargeait pas la page à la main. Le panneau compare maintenant sa version à celle de l'intégration (`overview` renvoie `version`) :
  - sans modification en cours, il recharge la page une fois, tout seul ;
  - sinon, ou si le cache résiste, il affiche un bandeau « Package Keeper a été mis à jour », avec un bouton « Recharger la page ».

  Ce mécanisme ne protège pas encore le passage de la 0.3.1 à la 0.3.2, puisque l'ancien panneau ne contient pas ce contrôle. Il servira pour toutes les mises à jour suivantes.

## [0.3.1] - 2026-11-21

### Corrigé
- **Panneau : plus besoin de redescendre en bas d'un long package.**
  - Les boutons (Vérifier, Enregistrer, Historique, Supprimer) et les résultats sont maintenant dans une barre collante, au-dessus de l'éditeur. Elle reste visible quand on fait défiler.
  - Un clic ne ramène plus en haut : la position de défilement est conservée.

## [0.3.0] - 2026-11-21

Tirée du premier test réel, sur le package `system_complet_tout_en_un` de Mathieu.

### Ajouté
- **Rechargement ciblé.** Seuls les domaines réellement modifiés (ajoutés, changés ou retirés) sont proposés au rechargement ou au redémarrage. Les commentaires et la mise en forme ne comptent pas.
  - Retirer une automatisation propose seulement `automation.reload`, au lieu des trois domaines du package.
  - Changer une consigne `input_number` dans un package qui contient aussi un `climate_template` propose `input_number.reload` au lieu d'un redémarrage.
  - Une plateforme retirée (par exemple `derivative`) est rechargée pour que ses entités disparaissent.
- **Entités retirées.** Le panneau dit, dès la vérification, quelles entités ne seront plus fournies. Après une suppression, il liste toutes celles du package.
- **Entités orphelines.** Après « Recharger maintenant », les entités retirées que Home Assistant garde marquées « non fournies » (`restored: true`) sont signalées, avec un lien vers *Paramètres → Entités*. Package Keeper ne les supprime pas lui-même.
- **API.** `package_keeper/reload` accepte `entities` et renvoie `orphans`. `save`, `delete` et `restore` renvoient `removed`.

## [0.2.0] - 2026-11-20

Testée sur 41 packages réels. Les quatre erreurs que le contrôle de configuration de Home Assistant laissait passer sont maintenant bloquées, ou signalées clairement pour la dernière.

### Ajouté
- **Contrôles faits avant toute écriture.** En cas d'erreur, le panneau affiche « rien n'a été écrit ». Sans ces contrôles, ces erreurs ne se voient qu'au démarrage ou dans les journaux.
  - **Templates Jinja** : ils sont compilés avec le moteur de Home Assistant, et le panneau indique le chemin de la clé fautive.
  - **Automatisations et scripts** : ils sont validés avec les fonctions de chargement de Home Assistant (déclencheur, condition ou action mal écrits).
  - **`unique_id` et id d'automatisation déjà utilisés par un autre package** : le contrôle compare au même domaine et à la même plateforme, et indique quel package les utilise déjà.
- **Avant une suppression**, le panneau liste les autres packages qui citent les entités créées par le package (API `package_keeper/dependents`) et demande une confirmation explicite.
- **Liste utilisable avec une centaine de packages** :
  - recherche par nom ou par description pendant la frappe, avec le compteur « x / y » ;
  - regroupement par sous-dossier ;
  - menu déroulant compact sur écran étroit.
- **L'avis d'Entity Inventory** (entités disparues, actions inconnues) s'affiche en tête du résultat, en orange. Il reste indicatif.

### Corrigé
- **Mode `include_dir_merge_named`** : le plan d'application et les contrôles portent sur le contenu des packages, et non plus sur leurs noms.

## [0.1.1] - 2026-11-20

### Corrigé
- **Plus d'« erreur probable » parasite d'Entity Inventory** pour un package qui ne cite aucune entité ni action, par exemple un simple `input_boolean`. Entity Inventory y répondait « Rien à vérifier », et le panneau l'affichait comme une erreur.

### Ajouté
- **Catégorie Marketplace** `computers_network.cloud_developer_tools` dans le manifest.

## [0.1.0] - 2026-11-20

Première version.

### Ajouté
- **Panneau latéral « Package Keeper »**, réservé aux administrateurs. Il permet de lister, créer, éditer, vérifier, enregistrer et supprimer des packages, et d'en consulter et restaurer l'historique.
- **API WebSocket `package_keeper/*`** : toutes les commandes passent par `require_admin`, et la suppression exige `confirm: true`.
- **Enregistrement sûr** :
  - le nom est vérifié (slug, sous-dossiers, aucun lien symbolique ni `..`) ;
  - la taille est limitée à 256 Ko ;
  - les `!include` hors de `/config` ou vers `.storage` sont refusés ;
  - le YAML est lu avec le chargeur de Home Assistant (`!secret` et `!include`) ;
  - l'ancienne version est sauvegardée, puis le fichier est écrit de façon atomique ;
  - le contrôle de configuration tient compte des erreurs **et** des avertissements ;
  - en cas de nouveau problème, l'ancienne version est remise automatiquement. Un problème qui existait déjà ne bloque pas.
- **Avis d'Entity Inventory** (`entity_inventory.validate`) s'il est installé. Il reste indicatif.
- **Plan d'application** : les actions de rechargement proposées (`<domaine>.reload`, `<plateforme>.reload`, `homeassistant.reload_core_config`) et les domaines qui demandent un redémarrage.
- **Sauvegardes** dans `/config/.package_keeper/backups/<package>/`, avec un nombre de versions conservées réglable. Un package supprimé reste restaurable.
- **Téléphone admin** (module commun `admin_phone.py` **1.1.0**, copié tel quel depuis `ha-sdr`, SHA-256 `32b3619e…e1f9`) :
  - capteur de diagnostic ;
  - valeur préremplie depuis les intégrations sœurs et rangée dans `entry.data` ;
  - notification à chaque modification (réglable) et à chaque retour arrière (toujours).
- **Textes en français et en anglais.** Si les packages ne sont pas activés, le panneau explique quoi ajouter à `configuration.yaml` et recommande Samba share et Notepad++. Package Keeper ne modifie jamais ce fichier.

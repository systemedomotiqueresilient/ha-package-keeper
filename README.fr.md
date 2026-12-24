# Package Keeper

🇬🇧 [English](README.md) · 🇫🇷 **Français**

<!-- ha-marketplace:exclude-start -->
[![Validate](https://github.com/systemedomotiqueresilient/ha-package-keeper/actions/workflows/validate.yml/badge.svg)](https://github.com/systemedomotiqueresilient/ha-package-keeper/actions/workflows/validate.yml)
[![Release](https://img.shields.io/github/v/release/systemedomotiqueresilient/ha-package-keeper)](https://github.com/systemedomotiqueresilient/ha-package-keeper/releases)
<!-- ha-marketplace:exclude-end -->

*Enregistre les packages YAML proposés par une IA depuis un panneau réservé aux administrateurs, avec contrôle de la configuration et retour arrière automatique.*

Enregistrez les **packages YAML proposés par une IA** sans File Editor ni SSH. Vous collez le package dans un panneau latéral, Package Keeper le vérifie, l'enregistre dans `/config/packages/` et contrôle la configuration de Home Assistant. **Si le package casse la configuration, l'ancienne version est remise automatiquement.**

C'est le complément d'[Entity Brief](https://github.com/systemedomotiqueresilient/ha-entity-brief) : Entity Brief donne à l'IA la structure de votre installation, en lecture seule, et Package Keeper enregistre ce que l'IA propose. Les deux s'installent séparément.

**Statut :** dépôt personnalisé : il n'entrera pas au catalogue du Marketplace, parce qu'il écrit des fichiers YAML dans votre dossier packages, ce que le catalogue n'accepte pas.

📖 **Fiche de l'intégration** : [https://www.systemedomotiqueresilient.fr/integrations/package-keeper/](https://www.systemedomotiqueresilient.fr/integrations/package-keeper/)

## Ce que fait Package Keeper, et ce qu'il ne fait jamais

- Il écrit **uniquement** dans le dossier des packages et dans son dossier de sauvegardes (`/config/.package_keeper/backups`).
- Il **ne modifie jamais `configuration.yaml`**, ni aucun autre fichier.
- Il ne redémarre jamais Home Assistant tout seul.
- Le panneau et son API sont **réservés aux administrateurs**. Le contrôle est fait par le serveur, pas seulement par l'interface.
- Les `!secret` restent des références : leurs valeurs ne sont jamais affichées ni journalisées.

## Prérequis : activer les packages

Package Keeper a besoin que les packages soient activés dans `configuration.yaml`. Comme il ne modifie jamais ce fichier, c'est à vous d'ajouter ces lignes au début de `/config/configuration.yaml`, puis de redémarrer :

```yaml
homeassistant:
  packages: !include_dir_named packages
```

Si une section `homeassistant:` existe déjà, ajoutez seulement la ligne `packages:` dedans, avec la même indentation que les autres lignes.

**Pour éditer `configuration.yaml` sans risque :**
1. **Installez l'application complémentaire Samba share**, si ce n'est pas déjà fait : *Paramètres → Modules complémentaires → Boutique*.
2. **Ouvrez le partage `config`** depuis votre ordinateur, par exemple `\\homeassistant.local\config` sous Windows.
3. **Faites une copie de `configuration.yaml`** avant toute modification.
4. **Modifiez le fichier avec un éditeur de texte** comme **Notepad++**. Enregistrez en UTF-8, et indentez avec des espaces, jamais des tabulations.
5. Dans Home Assistant, lancez **Outils de développement → YAML → Vérifier la configuration**, puis **redémarrez**.

Tant que les packages ne sont pas activés, le panneau affiche ces mêmes instructions.

## Installation

<!-- ha-marketplace:exclude-start -->
### Marketplace (Home Assistant 2026.11 et plus)

Package Keeper est un **dépôt personnalisé** : il n'est pas, et ne sera pas, au catalogue par défaut, qui n'accepte pas les intégrations qui écrivent du YAML de l'utilisateur (packages compris).

*Paramètres → Marketplace* → **Ajouter grâce à un lien** (en haut à droite) → `https://github.com/systemedomotiqueresilient/ha-package-keeper` → Ajouter. Le Marketplace demande de connecter un compte GitHub pour ajouter un dépôt personnalisé (sans accès à vos dépôts privés ni droit d'écriture).

### HACS (avant 2026.11)

[![Ouvrir dans HACS](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=systemedomotiqueresilient&repository=ha-package-keeper&category=integration)

Ou *HACS → ⋮ → Dépôts personnalisés* → l'URL du dépôt, type **Intégration**, installer, puis redémarrer.
<!-- ha-marketplace:exclude-end -->

Ajoutez ensuite l'intégration : *Paramètres → Appareils et services → Ajouter une intégration → Package Keeper*.

## Configuration

| Option | Défaut | Effet |
|---|---|---|
| Téléphone admin | prérempli si une autre intégration SDR en a déjà un | service `notify.mobile_app_*` ou entité `notify.*` prévenu en cas de modification |
| Prévenir à chaque modification | oui | une notification à chaque enregistrement, suppression ou restauration (un retour arrière automatique est toujours signalé) |
| Sauvegardes conservées par package | 10 | au-delà, les versions les plus anciennes sont supprimées |
| Délai avant de commiter les modifications faites ailleurs (Git) | 30 s | temps de calme avant de commiter une modification faite par Samba ou File Editor ; 30 s minimum |
| Vérification nocturne : vérifier après | chaque version majeure | quand relire tous les packages : chaque version majeure, chaque mise à jour, ou jamais |
| Vérification nocturne : heure de passage | coucher du soleil + 4 h | de 1 à 8 heures après le coucher du soleil |
| Git : désactivée / locale / locale + distante | désactivée | voir *Synchronisation Git* ; l'écran distant demande l'adresse du dépôt, la branche, le nom d'utilisateur et un jeton |

Chaque réglage est dans *Paramètres → Appareils et services → Package Keeper → Configurer* : réglages généraux, vérification nocturne, Git.

## Utilisation

Le panneau **Package Keeper** apparaît dans la barre latérale, pour les administrateurs uniquement. Si d'autres intégrations SDR sont installées (Entity Brief, Partition Map…), Home Assistant propose, par une réparation, de les regrouper sous une seule entrée **Hub SDR** ; l'adresse `/package-keeper` reste valable.

1. **Nouveau package** : donnez un nom de fichier (lettres minuscules, chiffres, `_`), puis collez le YAML proposé par l'IA. Suivez la convention d'Entity Brief : **la pièce d'abord, puis la fonction** (`salon_derivees`, `appartement_temperature_moyenne`), et une première ligne de commentaire qui décrit le package.
2. **Vérifier** : le YAML est lu avec le chargeur de Home Assistant, avec les mêmes `!secret` et `!include`. Si **Entity Brief** est installé, son action `validate` donne aussi son avis sur les entités et les actions. Cet avis est indicatif : une entité que le package crée lui-même n'existe pas encore et peut donc être signalée. À ce stade, rien n'est encore écrit.
3. **Enregistrer** : Package Keeper sauvegarde l'ancienne version, écrit le fichier de façon atomique, puis lance le contrôle de configuration, le même que le bouton *Vérifier la configuration*.
   - **Si un nouveau problème apparaît** (erreur YAML, intégration mal configurée, entité définie deux fois…), **la modification est annulée** et le problème est affiché.
   - Un problème qui existait déjà avant votre modification ne bloque pas l'enregistrement : sinon, on ne pourrait jamais réparer une configuration déjà cassée ailleurs.
   - **Avant même d'écrire**, Package Keeper contrôle ce que Home Assistant ne vérifie qu'au démarrage : les templates Jinja, les automatisations et les scripts, et les `unique_id` déjà utilisés par un autre package.
4. **Appliquer** : seuls les domaines réellement modifiés sont proposés. Par exemple, retirer une automatisation ne propose que `automation.reload`. Le panneau dit aussi quelles entités ne seront plus fournies et, après le rechargement, celles qui restent marquées « non fournies » dans *Paramètres → Entités*, où vous pouvez les supprimer.
   - pour les domaines qui se rechargent (automation, script, template, input_*…), un bouton **Recharger maintenant** suffit ;
   - pour les autres (`sensor` avec `platform: derivative`, `climate_template`…), le panneau indique qu'un **redémarrage** est nécessaire. Faites-le depuis *Paramètres → Système → Redémarrer*, ou avec Deferred Restart si vous l'utilisez.
5. **Historique** : chaque package garde ses versions précédentes, que l'on peut consulter et restaurer.
6. **Supprimer** : le fichier est déplacé dans les sauvegardes, après confirmation. Si d'autres packages utilisent les entités qu'il crée, ils sont listés avant la confirmation. Le package reste restaurable depuis la section *Supprimés* du panneau.
7. **Renommer** : déplace le package sous un nouveau nom ou dans un sous-dossier (`salon` → `rdc/salon_fenetres`), avec son historique, sans toucher à son contenu ni à ses entités : rien à recharger. Même contrôle de configuration et même retour arrière qu'un enregistrement. Un `!include` relatif qui ne pointerait plus nulle part depuis le nouveau dossier est refusé.
   - Avec `!include_dir_named`, Home Assistant nomme un package d'après son fichier **sans le dossier** : `salon/lumieres` et `cuisine/lumieres` s'écraseraient sans erreur. Package Keeper refuse donc un nom déjà porté par un autre fichier, à l'enregistrement d'un nouveau package comme au renommage.
8. **Rechercher** : le champ au-dessus de la liste filtre par nom et par description. Sur un écran étroit, la liste devient un menu déroulant.
9. **Moderniser** (0.8.0) : réécrit la syntaxe ancienne du package ouvert dans l'éditeur : `service:` → `action:` dans une étape d'action (y compris les actions d'une entité template comme `turn_on`), `platform:` → `trigger:` dans un déclencheur, et `trigger:` / `condition:` / `action:` en liste → `triggers:` / `conditions:` / `actions:` dans une automatisation ou une entité template à déclencheurs.
   - La réécriture se fait **dans l'éditeur seulement** : rien n'est enregistré. Le panneau liste chaque ligne remplacée ; *Annuler la modernisation* remet le texte d'avant. Ensuite, *Vérifier* et *Enregistrer* comme d'habitude, avec le même contrôle de configuration et le même retour arrière.
   - Seules ces clés changent, sur place : commentaires, guillemets, indentation et ordre des clés restent tels quels. Le contexte vient de la structure du YAML, pas d'une recherche de texte : le `platform: template` d'un capteur ou un `service:` dans `data:` ne sont jamais touchés.
   - Le résultat est relu et comparé à l'original : s'il différait sur autre chose que ces clés, rien n'est proposé.
10. **Importer depuis l'éditeur** (0.9.0) : transforme une automatisation créée dans l'éditeur d'automatisation de Home Assistant en nouveau package. Choisissez-la dans la liste (les indisponibles en tête), ou passez par le lien *Ouvrir dans Package Keeper* d'Entity Brief.
    - Sa configuration est lue par l'API de l'éditeur lui-même : `automations.yaml` n'est jamais ouvert ni modifié.
    - Le package reçoit un **nouvel id**, sinon il serait en double avec celui de l'éditeur, et sa syntaxe ancienne est déjà modernisée. Relisez, choisissez le nom du fichier, puis *Enregistrer* comme d'habitude.
    - Ensuite, **supprimez l'ancienne automatisation dans l'éditeur**. Tant qu'elle existe, Package Keeper ne recharge pas les automatisations, sinon les deux tourneraient : *Vérifier et recharger* ne recharge qu'une fois qu'elle a disparu.
    - La pièce, les étiquettes et la catégorie de l'ancienne ne suivent pas : notez-les avant de la supprimer, puis redonnez-les à la nouvelle.

## Vérifier tous les packages après une mise à jour de Home Assistant

Home Assistant évolue : un package écrit il y a un an peut utiliser une syntaxe ancienne (`service:` au lieu de `action:`, `platform:` dans un déclencheur…) ou citer une entité qui n'existe plus. Package Keeper relit tous vos packages avec **Entity Brief**, le même avis que le bouton *Vérifier* :

- **Quand** : une fois, la nuit qui suit un changement de version de Home Assistant, au **coucher du soleil + 4 heures** (réglable de 1 à 8 heures, l'heure suit donc les saisons). Par défaut pour les versions majeures seulement (`2026.12.0`) ; les correctifs (`2026.12.3`) en option ; ou jamais. Réglage dans les options, *Vérification nocturne*.
- **À la demande** : le bouton **Vérifier tous les packages**, au-dessus de la liste.
- **Ce que vous voyez** : un badge sur chaque package concerné (*à corriger* ou *à moderniser*), l'avis d'Entity Brief à son ouverture, et un résumé sur la carte du Hub SDR. Un package modifié depuis n'est plus signalé : son enregistrement donne un avis neuf.
- **Alertes** : seulement pour les vraies erreurs (entité ou action introuvable) : une réparation d'information et une notification au téléphone admin, une fois par situation. Une syntaxe ancienne fonctionne encore : elle est seulement signalée dans le panneau.
- **Rien n'est modifié** : Package Keeper lit seulement les fichiers. Pour une syntaxe ancienne, ouvrez le package et utilisez **Moderniser**. Pour une erreur, donnez son contenu et l'avis à votre IA, puis collez sa proposition dans le panneau.
- Nécessite Entity Brief. Sans elle, rien ne tourne.

## Synchronisation Git

Désactivée par défaut, elle se règle dans les options de l'intégration. Chaque modification **acceptée** (après le contrôle de configuration) devient un commit ; une modification annulée ne l'est jamais.

- **Local** : dépôt miroir dans `/config/.package_keeper/git`, consultable par Samba. Le dossier des packages lui-même n'est jamais transformé en dépôt.
- **Distant** : envoi en plus vers un dépôt **privé** GitHub, Gitea, Forgejo ou GitLab en HTTPS, avec un jeton d'accès limité à ce dépôt (lecture et écriture du contenu), ou vers un dépôt local `file:///share/…` ou `file:///media/…` (un NAS monté, par exemple).
- **Dépôt public refusé**, sans exception : un package peut contenir un identifiant ou un mot de passe écrit en clair, par exemple par une IA qui n'aurait pas utilisé `!secret`. La visibilité est vérifiée à la configuration et avant chaque envoi ; un hébergeur dont Package Keeper ne sait pas lire la visibilité est refusé.
- **Premier branchement** : un dépôt vide reçoit l'état initial de vos packages ; un dépôt qui contient exactement vos packages est repris tel quel ; tout autre dépôt non vide met la synchronisation en pause, avec une réparation et une notification au téléphone admin.
- **Seuls les fichiers `.yaml` du dossier des packages** sont synchronisés. Jamais `secrets.yaml`.
- **Ne pointez pas l'application *Git pull* sur le même dépôt** : elle réécrirait `/config` à partir de ce que Package Keeper vient d'envoyer.
- **Modifications faites hors Package Keeper** (Samba, File Editor…) : détectées tout de suite par inotify et commitées à part, sous « Modifications hors Package Keeper », après un délai de calme réglable (30 secondes minimum, sans exception, pour ne pas multiplier les commits ni faire tourner Git en boucle). Si inotify est indisponible, relecture toutes les 15 minutes.
- Le capteur **Synchronisation Git** et un indicateur dans le panneau montrent l'état : à jour, commits en attente, en pause, erreur.
- Nécessite `git`, présent dans l'image officielle de Home Assistant (HAOS, Supervised, Container).

## Téléphone admin

Comme Entity Brief, Sentinel Report, Deferred Restart et Partition Map, Package Keeper crée sa propre entité **Téléphone admin**, un capteur de diagnostic.

- **À l'installation**, le champ est prérempli avec le téléphone déjà choisi dans une autre intégration SDR. Package Keeper lit cette valeur sans jamais modifier l'autre intégration.
- **La valeur est copiée** dans Package Keeper : elle reste valable si l'autre intégration est supprimée.

## Hub SDR

Quand plusieurs intégrations SDR sont installées, Home Assistant propose, par une réparation, de regrouper leurs panneaux sous une seule entrée **Hub SDR** du menu. Package Keeper y a alors sa propre page (l'adresse `/package-keeper` continue de fonctionner), avec une page **Compléments** qui propose Entity Brief.

## Suppression

1. *Paramètres → Appareils et services → Package Keeper → ⋮ → Supprimer*. Le panneau, les capteurs et les réparations de Package Keeper disparaissent.
2. Désinstallez-le depuis le Marketplace (ou supprimez `custom_components/package_keeper`), puis redémarrez Home Assistant.
3. **Vos packages restent en place**, dans le dossier des packages, et continuent de fonctionner : Package Keeper ne se les est jamais appropriés. Supprimez `/config/.package_keeper` si vous n'avez plus besoin des sauvegardes ni du miroir Git. La ligne `packages:` de `configuration.yaml` est la vôtre : Package Keeper n'y a jamais touché.

## Développement

```bash
pip install -r requirements_test.txt
pytest --cov
ruff check custom_components/ tests/
python tools/iqs_check.py custom_components/package_keeper
```

Publier une version : mettre le numéro dans `manifest.json`, `const.py`, `VERSION` et le panneau, puis créer une release GitHub au tag `vX.Y.Z` du même numéro. Le workflow `release.yml` vérifie que le tag correspond à `manifest.json` et joint `package_keeper.zip`.

## Contribuer

Les issues sont bienvenues. Les pull requests seulement après l'accord explicite du mainteneur dans une issue : voir [CONTRIBUTING.md](CONTRIBUTING.md).

## Licence

MIT — voir [LICENSE](LICENSE).

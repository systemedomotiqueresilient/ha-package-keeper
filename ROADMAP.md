# Feuille de route

Historique des versions : [CHANGELOG.md](CHANGELOG.md).

## Prévu

- **Historique Git dans le panneau** : afficher les derniers commits d'un package à côté de ses sauvegardes.
- **Comparer deux versions** : afficher les différences avant de restaurer une sauvegarde ou d'enregistrer.
- **Exporter une automatisation vers un package** : une automatisation de `automations.yaml` passe dans un fichier package, avec les conversions nécessaires ; l'original est désactivé et renommé (spec dans la note 05 du carnet Evernote).
- Recopier chaque nouvelle version du socle `hub_sdr` et des modèles SDR à la version suivante.

## Idées

- **Git en SSH** (clé et hôtes connus), si le HTTPS avec jeton ne suffit pas.
- **Actions inconnues** : vérifier, sans bloquer, que les actions appelées existent, en tenant compte de celles que le package crée lui-même, comme ses scripts.
- **Mode `include_dir_merge_named`** : vérifier que le fichier commence bien par le nom du package.
- **Deferred Restart** : proposer un redémarrage différé quand un package l'exige, si l'intégration est installée.

## Écarté

- **Entrée au catalogue du Marketplace** : demande hacs/default #15327 refusée le 2026-12-08 sur le principe ; le catalogue n'accepte aucune intégration qui écrit du YAML de l'utilisateur, packages compris. Package Keeper reste un dépôt personnalisé, sans gel de ses évolutions.
- **Modifier `configuration.yaml`** pour activer les packages : Package Keeper explique la ligne à ajouter, l'occupant l'ajoute lui-même.
- **Accepter un dépôt Git public** : refus ferme, sans option (une IA peut écrire un identifiant en clair dans un package).

## Jalons

- 2026-11-20 : première version, à la demande d'Entity Inventory (aujourd'hui Entity Brief).
- 2026-11-30 : demande d'entrée au catalogue déposée (hacs/default #15327).
- 2026-12-08 : demande refusée sur le principe ; dépôt personnalisé définitif.
- 2027-04 : plancher de Home Assistant porté à 2026.11 à la sortie de HA 2027.4 (règle commune SDR).

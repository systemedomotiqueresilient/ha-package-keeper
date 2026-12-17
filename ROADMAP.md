# Feuille de route

## Fait
- **0.7.2** : lien « Fiche de l'intégration » vers le site SDR, socle hub_sdr 0.3.1, zip à chaque push et contrôle des topics.
- **0.7.1** : nouveau jeton Git demandé par la réauthentification de HA, barème de qualité (niveau argent), socle hub_sdr 0.3.0 et page Compléments, documentation de dépôt personnalisé hors catalogue.
- **0.7.0** : vérification de tous les packages après une mise à jour de Home Assistant (nuit, coucher du soleil + décalage), badges, carte du hub, réparation pour les erreurs.
- **0.6.0** : brique du Hub SDR (socle hub_sdr 0.1.4), carte d'état dans la vue d'ensemble.
- **0.5.2** : modifications faites hors Package Keeper commitées sans attendre (inotify, délai réglable de 30 s minimum, relecture de secours).
- **0.5.1** : options en menu.
- **0.5.0** : synchronisation Git (dépôt miroir, local ou distant privé, premier branchement automatique, refus ferme des dépôts publics).
- **0.4.0** : renommer un package (historique inclus, contrôle et retour arrière), refus des noms de package en conflit et du nom `secrets`.
- **0.1.0** : panneau réservé aux administrateurs, enregistrement contrôlé avec retour arrière automatique, historique et restauration, suppression restaurable, avis d'Entity Inventory, téléphone admin.
- **0.1.1** : l'avis d'Entity Inventory ne s'affiche plus pour un package qui ne cite aucune entité.
- **0.3.1** : boutons et résultats dans une barre collante au-dessus de l'éditeur, position de défilement conservée.
- **0.3.0** : rechargement ciblé sur les domaines modifiés, entités retirées annoncées, entités orphelines signalées après rechargement.
- **0.2.0** :
  - templates, automatisations, scripts et `unique_id` en double contrôlés avant l'écriture ;
  - liste des packages qui en dépendent, affichée avant une suppression ;
  - recherche dans la liste et menu compact.

## Pistes
- **0.8.0 : bouton « Moderniser »** : réécrire la syntaxe ancienne signalée (`service:` → `action:`, `platform:` → `trigger:`, clés au pluriel…) ligne à ligne, sans repasser par un parseur YAML, pour garder les commentaires. Même contrôle et même retour arrière qu'un enregistrement. D'ici là, l'IA corrige à partir du contenu et de l'avis.
- **Git en SSH** (clé et hôtes connus), si le HTTPS avec jeton ne suffit pas.
- **Historique Git dans le panneau** : afficher les derniers commits d'un package à côté de ses sauvegardes.
- **Actions inconnues** : vérifier, sans bloquer, que les actions appelées existent. Il faut tenir compte de celles que le package crée lui-même, comme ses scripts.
- **Comparer deux versions** : afficher les différences avant de restaurer une sauvegarde ou d'enregistrer.
- **Mode `include_dir_merge_named`** : vérifier que le fichier commence bien par le nom du package.
- **Deferred Restart** : proposer un redémarrage différé quand un package l'exige, si l'intégration est installée.
- ~~Soumission à hacs/default~~ : demande #15327 refusée le 2026-12-08 sur le principe (le catalogue n'accepte aucune intégration qui écrit du YAML utilisateur, packages compris). Package Keeper reste un dépôt personnalisé, sans gel de ses évolutions.

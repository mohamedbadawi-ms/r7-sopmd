# Données : SoPMD Dataset1

Les données ne sont **pas** versionnées. Ce dossier ne contient que les instructions et, plus tard, les scripts de récupération.

## Source

- Jeu : SoPMD, **Dataset1** (Perrin et al., ACM MM 2015). Dataset2 correspond à l'article de 2016 et n'est pas utilisé.
- Source officielle : EPFL MMSPG, accès FTP indiqué sur la page du laboratoire (environ 40,4 Go pour les deux jeux).
- Copie fournie au groupe : par l'enseignant, via FileSender (environ 13,6 Go compressés).
- Les identifiants FTP et les liens FileSender ne doivent **jamais** être écrits dans le dépôt.

## Licence

Usage recherche uniquement : utilisation, copie, modification et distribution autorisées sans but commercial. Les données sont fournies « en l'état ». Citation demandée (voir le README principal).

## Mise en place locale

1. Extraire l'archive en dehors du dépôt, ou dans `data/raw/`, qui est ignoré par Git.
2. Copier `configs/local.example.yaml` vers `configs/local.yaml`.
3. Indiquer dans `data_root` le dossier qui contient Dataset1.

## Contenu observé

À compléter après ouverture d'un premier fichier (jalon J1) : format, arborescence, voies, marqueurs d'événements, taille.

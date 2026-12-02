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

Voir `reports/carte.md`, section 2 : arborescence, format `.seg.mat`, voies, lecture des labels via `Stimuli/Permutations`, fichiers à marqueurs erronés et ECG inversé.

Dans `configs/local.yaml`, `data_root` doit pointer vers le dossier qui contient `EEG_ECG_Respiration_data/`, `Stimuli/` et `SubjectiveRatings/`. Par exemple : `C:/Users/Utilisateur/Downloads/Dataset1/Dataset1`.

Le dossier `__MACOSX/` créé par l'archive est inutile et peut être supprimé.

# R7 – Immersion et généralisation (SoPMD Dataset1)

Ce glossaire définit le vocabulaire du projet : reproduire la classification du niveau d'immersion à partir de l'EEG, de l'ECG et de la respiration (Perrin et al. 2015), puis vérifier ce que le modèle apprend vraiment.

## Plan expérimental

**Sujet** :
Un des 20 participants (SOP01 à SOP20). C'est l'unité indépendante du jeu de données.
_À éviter_ : patient, participant, utilisateur

**Séance** :
Une des trois parties (A, B, C) de l'unique visite d'un sujet, séparées par 10 minutes de pause. Chaque séance correspond à un fichier `.seg.mat` et contient 9 essais.
_À éviter_ : session (en français), enregistrement, run

**Séquence** :
Un extrait d'une minute d'un film Blender, noté C1 à C9. Une même séquence est vue trois fois par chaque sujet, une fois par séance, à trois niveaux d'immersion différents.
_À éviter_ : contenu, vidéo, clip

**Stimulus** :
Une séquence encodée à un niveau d'immersion donné, par exemple `5A_HQ_UD_C4`. Il y a 27 stimuli.
_À éviter_ : vidéo, condition

**Essai** :
La présentation d'un stimulus à un sujet : 10 s de ligne de base, puis 60 s de stimulus, soit 17 500 échantillons à 250 Hz. Il y a 540 essais (20 sujets × 27).
_À éviter_ : trial, segment, epoch

**Ligne de base** :
Les 10 s qui précèdent chaque stimulus, pendant lesquelles le sujet fixe une croix blanche.
_À éviter_ : baseline (dans les documents en français), repos

**Bloc** :
Les trois essais consécutifs d'une séance qui partagent le même niveau d'immersion. Chaque séance contient trois blocs dans un ordre fixe : bas-moyen-haut (A), moyen-bas-haut (B), haut-moyen-bas (C).
_À éviter_ : groupe, série

## Ce que l'on prédit

**Niveau d'immersion** :
Le niveau imposé par l'encodage du stimulus : bas (sans son, QP 36, SD), moyen (stéréo, QP 20, HD) ou haut (5.1, QP 20, UHD). C'est la cible de l'article.
_À éviter_ : IL (sauf pour citer l'article), sens de présence, immersivité

**Note d'immersion** :
La réponse du sujet à la question 4 (« À quel point vous êtes-vous senti immergé ? »), sur une échelle de 1 à 9, donnée après chaque essai. C'est un ressenti, à distinguer du niveau imposé.
_À éviter_ : SoP, score d'immersion, label subjectif

**Position du bloc** :
Le rang d'un bloc dans sa séance : début, milieu ou fin. Cible du test sur l'ordre de présentation, qui permet de savoir si le modèle lit le temps qui passe plutôt que le niveau.
_À éviter_ : ordre, rang de l'essai

## Évaluation

**Découpage comme l'article** :
Dix plis stratifiés tirés au hasard parmi les essais. Les essais d'un même sujet peuvent se retrouver à la fois en apprentissage et en test. Ce découpage sert uniquement à comparer nos résultats au tableau 3.
_À éviter_ : validation croisée classique, split aléatoire

**Découpage par sujet** :
Dix plis de 2 sujets chacun. Tous les essais d'un sujet sont soit en apprentissage, soit en test. C'est le découpage de la conclusion principale.
_À éviter_ : split inter-sujet, cross-subject

**Référence « niveau seul »** :
Pour l'extension (note d'immersion), une prédiction qui ne connaît que le niveau imposé : pour chaque niveau, la note moyenne observée chez les sujets d'apprentissage. Un modèle physiologique n'apporte une information sur le ressenti que s'il fait mieux qu'elle.
_À éviter_ : baseline, modèle nul

**Pré-enregistrement** :
Le document qui fixe, avant tout calcul, l'hypothèse, la modification, la référence, la métrique et la règle de conclusion d'une expérience (`reports/preregistration.md`). Il est versionné dans un commit antérieur au code qui l'exécute.
_À éviter_ : protocole, plan d'expérience

**Signature temporelle** :
L'information contenue dans les features sur le moment de l'essai dans la séance (dérive du signal, fatigue, séchage du gel), indépendamment du niveau d'immersion. Mise en évidence par la prédiction de la position du bloc sur les seuls essais de niveau bas.
_À éviter_ : dérive (qui n'en est qu'une cause possible), effet d'ordre

**Accuracy équilibrée par sujet** :
La moyenne des rappels des trois niveaux, calculée sur les essais de test d'un seul sujet. On obtient 20 valeurs, une par sujet, sur lesquelles reposent l'incertitude et les comparaisons appariées.
_À éviter_ : score, précision

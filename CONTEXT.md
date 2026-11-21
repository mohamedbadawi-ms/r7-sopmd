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

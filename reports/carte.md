# Carte de reproductibilité – R7

Article : Perrin, Xu, Kroupi, Řeřábek, Ebrahimi (2015), *Multimodal Dataset for Assessment of Quality of Experience in Immersive Multimedia*, ACM MM, p. 1007–1010. Les pages citées ci-dessous renvoient au PDF de 4 pages.

Statut : **brouillon J1**. Les éléments marqués « à compléter » ou « à valider » attendent l'ouverture des données ou l'avis de l'enseignant.

## 0. Type de reproduction

**Reproduction partielle.** Les données sont les mêmes (SoPMD Dataset1). En revanche, la connectivité de Granger est sous-spécifiée : l'ordre du modèle, la fenêtre et le traitement du graphe ne sont pas donnés. L'objectif minimal remplace donc les features de réseau par des features spectrales EEG et de variabilité cardiaque, ce qui est déclaré comme un écart (fiche R7).

## 1. Résultat à reproduire

- **Où** : p. 4, tableau 3 (matrice de confusion), et le texte p. 4.
- **Valeur** : 299 essais bien classés sur 540, soit 55,37 % d'accuracy. Rappels : bas 61 % (110/180), moyen 11 % (20/180), haut 94 % (169/180). Hasard : 33 %.
- **Métrique** : matrice de confusion à 3 classes et accuracy globale. Les classes sont équilibrées (180 essais chacune).
- **Protocole** : SVM à 3 classes avec noyau RBF. Toutes les features (EEG et périphériques) sont concaténées en un seul vecteur par essai. L'ensemble est « séparé en dix plis ». Le paramètre du noyau est « choisi par validation croisée sur un pli ». Le regroupement des plis par sujet n'est pas indiqué.

| Vrai \ Prédit | Bas | Moyen | Haut | Total |
|---|---|---|---|---|
| Bas | 110 | 0 | 70 | 180 |
| Moyen | 70 | 20 | 90 | 180 |
| Haut | 11 | 0 | 169 | 180 |
| Total | 191 | 20 | 329 | 540 |

## 2. Données

- **Nom et version** : SoPMD, Dataset1 (EPFL MMSPG). Copie fournie par l'enseignant via FileSender.
- **Fichier téléchargé et ouvert** : à compléter (non, en cours d'extraction au 21/11/2026).
- **Taille** : environ 13,6 Go pour l'archive reçue ; environ 40,4 Go annoncés par l'EPFL pour Dataset1 et Dataset2 réunis.
- **Licence** : usage recherche, sans distribution commerciale, citation demandée. Les données ne sont pas redistribuées dans le dépôt, et les identifiants d'accès n'y figurent pas.
- **Format, voies, marqueurs** : à compléter.

## 3. Le pipeline

| Étape | Dans l'article | Notre choix, s'il manque une information |
|---|---|---|
| Sujets, sessions, exclusions | **Décrit** (p. 2) : 20 sujets (8 femmes, 12 hommes, 18–30 ans) ; une visite d'environ 2 h en 3 séances séparées par 10 min de pause ; 27 essais par sujet. Aucun sujet exclu ; aucune note aberrante détectée (p. 2–3, BT.500). | Vérifier que les 20 × 27 essais sont présents ; consigner toute exclusion dans le journal des décisions. |
| Unité d'observation | **Décrit implicitement** (p. 4) : un essai = une vidéo d'une minute, soit 540 essais. | Unité de classification : l'essai. Unité de conclusion et d'incertitude : **le sujet** (n = 20). |
| Cible et labels | **Décrit** (p. 2, tableau 1) : niveau d'immersion imposé ; bas = sans son, QP 36, SD ; moyen = stéréo, QP 20, HD ; haut = 5.1, QP 20, UHD. Les notes subjectives (5 critères de 1 à 9) existent mais ne servent pas de cible. | Cible = niveau imposé, comme dans l'article. Noter que le son, la compression et la résolution changent ensemble. |
| Prétraitement et artefacts | **Incomplet** (p. 3) : Butterworth d'ordre 4 entre 3 et 47 Hz ; 19 voies 10-20 parmi 256, sans liste ; ICA pour les yeux, sans critère de rejet ; la ligne de base de 10 s sert à « retirer les variations sans lien avec le stimulus » (p. 2), sans formule. Pour l'ECG, VFC rééchantillonnée à 4 Hz ; pour la respiration, débruitage par ondelettes. | À valider : correspondance EGI 256 vers 19 voies 10-20 publiée et déclarée ; filtre à phase nulle hors ligne ; correction de ligne de base = rapport ou différence entre la puissance pendant la vidéo et pendant la ligne de base ; ICA ajustée par sujet. |
| Features et normalisation | **Incomplet** (p. 3) : Granger linéaire entre paires de voies, puis features de réseau (longueur de chemin, efficacité globale et locale, clustering). VFC : moyenne, variance, fréquence cardiaque, LF 0,03–0,12 Hz, HF 0,12–0,49 Hz. Respiration : fréquence et puissance entre 0,1 et 0,4 Hz. Normalisation **absente**. | Objectif minimal : puissances de bande EEG (thêta, alpha, bêta, gamma) sur les 19 voies, corrigées par la ligne de base, avec les features VFC et respiratoires de l'article. Standardisation apprise sur l'apprentissage seulement, dans un Pipeline. |
| Modèle et hyperparamètres | **Incomplet** (p. 4) : SVM RBF à 3 classes. C et gamma ne sont pas donnés ; gamma est « choisi par validation croisée sur un pli ». | SVM RBF ; recherche de C et gamma par validation croisée **imbriquée**, sur l'apprentissage seulement. |
| Découpage apprentissage / test | **Incomplet** (p. 4) : dix plis ; regroupement par sujet non précisé. | (a) Dix plis stratifiés « comme l'article », essais mélangés, pour comparer au tableau 3. (b) Découpage par sujet (GroupKFold à 10 plis, soit 2 sujets par pli, ou leave-one-subject-out). Les deux sur les mêmes graines. |
| Métrique et agrégation | **Décrit en partie** (p. 4) : matrice de confusion cumulée sur les 540 prédictions, accuracy. | Matrice cumulée comme l'article, plus accuracy équilibrée par sujet avec moyenne, écart type et IC 95 % sur les 20 sujets. |

## 4. Ce qui ne doit jamais passer de l'apprentissage au test

- **Le sujet**, dans l'évaluation qui conclut sur de nouvelles personnes : aucun essai d'un sujet de test ne sert à l'apprentissage.
- **Les étapes qui apprennent quelque chose sur les données**, à refaire dans chaque pli sur l'apprentissage seulement :
  - la standardisation des features ;
  - le choix de C et gamma ;
  - toute sélection de features ou de voies fondée sur les labels ;
  - l'ICA, si elle est ajustée sur plusieurs sujets à la fois (par sujet et sans label, elle reste acceptable).
- La correction de ligne de base reste à l'intérieur d'un essai : elle ne crée pas de fuite.

Risques à tester (J4) :
1. Essais d'un même sujet répartis entre apprentissage et test dans les dix plis de l'article.
2. Réglage de gamma « sur un pli », peut-être sur le test.
3. Ordre des niveaux fixé dans chaque séance (bas-moyen-haut, puis moyen-bas-haut, puis haut-moyen-bas, p. 2) : le niveau est confondu avec la position dans l'expérience.
4. Le niveau bas est le seul sans son : une feature auditive suffit peut-être à le séparer.

## 5. Première baseline et premier temps de calcul

- **Baselines prévues** : classe majoritaire (33 %), règle simple sur une feature avec seuil appris sur l'apprentissage, régression logistique, puis SVM RBF.
- **Temps mesuré sur un sujet** : à compléter (lecture d'un fichier, prétraitement, features).

## 6. Plan B

Si la connectivité de Granger bloque : features spectrales EEG et VFC, déclarées comme écart. C'est déjà l'objectif minimal.

Si l'extraction des 256 voies est trop lente : extraire une seule fois les 19 voies et l'ECG, puis les sauvegarder en cache local, hors dépôt.

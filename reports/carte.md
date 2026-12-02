# Carte de reproductibilité – R7

Article : Perrin, Xu, Kroupi, Řeřábek, Ebrahimi (2015), *Multimodal Dataset for Assessment of Quality of Experience in Immersive Multimedia*, ACM MM, p. 1007–1010. Les pages citées ci-dessous renvoient au PDF de 4 pages.

Statut : **J1 validé par l'enseignant** (séance du 25/11/2026). Les choix de la colonne « Notre choix » ont été arrêtés le 21/11/2026. Le vocabulaire est défini dans `CONTEXT.md`, et les décisions difficiles à défaire sont dans `docs/adr/`.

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
- **Fichier téléchargé et ouvert** : **oui**, le 21/11/2026 : `SOP03/SOP03_SA.seg.mat` (334 Mo), lu avec `scipy.io.loadmat`.
- **Taille** : environ 13,6 Go pour l'archive reçue ; une fois extraite, 60 fichiers de signaux de 334 Mo, soit environ 20 Go, plus les vidéos. L'EPFL annonce environ 40,4 Go pour Dataset1 et Dataset2 réunis.
- **Licence** : usage recherche, sans distribution commerciale, citation demandée (`README.txt` du jeu). Les données ne sont pas redistribuées dans le dépôt, et les identifiants d'accès n'y figurent pas.

### Structure observée (README du jeu et ouverture d'un fichier)

- `EEG_ECG_Respiration_data/SOPxx/SOPxx_S{A,B,C}.seg.mat` : 20 sujets × 3 séances, au format MAT v5 exporté par Net Station 4.0.
- Chaque fichier contient une cellule `SOPxx_SYseg` de 3 × 9, avec une colonne par essai dans l'**ordre de présentation** :
  - ligne 1 : EEG, 257 × 17 500 (256 électrodes, plus la référence en voie 257, qui vaut 0) ;
  - ligne 2 : un libellé générique (`firs_Segment1` à `firs_Segment9`) ;
  - ligne 3 : 8 voies périphériques × 17 500. L'ECG est en voie 3 ; Resp1 (thorax) en voie 5 ; Resp2 (abdomen) en voie 6.
- 17 500 échantillons à 250 Hz, soit 70 s : 10 s de ligne de base (échantillons 1 à 2 500), puis 60 s de vidéo. Les essais sont **déjà segmentés**.
- Les signaux sont **bruts** : pas de filtre, avec un décalage continu important (par exemple −13 600 µV sur une voie).
- `Impedances_0` contient l'impédance de chaque électrode ; une électrode est jugée valide sous 50 kΩ. Pour SOP03_SA, 4 électrodes sur 257 dépassent ce seuil.
- `DIN_1` contient les marqueurs de début de vidéo (FING), placés à l'échantillon 2 501.
- **Les labels ne sont pas dans les fichiers de signaux.** Le niveau de chaque essai se lit dans `Stimuli/Permutations/PermutationsY.mat` (9 × 20 : colonne = sujet, ligne = rang de présentation). Le préfixe du nom de fichier donne le niveau : `NA_LQ_SD` = bas, `SA_HQ_HD` = moyen, `5A_HQ_UD` = haut. La séquence est indiquée par `C1` à `C9`.
- `SubjectiveRatings/SubjectiveRatings.xlsx` contient un onglet par sujet, avec 5 notes par essai dans l'ordre de présentation (vérifié pour SOP3). Q1 = contenu apprécié, Q2 = qualité vidéo, Q3 = audio, Q4 = **immersion ressentie**, Q5 = conscience de l'environnement. On y trouve aussi des informations sur les sujets (âge, latéralité, fatigue, café…).

### Points d'attention signalés par le README du jeu

- 7 fichiers ont des marqueurs FING erronés : SOP1_SA, SOP1_SC, SOP2_SA, SOP2_SC, SOP4_SB, SOP17_SC et SOP18_SB. Les bons marqueurs sont dans `Tech_Markup`. **Vérifié le 21/11/2026** (`python -m r7.check_markers`, résultat dans `results/marker_offsets.csv`) :
  - dans les 7 séances, le découpage fourni suit exactement `Tech_Markup` (décalage de 0,0 s) ; les marqueurs `DIN_1` erronés s'en écartent de 36 à 108 ms au plus ;
  - 3 essais n'ont pas de marqueur `DIN_1` (SOP01_SA rang 3, SOP02_SA rang 1, SOP02_SC rang 5), mais `Tech_Markup` les couvre ; aucun essai n'a de découpage invérifiable ;
  - **décision** (règle de l'ADR 0002 appliquée sans changement) : aucune séance exclue, les 540 essais sont gardés. L'analyse de sensibilité sans les 7 séances reste prévue.
- Le signal ECG est **inversé** pour tous les sujets sauf SOP4 (README) : il faut corriger la polarité avant de détecter les pics R. **Vérifié le 21/11/2026** (`python -m r7.eda`, asymétrie de l'ECG filtré entre 5 et 30 Hz, `results/session_quality.csv`) : le README est conforme pour 57 séances sur 60. **SOP13 n'est pas inversé non plus** (asymétrie de +3,0 à +3,1 sur ses 3 séances, comme SOP4). SOP14 a une asymétrie très faible (−0,3 à −0,4), donc un ECG à inspecter avant d'en tirer la variabilité cardiaque. **Décision (24/11/2026)** : la polarité est déterminée à partir des données (signe de l'asymétrie, `r7.features.ecg_polarity`) et non du README. Inspection de SOP14 : son ECG est propre mais **biphasique** (lobes positif et négatif de même taille, d'où l'asymétrie proche de 0). Les instants des battements sont les mêmes quel que soit le lobe retenu. On contrôle que les intervalles RR sont plausibles (entre 0,33 et 1,5 s) pour chaque essai.

### Qualité des séances (21/11/2026, `results/session_quality.csv`)

- Électrodes au-dessus de 50 kΩ : médiane de 5 sur 256 par séance (de 0 à 21). Parmi les 19 voies 10-20, seules **P4 dans SOP03_SC** et **F8 dans SOP14_SA** sont concernées. Elles seront interpolées.
- Aucune voie plate.
- Lecture et prétraitement des 60 séances : 95 s sur le PC du groupe.
- La voie 31 est placée entre les yeux, les voies 91 et 216 sous les oreilles. Ce sont des candidates pour un EOG approximatif.

## 3. Le pipeline

| Étape | Dans l'article | Notre choix, s'il manque une information |
|---|---|---|
| Sujets, sessions, exclusions | **Décrit** (p. 2) : 20 sujets (8 femmes, 12 hommes, 18–30 ans) ; une visite d'environ 2 h en 3 séances séparées par 10 min de pause ; 27 essais par sujet. Aucun sujet exclu ; aucune note aberrante détectée (p. 2–3, BT.500). L'article ne mentionne pas les 7 séances à marqueurs erronés signalées par le README du jeu. | Les 540 essais, sauf une séance à marqueurs erronés dont le décalage dépasse 1 s (ADR 0002). Analyse de sensibilité sans les 7 séances. Chaque exclusion est consignée dans le journal. |
| Unité d'observation | **Décrit implicitement** (p. 4) : un essai = une vidéo d'une minute, soit 540 essais. | **Une ligne par essai**, sans découpage en fenêtres pour éviter la pseudo-réplication. Unité de conclusion et d'incertitude : **le sujet** (n = 20). |
| Cible et labels | **Décrit** (p. 2, tableau 1) : niveau d'immersion imposé ; bas = sans son, QP 36, SD ; moyen = stéréo, QP 20, HD ; haut = 5.1, QP 20, UHD. Les notes subjectives (5 critères de 1 à 9) existent mais ne servent pas de cible. | Cible = **niveau imposé**, lu dans `Stimuli/Permutations`. La note d'immersion (Q4) est réservée à l'extension. Le son, la compression et la résolution changent ensemble : un effet ne peut pas être attribué à l'un des trois. |
| Prétraitement et artefacts | **Incomplet** (p. 3) : Butterworth d'ordre 4 entre 3 et 47 Hz ; 19 voies 10-20 parmi 256, sans liste ; ICA pour les yeux, sans critère de rejet ; la ligne de base de 10 s sert à « retirer les variations sans lien avec le stimulus » (p. 2), sans formule. Pour l'ECG, VFC rééchantillonnée à 4 Hz ; pour la respiration, débruitage par ondelettes. | Butterworth d'ordre 4 entre 3 et 47 Hz, à phase nulle (hors ligne). Re-référencement à la moyenne des électrodes valides, puis extraction des 19 voies selon une correspondance EGI vers 10-20 publiée dans le dépôt (ADR 0003). Une voie dont l'impédance dépasse 50 kΩ est interpolée par splines sphériques, et c'est noté dans le journal. **Pas d'ICA** dans le pipeline minimal (écart déclaré) ; une ICA automatique par séance, guidée par l'électrode 31, reste une variante possible. ECG : polarité corrigée (inversée chez tous les sujets sauf SOP4). |
| Features et normalisation | **Incomplet** (p. 3) : Granger linéaire entre paires de voies, puis features de réseau (longueur de chemin, efficacité globale et locale, clustering). VFC : moyenne, variance, fréquence cardiaque, LF 0,03–0,12 Hz, HF 0,12–0,49 Hz. Respiration : fréquence et puissance entre 0,1 et 0,4 Hz. Normalisation **absente**. | Objectif minimal (écart déclaré par rapport à Granger) : puissance thêta (4–8 Hz), alpha (8–13 Hz), bêta (13–30 Hz) et gamma (30–47 Hz) sur les 19 voies, en **log-rapport à la ligne de base**, soit 76 features. On y ajoute les features VFC et respiratoires de l'article, sur les deux ceintures. Toutes sont concaténées. Standardisation apprise sur l'apprentissage seulement, dans un Pipeline. Pas de normalisation par sujet. |
| Modèle et hyperparamètres | **Incomplet** (p. 4) : SVM RBF à 3 classes. C et gamma ne sont pas donnés ; gamma est « choisi par validation croisée sur un pli ». | Échelle de baselines évaluées sur les mêmes plis : classe majoritaire, arbre de profondeur 1, régression logistique multinomiale, puis SVM RBF. Le choix de C et gamma se fait par validation croisée **imbriquée**, sur l'apprentissage seulement. |
| Découpage apprentissage / test | **Incomplet** (p. 4) : dix plis ; regroupement par sujet non précisé. | (a) **Découpage comme l'article** : dix plis stratifiés, essais mélangés, répétés 5 fois avec des graines fixées, uniquement pour comparer au tableau 3. (b) **Découpage par sujet**, pour la conclusion principale : GroupKFold à 10 plis de 2 sujets (ADR 0001). |
| Métrique et agrégation | **Décrit en partie** (p. 4) : matrice de confusion cumulée sur les 540 prédictions, accuracy. | Matrice de confusion cumulée, comme l'article (pour la répétition médiane du découpage (a)). Accuracy équilibrée par sujet : moyenne et IC 95 % par bootstrap sur les 20 sujets. Comparaisons entre modèles appariées : test de Wilcoxon sur les 20 sujets, mêmes plis. |

### Écarts de calcul des features (J2, `src/r7/features.py`)

- **Respiration** : l'article débruite par ondelettes ; nous utilisons un passe-bande de 0,05 à 1 Hz, puis une détection de pics (fréquence) et la puissance entre 0,1 et 0,4 Hz (Welch, fenêtres de 30 s).
- **ECG** : les pics R sont détectés par seuil, après un filtre de 5 à 30 Hz. Les intervalles RR sont rééchantillonnés à 4 Hz, comme dans l'article. On en tire la moyenne et la variance des RR, la fréquence cardiaque, et la puissance LF et HF (en log).
- **Ligne de base** : elle n'est utilisée que pour l'EEG (log-rapport). 10 s sont trop courtes pour estimer la variabilité cardiaque ou la respiration : leurs features sont calculées sur les 60 s de vidéo seulement.
- **Interpolation** : les électrodes à plus de 50 kΩ sont interpolées par splines sphériques (MNE), après la référence moyenne calculée sans elles.

## 4. Ce qui ne doit jamais passer de l'apprentissage au test

- **Le sujet**, dans l'évaluation qui conclut sur de nouvelles personnes : aucun essai d'un sujet de test ne sert à l'apprentissage.
- **Les étapes qui apprennent quelque chose sur les données**, à refaire dans chaque pli sur l'apprentissage seulement :
  - la standardisation des features ;
  - le choix de C et gamma ;
  - toute sélection de features ou de voies fondée sur les labels ;
  - l'ICA, si elle est ajustée sur plusieurs sujets à la fois (par sujet et sans label, elle reste acceptable).
- La correction de ligne de base reste à l'intérieur d'un essai : elle ne crée pas de fuite.

Risques identifiés. Sont testés à J4 : n° 1 (faiblesse principale) et n° 3 (test complémentaire). Les n° 2 et 4 iront dans les limites du rapport.
1. Essais d'un même sujet répartis entre apprentissage et test dans les dix plis de l'article.
2. Réglage de gamma « sur un pli », peut-être sur le test.
3. **Présentation par blocs**, confirmée par les fichiers `Permutations` : dans chaque séance, les 3 essais d'un même niveau se suivent. Séance A : bas, bas, bas, moyen ×3, haut ×3 ; séance B : moyen ×3, bas ×3, haut ×3 ; séance C : haut ×3, moyen ×3, bas ×3. Seul l'ordre à l'intérieur d'un bloc et le choix des séquences varient. Conséquences :
   - des essais voisins dans le temps partagent à la fois le label et l'état du signal (dérive, impédances, vigilance). Un découpage aléatoire peut donc exploiter cette proximité, même sans fuite entre sujets ;
   - le niveau haut arrive en fin de séance dans 2 séances sur 3 : il est en partie confondu avec la fatigue.
   - Test retenu : prédire la **position du bloc** (début, milieu ou fin) avec les mêmes features et le même découpage par sujet. La piste « laisser une séance de côté » est citée dans les limites.

**Règle de conclusion pour le risque n° 1**, fixée avant le calcul : le mélange des sujets gonfle le score si l'accuracy équilibrée par sujet est plus haute d'au moins 5 points avec le découpage comme l'article qu'avec le découpage par sujet, avec un test de Wilcoxon apparié à p < 0,05 sur 20 sujets. Sinon, on conclut que l'effet n'est pas démontré.

**Extension prévue** (pré-enregistrement détaillé à J4) : prédire la note d'immersion ressentie (Q4) plutôt que le niveau imposé.
4. Le niveau bas est le seul sans son : une feature auditive suffit peut-être à le séparer.

## 5. Première baseline et premier temps de calcul

- **Baselines prévues** : classe majoritaire (33 %), règle simple sur une feature avec seuil appris sur l'apprentissage, régression logistique, puis SVM RBF.
- **Temps mesuré** (21/11/2026, sur une séance, SOP03_SA, dans un environnement de test et pas encore sur le PC du groupe) :
  - lecture du fichier : 0,3 s ;
  - filtre de Butterworth d'ordre 4 entre 3 et 47 Hz, puis Welch, sur les 256 voies et les 9 essais : 2,6 s.
  - Estimation pour le jeu complet (60 fichiers) : quelques minutes. Le volume n'est pas un obstacle : le coût sera surtout dans l'ICA et dans Granger, s'il est tenté.
- Sur le PC du groupe (24/11/2026) : features des 540 essais en 150 s, baseline complète en environ 1 min.

### Première baseline (24/11/2026, `python -m r7.baseline`, `results/baseline_scores.csv`)

85 features (76 EEG, 5 ECG, 4 respiration). Accuracy équilibrée par sujet : moyenne sur 20 sujets, IC 95 % bootstrap. Pour le découpage comme l'article : moyenne ± écart type sur 5 graines.

| Modèle | Découpage par sujet | Découpage comme l'article |
|---|---|---|
| Classe majoritaire | 0,333 | 0,333 |
| Arbre à un seuil | 0,465 [0,430 ; 0,502] | 0,476 ± 0,005 |
| Régression logistique | 0,535 [0,480 ; 0,589] | 0,544 ± 0,011 |
| SVM RBF | 0,556 [0,502 ; 0,609] | 0,574 ± 0,020 |

- **Reproduction** : avec le découpage comme l'article, l'accuracy globale du SVM est de 0,574, contre 0,554 dans l'article (tableau 3).
- **Matrice de confusion** du SVM, découpage comme l'article (graine médiane, lignes = vrai) : bas 127/40/13, moyen 51/67/62, haut 23/44/113. La matrice est plus équilibrée que celle de l'article (bas 110/0/70, moyen 70/20/90, haut 11/0/169), mais le niveau moyen reste le moins bien reconnu (37 %).
- **Premier regard** sur le risque n° 1 : l'écart entre les deux découpages est d'environ 2 points, sous le seuil de 5 points. Le test formel (Wilcoxon apparié) reste à faire à J4, avec la règle inchangée.
- Le découpage par sujet ne neutralise pas le risque n° 3 (ordre par blocs) : une signature du moment dans la séance peut se généraliser d'un sujet à l'autre. Elle sera testée à J4.

## 6. Plan B

Si la connectivité de Granger bloque : features spectrales EEG et VFC, déclarées comme écart. C'est déjà l'objectif minimal.

Si l'extraction des 256 voies est trop lente : extraire une seule fois les 19 voies et l'ECG, puis les sauvegarder en cache local, hors dépôt.

# Pré-enregistrement J4 – Vérification et extension

Rédigé et validé par le groupe le 02/12/2026, **avant tout calcul des expériences 2 et 3**. Ce fichier est versionné dans un commit séparé, antérieur au code qui exécute les expériences : l'historique Git en fait foi. Toute modification ultérieure de ce fichier devra être signalée comme un écart au pré-enregistrement, dans le rapport.

Vocabulaire : voir `CONTEXT.md`. Données : les 540 essais de SoPMD Dataset1, 85 features par essai (`python -m r7.features`), aucune exclusion (ADR 0002).

Unité statistique pour toutes les expériences : **le sujet** (n = 20). Les scores sont calculés sujet par sujet, puis comparés avec un test de Wilcoxon apparié, ou à une valeur de référence. Seuil : α = 0,05. Aucune correction pour tests multiples : chaque expérience répond à une question distincte, fixée à l'avance.

---

## Expérience 1 – Faiblesse principale : le mélange des sujets entre plis

- **Hypothèse** : les dix plis aléatoires de l'article, où les essais d'un même sujet sont à la fois en apprentissage et en test, gonflent le score par rapport à une évaluation sur des sujets jamais vus.
- **Comparaison** : l'accuracy équilibrée du SVM RBF pour chaque sujet. On compare le découpage comme l'article (moyenne des 5 graines) au découpage par sujet. Les features, les modèles et la recherche d'hyperparamètres sont ceux de la baseline (`python -m r7.baseline`).
- **Règle de conclusion** (fixée le 21/11/2026, carte section 4) : on conclut que « le mélange des sujets gonfle le score » si l'écart moyen (comme l'article moins par sujet) est **d'au moins 5 points** **et** si le test de Wilcoxon apparié bilatéral donne **p < 0,05**. Sinon : « l'effet n'est pas démontré ».
- **Transparence** : les moyennes des deux découpages ont déjà été observées lors de la première baseline (24/11/2026 : 57,4 % contre 55,6 %). La règle avait été fixée avant, le 21/11, et elle n'est pas modifiée. Seul le test formel reste à calculer.

## Expérience 2 – Test complémentaire : l'ordre par blocs

- **Hypothèse** : les features contiennent une signature du moment dans la séance (dérive du signal, fatigue), qui pourrait aider à prédire le niveau, puisque le niveau haut est en fin de séance 2 fois sur 3.
- **Données** : **uniquement les 180 essais de niveau bas**. Dans ce niveau, chaque sujet a 3 essais au début, 3 au milieu et 3 à la fin d'une séance (séances A, B et C). La position n'y est donc pas confondue avec le niveau.
- **Modification** : la cible devient la position du bloc (début, milieu, fin). Le modèle est le SVM RBF de la baseline, avec la même grille et une validation croisée imbriquée. Le découpage est par sujet (10 plis de 2 sujets).
- **Métrique** : l'accuracy équilibrée de chaque sujet (20 valeurs, 3 essais par classe et par sujet).
- **Référence** : le hasard, à 1/3.
- **Règle de conclusion** : on conclut que « les features contiennent une signature du temps qui passe » si l'accuracy équilibrée moyenne est supérieure à 1/3, avec un test de Wilcoxon unilatéral (scores des sujets contre 1/3) à **p < 0,05**. Sinon : « aucune signature temporelle n'est démontrée ».
- **Limite déclarée** : la position est aussi liée à la séance (A, B ou C) et donc au contenu des séquences. Un résultat positif montre que l'information « moment de l'expérience » est accessible, pas son origine exacte.

## Expérience 3 – Extension : la note d'immersion ressentie

- **Question** : la physiologie apporte-t-elle une information sur le **ressenti** (note Q4, de 1 à 9) au-delà de ce que le **niveau imposé** explique déjà ?
- **Référence (R)** : un modèle qui ne connaît que le niveau imposé. Il prédit, pour chaque niveau, la moyenne de Q4 observée sur les sujets d'apprentissage.
- **Modèle testé (M)** : une régression ridge sur le niveau imposé (3 indicatrices) et les 85 features. Imputation et standardisation sont apprises sur l'apprentissage seulement. Le paramètre α ∈ {0,1 ; 1 ; 10 ; 100 ; 1000} est choisi par validation croisée interne regroupée par sujet (5 plis), selon l'erreur absolue moyenne.
- **Découpage** : par sujet, 10 plis de 2 sujets, identiques pour R et M.
- **Métrique** : l'erreur absolue moyenne (MAE) entre la note prédite et la note donnée, calculée pour chaque sujet sur ses 27 essais de test.
- **Règle de conclusion** : on conclut que « la physiologie apporte une information sur le ressenti au-delà du niveau imposé » si la MAE de M est plus faible que celle de R, avec un test de Wilcoxon apparié unilatéral (M < R) à **p < 0,05**. Sinon : « la physiologie suit le stimulus, pas le ressenti, au sens de ce test ». Les deux conclusions sont recevables.
- **Descriptif, non décisionnel** : la corrélation de Spearman entre notes prédites et données, par sujet, pour R et M.

---

## Ce qui ne sera pas fait, pour éviter de choisir après coup

- Pas de changement de features, de modèle ou de seuil après avoir vu les résultats des expériences 2 et 3.
- Pas de sélection de sujets.
- Si une erreur de code est trouvée après le calcul, elle sera corrigée et le calcul relancé. La correction et ses deux résultats seront décrits dans le rapport.

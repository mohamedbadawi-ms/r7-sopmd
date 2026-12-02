# Résultats de J4 – Vérification et extension

Exécution du 02/12/2026 (`python -m r7.j4`). Les règles appliquées sont celles de `reports/preregistration.md`, versionné sur GitHub avant le code de calcul. Elles n'ont pas été modifiées. Détails par sujet : `results/j4_exp1_mixing.csv`, `results/j4_exp2_position.csv`, `results/j4_exp3_rating.csv`. Synthèse : `results/j4_summary.csv`. Figure : `figures/j4_extension.png`.

| Expérience | Statistique (20 sujets) | p | Conclusion selon la règle pré-enregistrée |
|---|---|---|---|
| 1 – Mélange des sujets (faiblesse principale) | Écart moyen de +1,8 point (comme l'article moins par sujet) ; seuil : 5 points | 0,49 (bilatéral) | **Effet non démontré** |
| 2 – Position du bloc, niveau bas seulement | Accuracy équilibrée de 44,4 % (hasard : 33,3 %) | 0,005 (unilatéral) | **Les features contiennent une signature du temps qui passe** |
| 3 – Note ressentie (extension) | Erreur absolue moyenne : modèle 1,21, référence 1,09 (points sur 9) | > 0,99 (unilatéral, M < R) | **La physiologie suit le stimulus, pas le ressenti (au sens de ce test)** |

## Lecture

**1. Le mélange des sujets n'explique pas le score de l'article.** Évaluer sur des sujets jamais vus ne fait perdre que 1,8 point en moyenne, et l'écart n'est pas significatif. Certains sujets perdent beaucoup (S5 et S14, voir J3), mais d'autres gagnent : l'effet ne se retrouve pas en moyenne. La faiblesse que la fiche demandait de tester n'est donc pas, ici, ce qui fait le score.

**2. En revanche, les features « savent » à quel moment de la séance on est.** Parmi les seuls essais de niveau bas, où la position n'est pas liée au niveau, le modèle reconnaît le début, le milieu ou la fin de la séance nettement au-dessus du hasard (44 % contre 33 %). Or, dans ce protocole, le niveau haut est en fin de séance 2 fois sur 3, et le niveau moyen jamais. Une partie des 55 à 57 % obtenus sur le niveau peut donc venir de cette information temporelle (dérive du signal, fatigue, séchage du gel) plutôt que de l'immersion. **C'est la réponse la plus importante à la question de la fiche** : le modèle apprend en partie *le moment de l'expérience*.
- *Limite pré-enregistrée* : la position est aussi liée à la séance (A, B ou C) et donc aux séquences vues. Le résultat montre que l'information est accessible, pas son origine exacte.
- *Ce qu'il faudrait pour trancher* (piste, non faite) : un protocole où l'ordre des niveaux serait contrebalancé, ou bien une correction de la dérive au fil de la séance.

**3. La physiologie n'aide pas à prédire le ressenti au-delà du niveau imposé.** Connaître seulement le niveau donne une erreur de 1,09 point sur 9. Ajouter les 85 features l'augmente à 1,21, et le modèle fait moins bien que la référence pour 18 sujets sur 20. Avec 486 essais d'apprentissage et 88 variables, les features ajoutent surtout du bruit (sur-apprentissage). Au sens de ce test, les signaux physiologiques suivent le stimulus, pas l'expérience vécue. Cela rejoint une observation de J2 : les sujets distinguent mal le moyen du haut (6,4 contre 6,9 sur 9), alors que le modèle les distingue en partie.

## Réponse à la question de la fiche R7

*Le modèle apprend-il un niveau de stimulation, un ressenti, un contenu ou la signature du sujet ?*

- **La signature du sujet** : peu, en moyenne (expérience 1). Elle compte toutefois pour quelques sujets.
- **Le ressenti** : non, au-delà du niveau imposé (expérience 3).
- **Le niveau de stimulation** : en partie, surtout l'absence de son du niveau bas, le mieux reconnu (78 % par sujet, J3).
- **Le moment de l'expérience** : oui, de façon démontrée (expérience 2). Avec la présentation par blocs, c'est un confondant sérieux du protocole, que l'article ne discute pas.

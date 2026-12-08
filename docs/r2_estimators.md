# R2 — Estimateurs causaux et diagnostics (Q4–Q6)

Cette contribution complète la branche `R2-causal-estimators` à partir de l'énoncé du projet. Elle s'appuie sur le socle `projet_causal.py` de R1 et conserve les données brutes dans `donnees/` (non versionnées).

## Q4 — Score de propension, support commun et équilibre

- Le score est estimé par régression logistique ou gradient boosting avec `cp.score_propension`. Les distributions traités/témoins sont tracées sur l'échelle logit, comme demandé dans l'énoncé.
- Le support est défini par l'intervalle observé du score chez les traités. On conserve tous les traités et uniquement les témoins situés dans cet intervalle : l'ATT cible les traités, et l'exclusion de traités changerait la population cible.
- Les poids ATT sont (1) pour les traités et (e(X)/(1-e(X))) pour les témoins, normalisés pour que leur somme soit égale au nombre de traités.
- Le love plot compare les SMD avant et après pondération. (|SMD|<0,1) est un seuil diagnostique pratique, pas un test de significativité ni une preuve d'absence de confusion non observée.
- L'ESS des témoins pondérés est ((sum_i w_i)^2/sum_i w_i^2). Une ESS nettement inférieure au nombre de témoins retenus signale des poids concentrés et une estimation potentiellement instable.

## Q5 — ATT : g-computation, IPW, appariement et AIPW

Les quatre estimateurs sont calculés sur l'échantillon NSW traité + CPS, après restriction au support commun :

1. **G-computation** : apprendre (m_0(X)=E[Ymid X,T=0]) sur les témoins puis moyenner (Y_i-hat m_0(X_i)) chez les traités.
2. **IPW** : comparer la moyenne des résultats traités à la moyenne pondérée des témoins, avec poids ATT (e(X)/(1-e(X))).
3. **Appariement** : un plus proche voisin avec remise sur le logit du score de propension.
4. **AIPW** : combiner le modèle d'issue et le score de propension. Sous positivité et ignorabilité conditionnelle, il est consistant si au moins l'un des deux modèles de nuisance est correctement spécifié.

Les intervalles sont obtenus par bootstrap stratifié par traitement. À chaque réplication, le pipeline réestime le score, redéfinit le support et recalcule les poids : réutiliser le score initial sous-estimerait l'incertitude. Le forest plot inclut les sept lignes demandées : comparaison naïve NSW/CPS, MCO simple sur l'échantillon observationnel, quatre estimateurs ATT et référence expérimentale NSW. Les deux premières comparaisons ont leurs IC respectifs (Welch pour la naïve, HC3 pour le MCO) ; les quatre ATT ont des IC bootstrap. La référence expérimentale est la différence de moyennes NSW (IC de Welch).

## Q6 — Placebo sur le revenu de 1975

`re75` précède le programme : le traitement ne peut pas l'avoir causé. On réestime IPW et AIPW en prenant `re75` comme résultat et en excluant `re75` et `u75` de l'ajustement ; seules les covariables antérieures à 1975 (dont `re74`, `u74` et la démographie) sont utilisées. La même comparaison IPW/AIPW est répétée dans l'essai randomisé en utilisant la probabilité d'assignation connue (185/445), avec bootstrap ; la différence brute NSW est aussi rapportée comme référence.

Un effet placebo observationnel sensiblement différent de zéro est un signal contre la stratégie d'identification (confusion résiduelle, mauvais recouvrement ou spécification inadéquate). Un placebo proche de zéro est rassurant mais ne démontre pas l'ignorabilité : la motivation et les capacités restent potentiellement non observées.

## Reproduction

```bash
python scripts/r2_estimators.py --bootstrap 200 --modele logit
python scripts/r2_estimators.py --bootstrap 200 --modele gbm
python -m pytest -q test_socle.py test_r2_estimators.py
```

Les résultats sont écrits sous `results/R2/` : support, love plot, forest plot, tableaux ATT et placebo, résumé JSON. Les chiffres réels ne doivent être reportés dans le rendu qu'après exécution avec les CSV du projet et inspection des diagnostics.


## Réponses rédigées — trame Q4–Q6 à finaliser avec les sorties réelles

### Q4 — Recouvrement et équilibre (3–6 lignes)

On restreint les témoins seulement parce que l'estimand visé est l'ATT : la population cible est celle des bénéficiaires NSW. Retirer des traités modifierait cette population et donc la question causale. Un `|SMD| < 0,1` indique un déséquilibre faible sur la covariable observée, mais ne prouve ni l'équilibre sur les facteurs non mesurés ni l'ignorabilité. L'ESS résume le nombre de témoins effectivement informatifs après pondération ; une ESS faible signale des poids concentrés et une incertitude potentiellement élevée.

### Q5 — Comparaison des estimateurs (3–6 lignes)

La référence est l'effet mesuré dans l'essai NSW, avec son IC de Welch. On juge les quatre estimateurs observationnels à la fois par leur proximité avec cette référence et par la largeur de leurs IC bootstrap ; l'estimateur le plus proche n'est pas nécessairement le plus précis. L'AIPW est doublement robuste : sous positivité et ignorabilité conditionnelle, il reste consistant si le modèle d'issue des témoins ou le score de propension est correctement spécifié. Retrouver la référence expérimentale ne démontre toutefois pas l'ignorabilité : des biais non observés peuvent subsister ou se compenser.

**À compléter après exécution sur les CSV** : « Les estimateurs les plus proches de la référence sont … ; l'IC le plus étroit est celui de …, le plus large celui de … . »

### Q6 — Placebo et conclusion décideur public (5 lignes)

Le revenu de 1975 précède le programme : un effet estimé non nul ne peut donc pas être causal et révèle une fragilité de la comparaison observationnelle (confusion résiduelle, recouvrement insuffisant ou modèle mal spécifié). Un placebo proche de zéro est rassurant, mais ne prouve pas l'ignorabilité, notamment parce que la motivation et les capacités ne sont pas observées. La comparaison avec le placebo de l'essai randomisé sert de contrôle : l'assignation aléatoire doit rendre l'effet placebo compatible avec zéro. Pour un décideur public, l'effet sur le revenu de 1978 doit être présenté avec son IC, les diagnostics de support et cette limite d'identification. Une généralisation de la politique exige donc prudence et suivi, et non le seul constat d'un estimateur proche de l'essai.

**À compléter après exécution** : citer l'ATT estimé et son IC, la valeur du placebo observationnel et son IC, puis indiquer s'ils concordent avec les résultats de l'essai.

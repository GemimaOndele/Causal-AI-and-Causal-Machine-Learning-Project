# Résultats réels R2 — validation sur données NSW/CPS

**Exécution validée la plus récente sur la branche R2 :** GitHub Actions, workflow « Tests scientifiques », run [49849540149](https://github.com/GemimaOndele/Causal-AI-and-Causal-Machine-Learning-Project/actions/runs/49849540149), commit `704ade23d76ce958f7647551b601adbfad638c43`. Les deux jobs `tests` et `real-data-r2` sont terminés avec succès. Le job tests exécute `pytest -q test_socle.py test_r2_estimators.py` ; le job réel audite les CSV, vérifie les effectifs, exécute Q4–Q6 avec logit et GBM, valide les résultats et archive les artefacts sans données brutes.

Les deux jobs du dernier run sont passés : tests automatisés `test_socle.py` et `test_r2_estimators.py` (**22 tests réussis**) puis exécution de Q4–Q6 sur les données réelles avec les modèles logit et gradient boosting. Le job réel a validé les dix SMD à chaque étape, la cohérence CSV/JSON, les huit IC ATT et les placebos. Aucun échec n'est signalé dans ce run. Le contrôle automatique `scripts/validate_r2_results.py` vérifie les dix SMD à chaque étape, la cohérence CSV/JSON, les huit IC ATT, les placebos observationnels et randomisés. Les IC des estimateurs ATT et des placebos IPW/AIPW utilisent **200 réplications bootstrap stratifiées**, avec réestimation du score de propension et du support à chaque réplication. La différence brute NSW randomisée utilise un IC de Welch, pas un bootstrap. L'artefact `r2-real-data-results` contient les CSV, JSON et figures produits.

Audit des données : NSW 445 observations (185 traités, 260 témoins randomisés), CPS 15 992 témoins, Hillstrom 64 000 clients (21 307 Mens, 21 387 Womens, 21 306 No E-Mail). Aucun manquant dans les colonnes auditées. Les données brutes ne sont pas ajoutées au dépôt.

## Q4 — Score de propension, support commun et équilibre

| Diagnostic | Logit | Gradient boosting |
|---|---:|---:|
| Témoins CPS initiaux | 15 992 | 15 992 |
| Témoins conservés sur support commun | 5 796 (36,2 %) | 2 730 (17,1 %) |
| ESS des témoins pondérés | 106,2 | 71,1 |
| Max. `|SMD|` avant restriction | 2,4277 | 2,4277 |
| Max. `|SMD|` après support, sans poids | 2,1411 | 1,8902 |
| Max. `|SMD|` après pondération ATT | **0,0888** | **0,0653** |

Les trois colonnes SMD sont calculées avec le même écart-type groupé de référence, fixé sur l'échantillon initial. Le support est défini par l'étendue du score chez les traités : les 185 traités sont conservés et seuls les témoins hors de cette étendue sont retirés. Cette règle préserve la population cible de l'ATT. La restriction seule améliore déjà l'équilibre (SMD maximal de 2,4277 à 2,1411 pour le logit et 1,8902 pour le GBM), mais ne suffit pas. Après pondération ATT, les deux modèles passent le seuil diagnostique usuel de 0,1 : 0,0888 pour le logit et 0,0653 pour le GBM. Le GBM obtient le meilleur équilibre mesuré, mais ne conserve que 2 730 témoins et son ESS est de 71,1, contre 106,2 pour le logit. Ce compromis indique une pondération plus concentrée et une précision potentiellement plus fragile. Le seuil `|SMD| < 0,1` et l'ESS décrivent les covariables observées et la concentration des poids ; ils ne prouvent pas l'absence de confusion non observée.

## Q5 — ATT sur le revenu de 1978 (`re78`)

Référence expérimentale NSW : **1 794 $**, IC de Welch à 95 % **[474 ; 3 115]** (185 traités, 260 témoins).

Comparaison naïve NSW traité vs CPS : **−8 498 $**, IC de Welch à 95 % **[−9 648 ; −7 347]**. Le MCO simple `re78 ~ treat` donne également −8 498 $ (IC HC3 **[−9 644 ; −7 351]**) : sans covariables, il reproduit le contraste brut.

| Score | Estimateur | ATT ($) | IC à 95 % | SE bootstrap ($) |
|---|---|---:|---:|---:|
| Logit | G-computation | 1 600 | [135 ; 2 863] | 680 |
| Logit | IPW | 1 604 | [−89 ; 3 092] | 823 |
| Logit | Appariement | 1 339 | [−244 ; 3 406] | 1 029 |
| Logit | AIPW | 1 388 | [−21 ; 2 945] | 811 |
| GBM | G-computation | 1 652 | [119 ; 2 939] | 710 |
| GBM | IPW | 1 794 | [500 ; 3 504] | 811 |
| GBM | Appariement | 1 509 | [244 ; 4 665] | 1 173 |
| GBM | AIPW | 1 541 | [301 ; 3 026] | 762 |

Les huit intervalles bootstrap calculés contiennent la référence expérimentale de 1 794 $. Les estimations ponctuelles corrigées se situent entre 1 339 $ et 1 794 $ avec le logit, et entre 1 509 $ et 1 794 $ avec le GBM. **Réserve d'inférence :** pour l'appariement au plus proche voisin avec remise et nombre fixe de voisins, le bootstrap ordinaire peut être inconsistant (Abadie & Imbens, 2008). Son intervalle est présenté pour la comparaison demandée, mais ne doit pas être interprété comme une garantie de couverture à 95 %. La g-computation a le plus petit SE parmi les estimateurs testés pour les deux scores ; l'appariement GBM a le plus grand. L'AIPW est doublement robuste au sens suivant : sous positivité et ignorabilité conditionnelle, il est consistant si le modèle d'issue des témoins ou le score de propension est correctement spécifié. La proximité des estimations avec l'essai ne démontre toutefois pas l'ignorabilité : des facteurs non observés peuvent encore biaiser ou compenser les biais.

## Q6 — Placebo sur le revenu de 1975 (`re75`)

`re75` est mesuré avant le programme. Il est donc utilisé comme résultat placebo, en excluant `re75` et `u75` de l'ajustement. Seules les covariables pré-1975 sont utilisées. Les intervalles IPW et AIPW sont des IC percentile bootstrap stratifiés à 95 % (200 réplications). L'intervalle de la différence brute NSW randomisée est un IC de Welch à 95 %.

| Échantillon | Score | Méthode | Effet placebo ($) | IC à 95 % (méthode précisée) |
|---|---|---|---:|---:|
| NSW traités vs CPS | Logit | IPW | −1 437 | [−2 372 ; −556] |
| NSW traités vs CPS | Logit | AIPW | −1 540 | [−2 839 ; −697] |
| NSW traités vs CPS | GBM | IPW | −1 014 | [−1 744 ; −157] |
| NSW traités vs CPS | GBM | AIPW | −1 262 | [−1 785 ; −696] |
| NSW randomisé | Probabilité connue 185/445 | IPW | 265 | [−232 ; 747] |
| NSW randomisé | Probabilité connue 185/445 | AIPW | 182 | [−237 ; 647] |
| NSW randomisé | Différence brute | — | 265 | [−335 ; 865] |

Dans la comparaison observationnelle NSW traité + CPS, les quatre IC placebo excluent zéro : les estimateurs détectent une différence préexistante sur `re75`, que le programme ne peut pas avoir causée. Cela révèle une sélection résiduelle et fragilise l'interprétation causale de la comparaison CPS, malgré la proximité des ATT sur `re78` avec la référence expérimentale. Dans l'essai randomisé, les trois IC placebo contiennent zéro, ce qui est cohérent avec l'assignation aléatoire. Le placebo ne permet pas d'identifier à lui seul la source du biais et un placebo nul ne prouverait pas l'ignorabilité.

## Réponses Q4–Q6 prêtes à intégrer

**Q4 —** On restreint uniquement les témoins parce que l'ATT vise les bénéficiaires NSW : retirer des traités modifierait la population cible. Les SMD sont comparés sur une échelle fixe, avec le même écart-type groupé de référence avant restriction, après restriction et après pondération. La restriction seule réduit le SMD maximal à 2,1411 (logit) et 1,8902 (GBM). Après pondération ATT, les deux modèles passent le seuil de 0,1 : 0,0888 pour le logit et 0,0653 pour le GBM. Le GBM équilibre mieux les covariables mesurées, mais ne conserve que 2 730 témoins et son ESS est de 71,1, contre 106,2 pour le logit : ses poids sont plus concentrés. Ces diagnostics ne prouvent pas l'absence de confusion non observée.

**Q5 —** L'essai NSW estime un ATT de 1 794 $ (IC 95 % [474 ; 3 115]), alors que la comparaison naïve avec CPS donne −8 498 $. Après ajustement, les quatre estimateurs produisent des points entre 1 339 $ et 1 794 $ avec le logit et entre 1 509 $ et 1 794 $ avec le GBM ; les huit IC bootstrap contiennent la référence expérimentale. La g-computation est la plus précise selon le SE bootstrap, tandis que l'appariement GBM est le moins précis. L'AIPW est doublement robuste sous positivité et ignorabilité conditionnelle si au moins l'un des deux modèles de nuisance est correctement spécifié. Retrouver la référence ne prouve pas l'ignorabilité.

**Q6 —** Le placebo prend `re75` comme résultat et exclut `re75` et `u75` des covariables. Dans NSW traité vs CPS, les placebos IPW/AIPW sont négatifs (de −1 014 $ à −1 540 $) et leurs IC à 95 % excluent zéro : l'ajustement ne supprime donc pas toute la sélection. Dans l'essai randomisé, les IC IPW, AIPW et différence brute contiennent zéro, comme attendu sous randomisation. Pour le décideur public, les résultats corrigés sur `re78` sont compatibles avec un effet positif, mais le placebo observationnel interdit de présenter l'analyse CPS comme une identification causale définitivement établie. La référence expérimentale reste l'argument le plus solide.

## Figures et reproduction

Les figures générées sont : `support_logit.png`, `support_gbm.png`, `love_plot_logit.png`, `love_plot_gbm.png`, `forest_att_logit.png` et `forest_att_gbm.png`. Les tableaux et résumés correspondants sont dans `results/R2/` dans l'artefact CI.

Reproduction depuis la racine du dépôt :

```bash
python scripts/r2_estimators.py --bootstrap 200 --modele logit
python scripts/r2_estimators.py --bootstrap 200 --modele gbm
python -m pytest -q test_socle.py test_r2_estimators.py
python scripts/validate_r2_results.py
```

## Limites à conserver dans le rendu

- Le socle `projet_causal.py` est une reconstruction indépendante car le kit original du professeur et ses tests ne sont pas disponibles dans le dépôt ; la compatibilité avec ce kit n'est pas certifiée.
- La validité causale observationnelle dépend de l'ignorabilité conditionnelle et de la positivité ; la motivation et les capacités ne sont pas mesurées dans ces données.
- Le nombre de réplications bootstrap (200) permet la validation reproductible demandée, mais les quantiles restent soumis à une erreur Monte-Carlo ; ne pas surinterpréter de petites différences entre estimateurs. Pour le matching à nombre fixe de voisins, conserver la réserve d'Abadie & Imbens (2008) : le bootstrap ordinaire peut être inconsistant et l'IC n'a pas de garantie de couverture nominale.
- Les données brutes ne sont pas redistribuées dans le dépôt. L'artefact CI contient les résultats dérivés et l'audit, pas les CSV bruts.

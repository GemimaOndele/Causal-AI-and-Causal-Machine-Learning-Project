# R2 — Estimateurs causaux et diagnostics (Q4–Q6)

Cette contribution couvre exclusivement les questions Q4, Q5 et Q6 de l'énoncé. Les fonctions sont dans `projet_causal.py`, les analyses reproductibles dans `scripts/r2_estimators.py`, et les tests dédiés dans `test_r2_estimators.py`.

## Q4 — Score de propension, support commun et équilibre

- Le score de propension est estimé par régression logistique et gradient boosting à partir de la spécification de `cp.matrice_ps` (covariables pré-traitement, termes quadratiques et indicateurs de chômage).
- Les distributions des scores sont représentées sur l'échelle logit.
- Le support commun conserve tous les traités et les témoins dont le score est compris dans l'étendue observée chez les traités. Cette restriction conserve la population cible de l'ATT.
- Les poids ATT valent 1 pour les traités et `e(X)/(1-e(X))` pour les témoins, normalisés pour que leur somme soit égale au nombre de traités.
- L'équilibre est décomposé en trois étapes dans le love plot : avant restriction, après restriction du support sans pondération, puis après pondération ATT. Les trois SMD utilisent le même écart-type groupé non pondéré calculé sur l'échantillon initial comme dénominateur de référence. Cela permet de distinguer l'amélioration due au retrait des témoins hors support de celle due aux poids ATT. L'ESS des témoins pondérés est `(sum w)^2 / sum(w^2)`. Le résumé expose aussi l'ESS rapportée au nombre de témoins retenus, le poids maximal, son 95e percentile et la part du poids total portée par le témoin le plus pondéré ; ces indicateurs rendent visible la concentration des poids au-delà de l'ESS.

**Résultats réels.** Le logit conserve 5 796 témoins (36,2 %) et donne une ESS de 106,2 ; le SMD absolu maximal vaut 2,4277 avant restriction, 2,1411 après restriction sans poids, puis 0,0888 après pondération ATT. Le GBM conserve 2 730 témoins (17,1 %), ESS 71,1 ; les maxima correspondants sont 2,4277, 1,8902 et 0,0653. Les deux modèles passent donc le seuil diagnostique de 0,1 après pondération, avec un meilleur équilibre mesuré pour le GBM mais une ESS plus faible. Les trois étapes utilisent le même écart-type groupé de référence, calculé sur l'échantillon initial. Le seuil SMD ne démontre pas l'absence de confusion non observée.

## Q5 — ATT : g-computation, IPW, appariement et AIPW

Les quatre estimateurs sont calculés après restriction au support commun :
1. **G-computation** : modèle `m0(X)=E[Y|X,T=0]` appris chez les témoins, puis moyenne de `Y-m0(X)` chez les traités.
2. **IPW** : différence entre la moyenne traitée et la moyenne témoin pondérée par `e(X)/(1-e(X))`.
3. **Appariement** : plus proche voisin avec remise sur le logit du score de propension.
4. **AIPW** : combinaison du modèle d'issue et du score de propension. Sous positivité et ignorabilité conditionnelle, il est consistant si au moins l'un des deux modèles de nuisance est correctement spécifié.

Les intervalles sont des IC percentile bootstrap à 95 %, avec bootstrap stratifié par traitement. Le score de propension et le support sont réestimés à chaque réplication. Le forest plot inclut la comparaison naïve NSW/CPS, le MCO simple, les quatre ATT et la référence expérimentale NSW. **Réserve importante pour l'appariement :** le bootstrap ordinaire percentile du plus proche voisin à nombre fixe de voisins n'a pas, en général, de garantie de cohérence pour l'inférence (Abadie & Imbens, 2008). Son intervalle est donc rapporté pour satisfaire la comparaison demandée, mais doit être interprété comme descriptif/exploratoire et non comme une couverture garantie. Les sept autres IC ne sont pas concernés par cette réserve spécifique.

**Résultats réels.** La référence expérimentale est de 1 794 $ (IC Welch [474 ; 3 115]) ; la comparaison naïve NSW/CPS est de −8 498 $ (IC [−9 648 ; −7 347]). Les huit IC bootstrap des quatre estimateurs et des deux modèles de score contiennent la référence expérimentale. La g-computation a le plus petit SE bootstrap pour les deux scores ; l'appariement GBM a le plus grand. Cette proximité avec l'essai ne prouve pas l'ignorabilité.

## Q6 — Placebo sur le revenu de 1975

`re75` est antérieur au programme et sert de résultat placebo. L'ajustement exclut `re75` et `u75` et utilise uniquement les covariables pré-1975. IPW et AIPW sont calculés sur NSW traité + CPS, puis répétés dans l'essai randomisé avec la probabilité d'assignation connue (185/445). Les intervalles IPW et AIPW sont des IC percentile bootstrap stratifiés à 95 % (200 réplications). L'intervalle de la différence brute NSW randomisée est un IC de Welch à 95 %.

**Résultats réels.** Dans NSW traité + CPS, les quatre effets placebo (IPW/AIPW avec logit/GBM) sont négatifs, de −1 014 $ à −1 540 $, et leurs IC excluent zéro. Dans l'essai randomisé, les IC IPW, AIPW et différence brute contiennent zéro. Le contraste révèle une sélection résiduelle dans la comparaison CPS et fragilise l'identification observationnelle.

## Réponses rédigées prêtes à intégrer

**Q4.** On restreint uniquement les témoins parce que l'ATT vise les bénéficiaires NSW : retirer des traités modifierait la population cible. Avec un dénominateur SMD fixe, le déséquilibre maximal passe de 2,4277 avant restriction à 2,1411 (logit) et 1,8902 (GBM) après restriction sans poids, puis à 0,0888 et 0,0653 après pondération ATT. Les deux modèles passent donc le seuil usuel de 0,1. Le GBM équilibre mieux les covariables mesurées, mais ne conserve que 2 730 témoins et son ESS est de 71,1, contre 106,2 pour le logit : ses poids sont plus concentrés. Ces diagnostics ne prouvent pas l'absence de confusion non observée.

**Q5.** L'essai NSW estime un ATT de 1 794 $ (IC 95 % [474 ; 3 115]), alors que la comparaison naïve avec CPS donne −8 498 $. Après ajustement, les quatre estimateurs produisent des points entre 1 339 $ et 1 794 $ avec le logit et entre 1 509 $ et 1 794 $ avec le GBM ; les huit IC bootstrap contiennent la référence expérimentale. La g-computation est la plus précise selon le SE bootstrap, tandis que l'appariement GBM est le moins précis. L'AIPW est doublement robuste sous positivité et ignorabilité conditionnelle si au moins l'un des deux modèles de nuisance est correctement spécifié. Retrouver la référence ne prouve pas l'ignorabilité.

**Q6.** Le placebo prend `re75` comme résultat et exclut `re75` et `u75` des covariables. Dans NSW traité vs CPS, les placebos IPW/AIPW sont négatifs (de −1 014 $ à −1 540 $) et leurs IC à 95 % excluent zéro : l'ajustement ne supprime donc pas toute la sélection. Dans l'essai randomisé, les IC IPW, AIPW et différence brute contiennent zéro, comme attendu sous randomisation. Pour le décideur public, les résultats corrigés sur `re78` sont compatibles avec un effet positif, mais le placebo observationnel interdit de présenter l'analyse CPS comme une identification causale définitivement établie. La référence expérimentale reste l'argument le plus solide.

## Reproduction et validation

```bash
python scripts/r2_estimators.py --bootstrap 200 --modele logit
python scripts/r2_estimators.py --bootstrap 200 --modele gbm
python -m pytest -q test_socle.py test_r2_estimators.py
```

Validation GitHub Actions la plus récente : run [49843884461](https://github.com/GemimaOndele/Causal-AI-and-Causal-Machine-Learning-Project/actions/runs/49843884461), commit `c2cf4b85579fd5c3304b6565459fd34f58cbcc84`, deux jobs réussis (`tests` et `real-data-r2`). Les tests exécutent `test_socle.py` et `test_r2_estimators.py` ; le job réel audite les CSV publics, vérifie les effectifs, exécute Q4–Q6 avec Logit et GBM, contrôle les résultats et archive les artefacts. La dernière modification ajoute un test de l'IC de Welch de la différence brute NSW randomisée et renforce ses contrôles de validation. L'artefact `r2-real-data-results` contient les résultats CSV/JSON et les six figures. Cette validation porte sur la tête R2 `c2cf4b8` ; elle ne vaut pas validation après synchronisation avec R1.

## Limites

- `projet_causal.py` est une reconstruction indépendante : le kit et les tests originaux du professeur ne sont pas présents dans le dépôt. La compatibilité avec eux n'est pas certifiée.
- L'analyse observationnelle suppose positivité et ignorabilité conditionnelle ; la motivation et les capacités ne sont pas observées.
- 200 réplications bootstrap fournissent des IC reproductibles pour ce travail, mais les quantiles restent soumis à une erreur Monte-Carlo ; les petits écarts entre estimateurs ne doivent pas être surinterprétés.

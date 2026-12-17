# R1 — Identification causale et premières estimations NSW

Contribution originale à relire et intégrer au rapport partagé. Résultats issus du notebook `demarrage_projet.ipynb` (versions publiques auditées, non encore comparées au kit pédagogique original). Les estimations sont en dollars constants de 1982.

## Référence expérimentale et Q1

L'échantillon NSW comprend 445 candidats éligibles (185 affectés au programme et 260 témoins). La question causale porte sur cette population expérimentale, et non sur l'ensemble de la population active américaine. Sous randomisation effective, cohérence du traitement et absence d'interférence, la différence de moyennes identifie l'effet moyen de l'affectation au programme dans ces candidats (ATE de l'affectation ; si l'affectation correspond exactement au traitement reçu, ATE du traitement). Dans cette population randomisée, ATE et ATT coïncident en espérance. L'ajustement sur les covariables mesurées avant le traitement peut corriger de petits déséquilibres dus au hasard et améliorer la précision, mais il n'est pas nécessaire pour supprimer une confusion systématique créée par l'affectation aléatoire. Ici, l'ajustement déplace l'estimation de 123,63 $ et ne réduit pas l'erreur standard (670,997 contre 694,170 $) : il n'améliore donc pas la précision dans cette réalisation.

| Estimation | Effet | IC 95 % | Erreur standard |
|---|---:|---|---:|
| Différence de moyennes (Welch) | 1 794,34 | [474,01 ; 3 114,67] | 671,00 |
| Régression ajustée (HC3) | 1 670,71 | [310,16 ; 3 031,26] | 694,17 |
| Comparaison observationnelle brute | -8 497,52 | [-9 648,33 ; -7 346,70] | 583,43 |

## Comparaison observationnelle et Q2

La comparaison brute de 185 bénéficiaires NSW à 15 992 témoins CPS suggère une perte de 8 497,52 $. Elle oppose des bénéficiaires recrutés en raison de difficultés d'emploi et une population témoin différente. Le contraste brut vaut ATT + E[Y(0) | T=1] - E[Y(0) | T=0]. En utilisant la référence expérimentale comme approximation de l'ATT de ces bénéficiaires, on obtient un biais approximatif de -8 497,52 - 1 794,34 = -10 291,86 $. L'écart n'est pas une mesure exacte du biais : la référence est estimée et comporte sa propre incertitude.

| Variable | SMD NSW | SMD NSW traités / CPS |
|---|---:|---:|
| age | 0,107 | -0,796 |
| educ | 0,141 | -0,679 |
| black | 0,044 | 2,428 |
| hisp | -0,175 | -0,051 |
| marr | 0,094 | -1,233 |
| nodegree | -0,304 | 0,904 |
| re74 | -0,002 | -1,569 |
| re75 | 0,084 | -1,746 |
| u74 | -0,094 | 1,487 |
| u75 | -0,177 | 1,192 |

Les SMD montrent des déséquilibres majeurs entre NSW et CPS, notamment sur les revenus antérieurs. L'essai présente aussi quelques déséquilibres finis (par exemple nodegree), ce qui est compatible avec la randomisation sans la démontrer à lui seul. Le seuil |SMD| < 0,1 est une règle diagnostique usuelle, pas une preuve d'échangeabilité ni une condition suffisante de causalité. Pour comparer l'équilibre avant et après pondération dans R2, le dénominateur de standardisation doit rester commun (écart-type groupé non pondéré de référence) ; seule la différence de moyennes est alors recalculée avec les poids. Cette convention évite qu'un changement du dénominateur soit confondu avec une amélioration de l'équilibre.

## Q3 — Graphe et identification

Dans le DAG proposé, D représente les caractéristiques démographiques, R74/R75 les revenus antérieurs, M la motivation/capacités non observées, T le programme et Y le revenu postérieur. La lettre M désigne ici une cause commune potentielle, non un médiateur. Les chemins directs de confusion comprennent T ← D → Y, T ← R74 → Y, T ← R75 → Y et T ← M → Y. Les chemins indirects passant par les revenus ou la démographie sont recensés ci-dessous.

Le contrôle de D, R74 et R75 bloque les chemins ouverts passant par ces variables en tant que non-collisionneurs ; il ne bloque pas T ← M → Y. Dans le DAG proposé, aucun ensemble de variables observées ne suffit donc à garantir l'identification. L'estimation observationnelle de l'ATT suppose notamment l'ignorabilité conditionnelle de Y(0) sachant X chez les traités, ainsi que le recouvrement (positivité) et la cohérence. Cette hypothèse ne découle pas du DAG proposé : elle exige de supposer que, conditionnellement aux covariables observées, la motivation/capacité non observée ne crée plus de confusion résiduelle. Les revenus antérieurs peuvent jouer un rôle de proxy, sans garantir cette hypothèse.

Le revenu re78 est le résultat, non une covariable d'ajustement. Une variable telle que l'emploi trouvé pendant le programme est post-traitement et risque d'être un médiateur ou un collisionneur. En revanche re75 précède le programme et ouvre un chemin de confusion T ← R75 → Y si elle est omise ; elle doit être conservée avec les autres causes communes observées. Les indicateurs u74/u75 sont dérivés des revenus antérieurs, non de nouvelles causes indépendantes.

### Inventaire exhaustif des chemins backdoor du DAG proposé

26 chemins simples commençant par une flèche entrante vers T ; 16 ouverts sans conditionnement. Dans ce graphe particulier, seul le chemin direct passant par M reste ouvert après conditionnement sur D, R74 et R75. Certains chemins initialement fermés en R75 sont ouverts à ce niveau par conditionnement, mais restent bloqués par D ou R74.

| Chemin | Collisionneur interne | Sans contrôle | Avec D, R74, R75 |
|---|---|---|---|
| T ← D → R74 → R75 → Y | — | Ouvert | Fermé |
| T ← D → R74 → R75 ← M → Y | R75 | Fermé | Fermé |
| T ← D → R74 → Y | — | Ouvert | Fermé |
| T ← D → R75 ← R74 → Y | R75 | Fermé | Fermé |
| T ← D → R75 → Y | — | Ouvert | Fermé |
| T ← D → R75 ← M → Y | R75 | Fermé | Fermé |
| T ← D → Y | — | Ouvert | Fermé |
| T ← R74 ← D → R75 → Y | — | Ouvert | Fermé |
| T ← R74 ← D → R75 ← M → Y | R75 | Fermé | Fermé |
| T ← R74 ← D → Y | — | Ouvert | Fermé |
| T ← R74 → R75 ← D → Y | R75 | Fermé | Fermé |
| T ← R74 → R75 → Y | — | Ouvert | Fermé |
| T ← R74 → R75 ← M → Y | R75 | Fermé | Fermé |
| T ← R74 → Y | — | Ouvert | Fermé |
| T ← R75 ← D → R74 → Y | — | Ouvert | Fermé |
| T ← R75 ← D → Y | — | Ouvert | Fermé |
| T ← R75 ← R74 ← D → Y | — | Ouvert | Fermé |
| T ← R75 ← R74 → Y | — | Ouvert | Fermé |
| T ← R75 → Y | — | Ouvert | Fermé |
| T ← R75 ← M → Y | — | Ouvert | Fermé |
| T ← M → R75 ← D → R74 → Y | R75 | Fermé | Fermé |
| T ← M → R75 ← D → Y | R75 | Fermé | Fermé |
| T ← M → R75 ← R74 ← D → Y | R75 | Fermé | Fermé |
| T ← M → R75 ← R74 → Y | R75 | Fermé | Fermé |
| T ← M → R75 → Y | — | Ouvert | Fermé |
| T ← M → Y | — | Ouvert | Ouvert |

## Réponses synthétiques prêtes à intégrer

**Q1.** L'essai identifie l'effet moyen de l'affectation au programme parmi les 445 candidats éligibles NSW (185 traités, 260 témoins), sous randomisation, cohérence et absence d'interférence. Il ne représente pas automatiquement l'effet dans toute la population active. Dans la population randomisée, ATE et ATT coïncident en espérance. L'ajustement prétraitement sert surtout à corriger les déséquilibres aléatoires et éventuellement à gagner en précision ; ici, il déplace le point estimé de 123,63 $ et augmente légèrement l'erreur standard, donc il n'apporte pas de gain de précision observé.

**Q2.** Le contraste NSW traité–CPS témoin vaut −8 497,52 $, alors que la référence randomisée vaut +1 794,34 $. Avec la décomposition « naïf = ATT + biais de sélection », le biais approximatif est −8 497,52 − 1 794,34 = −10 291,86 $. Il est négatif parce que les bénéficiaires NSW ont été recrutés parmi des personnes en difficulté, tandis que CPS représente une population active beaucoup plus large et différente. Ce calcul est une approximation : l'ATE expérimental sert de proxy à l'ATT des bénéficiaires et les deux estimations comportent une incertitude.

**Q3.** Les chemins backdoor ouverts incluent notamment T ← D → Y, T ← R74 → Y, T ← R75 → Y et T ← M → Y, ainsi que les chemins indirects détaillés dans l'inventaire. Ajuster sur D, R74 et R75 bloque les chemins observés, mais laisse ouvert T ← M → Y. L'identification observationnelle exige donc une hypothèse d'ignorabilité conditionnelle qui neutralise la confusion résiduelle par M, ainsi que la positivité et la cohérence. Il ne faut pas ajuster sur re78, qui est le résultat, ni sur une variable post-traitement telle que l'emploi trouvé pendant le programme ; il faut conserver re75, qui est pré-traitement et peut confondre T et Y.

## Transmission à R2

Référence de comparaison : 1 794,34 $ (IC 95 % [474,01 ; 3 114,67]). Comparer les ATT observationnels à cette estimation en conservant les unités et en documentant le recouvrement, les SMD, la taille effective et les intervalles bootstrap. Les résultats d'Elias complètent ce diagnostic : le GBM améliore le SMD maximal pondéré (0,0960 contre 0,1024 pour le logit), mais conserve moins de témoins et présente une ESS plus faible (71,1 contre 106,2). Son placebo observationnel sur re75 détecte une sélection résiduelle. Ces résultats renforcent la prudence déjà imposée par le chemin non observé passant par M. La proximité des ATT corrigés avec la référence expérimentale ne démontre donc pas l'ignorabilité.

## Limites et statut

Cette rédaction complète les éléments théoriques de Q1–Q3 à partir des résultats du notebook déjà exécuté. Elle ne prétend pas valider le code avec les tests originaux absents. Les tableaux détaillés des moyennes, le DAG graphique final et l'intégration dans le notebook officiel sont à vérifier. Les supports de cours et les CSV ne sont pas redistribués ici.
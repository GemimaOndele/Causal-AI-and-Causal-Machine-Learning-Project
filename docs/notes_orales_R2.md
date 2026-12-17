# Notes orales R2 — Q4 à Q6

## Message central (environ 90 secondes)

« Pour évaluer l'effet du programme NSW hors de l'essai, nous comparons les 185 bénéficiaires aux 15 992 témoins CPS. Le défi est que les groupes sont très différents avant ajustement : le contraste brut sur le revenu de 1978 est d'environ −8 498 dollars, alors que l'essai randomisé donne un effet de +1 794 dollars.

En Q4, nous estimons le score de propension avec deux modèles, logit et gradient boosting. Nous gardons tous les bénéficiaires, car ils définissent la population de l'ATT, et nous retirons uniquement les témoins hors de l'étendue des scores des traités. Nous suivons séparément l'équilibre avant restriction, après restriction et après pondération. Le SMD mesure l'équilibre des variables observées ; l'ESS indique combien de témoins pondérés contribuent effectivement à l'estimation. Un bon SMD n'est pas une preuve d'absence de confusion cachée.

En Q5, nous comparons quatre estimateurs : g-computation, IPW, appariement et AIPW, avec bootstrap stratifié de 200 réplications qui réestime le score et le support à chaque tirage. Les huit intervalles calculés contiennent la référence expérimentale de 1 794 dollars. Pour l'appariement 1 plus proche voisin, le bootstrap ordinaire ne garantit toutefois pas une couverture correcte (Abadie–Imbens, 2008) : cet intervalle est à présenter comme exploratoire. Cette compatibilité ne valide pas à elle seule l'hypothèse d'identification.

Enfin, en Q6, nous utilisons le revenu de 1975 comme placebo, puisqu'il précède le programme, en l'excluant du score. Les intervalles IPW/AIPW sont obtenus par bootstrap stratifié (200 réplications) ; la différence brute randomisée utilise un IC de Welch. Les effets placebo sont négatifs et significatifs dans la comparaison CPS, alors que les intervalles placebo de l'essai randomisé contiennent zéro. Cela révèle une sélection résiduelle dans le groupe CPS. Notre conclusion est donc prudente : l'ajustement réduit fortement l'écart, mais l'essai randomisé demeure la référence causale la plus crédible. »

## Trois résultats à retenir

- **Q4 —** présenter le compromis équilibre / support / ESS : SMD maximal après pondération 0,0888 (logit) et 0,0653 (GBM), ESS 106,2 contre 71,1 ; préciser que le SMD est calculé avec un écart-type de référence fixe.
- **Q5 —** référence NSW : +1 794 $ (IC Welch [474 ; 3 115]) ; contraste naïf NSW/CPS : −8 498 $ ; huit IC calculés contenant la référence, avec réserve d'inférence pour le bootstrap du matching.
- **Q6 —** placebo `re75` négatif dans NSW traité/CPS, non significatif dans NSW randomisé : indice de sélection préexistante. Les IC IPW/AIPW sont bootstrap ; l'IC de la différence brute randomisée est de Welch.

## Questions probables et réponses

**Pourquoi ne pas retirer les traités hors support ?**  
Parce que l'estimand visé est l'ATT des bénéficiaires NSW. Les supprimer changerait la population cible ; on restreint donc les témoins au support des traités.

**Pourquoi regarder l'ESS si les SMD sont bons ?**  
Un équilibre moyen peut être obtenu avec des poids très concentrés. L'ESS quantifie cette concentration et alerte sur une variance élevée.

**Que signifie « doublement robuste » pour AIPW ?**  
Sous cohérence, positivité et ignorabilité conditionnelle, l'estimateur reste consistant si le modèle d'issue ou le score de propension est correctement spécifié. Cela ne corrige pas une confusion non observée.

**Le fait que les huit IC calculés contiennent l'essai prouve-t-il que CPS est valide ?**  
Non. C'est une compatibilité statistique, pas une preuve d'ignorabilité. Le bootstrap du matching à un voisin est en plus fragile pour l'inférence. Le placebo observationnel montre justement une différence préexistante.

**Pourquoi le placebo randomisé n'est-il pas exactement nul ?**  
L'échantillon randomisé est fini : l'équilibre est garanti en espérance par l'assignation, pas nécessairement dans chaque échantillon réalisé.

## Précautions de vocabulaire

- Dire « compatible avec la référence expérimentale », pas « valide l'identification ».
- Dire « déséquilibre observé réduit », pas « absence de biais ».
- Le placebo détecte une sélection résiduelle, mais n'identifie pas à lui seul sa cause.
- L'AIPW ne protège pas contre les facteurs non observés.

**Référence méthodologique sur le matching :** Abadie, A. & Imbens, G. W. (2008), *On the Failure of the Bootstrap for Matching Estimators*, NBER Technical Working Paper 0325, https://www.nber.org/papers/t0325.

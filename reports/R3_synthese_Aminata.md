# Synthèse R3 — Hillstrom

## Q7 — A/B test et CUPED
Les effectifs sont 21 307 (Mens), 21 387 (Womens) et 21 306 (No E-Mail). Le test SRM donne chi2 = 0,203 et p = 0,904 : aucun déséquilibre significatif n'est détecté. Par rapport au groupe sans e-mail, Mens augmente visit de 7,66 points, conversion de 0,68 point et spend de 0,77 $. Womens augmente ces indicateurs de 4,52 points, 0,31 point et 0,42 $. Les six IC à 95 % sont positifs.

Avec history comme covariable pré-période, CUPED ne réduit la variance que d'environ 0,04 à 0,44 %, car la relation prédictive de cette covariable avec les résultats est faible dans cet échantillon.

## Q8 — Méta-apprenants
Sur le split stratifié 70/30 (seed 42), les uplifts moyens prédits sont S = 0,0376, T = 0,0501, X = 0,0503 et DR = 0,0491. Les quatre modèles prédisent un uplift supérieur pour les clients ayant déjà acheté des articles femmes. Ces valeurs sont des effets conditionnels estimés, pas des effets individuels observés.

## Q9 — Classement et décision
Le score métier est continu : womens + history / 1e5. Il doit servir à classer les clients par ordre décroissant, et non à appliquer score > 0. Les coefficients Qini sont S = 0,007805 ; X = 0,007778 ; T = 0,007708 ; DR = 0,007200 ; règle métier = 0,005812.

À taux de ciblage égal (54,4 %), S-Learner estime 973 $ de gain pour 100 000 clients contre 926 $ pour la règle métier. L'écart estimé de 47 $ a un IC bootstrap à 95 % [-28.4 $ ; 120.2 $] (réexécution, 2 000 réplications, seed 42), qui contient zéro : la supériorité économique n'est pas démontrée.

Recommandation : retenir S-Learner comme candidat de classement, puis le comparer à la règle métier et à un groupe témoin dans un nouvel A/B test randomisé. Suivre visite, conversion, marge nette et désabonnements. Les résultats reposent sur un seul split et doivent être confirmés avant généralisation.


## Note d’intégration — Gémima, 16 décembre 2026

Les corrections techniques, les sorties et les CSV sont régénérés depuis la branche collective. Les chiffres CUPED sont conservés à pleine précision ; le Qini S est 0,00780549277. Les uplifts S/T/X/DR correspondent exactement à R4 : 0,0375627131 / 0,0501291930 / 0,0502689985 / 0,0491414936. Même préparation indicatrice, split stratifié seed 42, paramètres du module commun et arrêt précoce inchangés. Les corrélations R3 sont de Pearson, celles de R4 de Spearman : leurs valeurs ne doivent pas être confondues.

Le classement des modèles et la comparaison métier à taux de ciblage égal sont **exploratoires** : le taux est dérivé du test et ne définit pas une politique confirmatoire. Ils ne servent pas à choisir un gagnant. Le point estimé de 47 $ est reproduit ; son IC est recalculé par un bootstrap apparié stratifié de 2 000 réplications, seed 42, dans le notebook et `docs/reproduction_R3.json`. L’IC de la rédaction initiale n’est pas assimilé à une nouvelle exécution. La décision collective reste la règle fixe `womens=1`, conformément à R4, sans supériorité du ML démontrée.

Ces modifications d’intégration sont à relire par Aminata ; elles ne constituent pas une approbation en son nom.

# Notes orales de Gémima — introduction et identification causale

Durée indicative : environ 1 minute 45 à 2 minutes, à ajuster avec le binôme dans la restitution de cinq minutes. Le support final reste limité à trois diapositives par binôme. Ce texte couvre R1 ; il ne remplace pas les validations et prises de parole de R2, R3 et R4.

## Texte à répéter

Notre projet part de deux décisions : évaluer un programme de formation et choisir à qui envoyer un e-mail. Dans les deux cas, prédire un résultat ne suffit pas : nous cherchons l'effet supplémentaire de l'action.

Pour la formation NSW, nous disposons d'un essai randomisé de 445 personnes, dont 185 bénéficiaires. La différence de revenu en 1978 est d'environ 1 794 dollars en faveur du programme. Son intervalle de confiance à 95 % va de 474 à 3 115 dollars. Cette référence concerne la population expérimentale éligible ; elle ne se généralise pas automatiquement à toute la population.

Le contraste devient très différent si nous comparons les bénéficiaires à 15 992 témoins CPS : nous obtenons environ moins 8 498 dollars. Les bénéficiaires et ces témoins n'avaient pas la même situation avant le programme. L'écart avec la référence expérimentale, environ moins 10 292 dollars, illustre donc le biais de sélection ; ce n'est pas une perte causée par la formation.

Notre graphe causal montre pourquoi l'ajustement doit porter sur des caractéristiques antérieures au traitement. Il faut conserver les revenus de 1974 et 1975, mais ne pas contrôler le revenu de 1978 ni un emploi trouvé pendant la formation. Une limite demeure : la motivation non observée peut influencer à la fois la participation et le revenu. Les covariables disponibles ne garantissent donc pas l'identification causale dans la comparaison CPS.

C'est le point de départ de la contribution d'Elias : examiner le recouvrement, comparer les estimateurs et utiliser un placebo pour éprouver la stratégie. Pour le marketing, les contributions d'Aminata et d'Omar doivent être harmonisées et validées avant de présenter une recommandation collective définitive.

## Repères visuels possibles

- Pour le contraste NSW/CPS : `results/R1/comparaison_estimations.png`.
- Pour le choix d'ajustement : `results/R1/dag_nsw.png`.
- Les figures sont à intégrer dans le support collectif sans dépasser les trois diapositives autorisées.

## Questions probables

**Pourquoi l'ajustement n'améliore-t-il pas ici la précision ?** La randomisation garantit l'absence de confusion systématique, pas une amélioration par tout modèle d'ajustement. Dans cet échantillon, l'erreur standard ajustée est légèrement plus grande ; il faut rapporter ce résultat plutôt que promettre un gain.

**Le DAG prouve-t-il l'effet ?** Non. Il rend les hypothèses visibles et permet de voir les chemins de confusion. Le chemin passant par la motivation non observée reste ouvert dans le DAG proposé.

**Les estimateurs observationnels proches de l'essai sont-ils forcément justes ?** Non. Une proximité ponctuelle ne démontre ni l'ignorabilité ni la validité de l'extrapolation. Elias conserve la validation de ses diagnostics et de ses intervalles.

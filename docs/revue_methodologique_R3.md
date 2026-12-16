# Revue méthodologique R3 — protocole de validation

Date de revue : 2026-12-16

## État de la contribution

La branche `R3-ab-testing-uplift` contient un notebook Q7–Q9 (Hillstrom) couvrant :
- SRM et différences de moyennes pour Mens/Womens vs No E-Mail ;
- CUPED avec la variable pré-période `history` ;
- S-, T-, X- et DR-Learners sur un split 70/30 seed 42 ;
- courbes Qini, calibration par décile et valeur de politiques.

Les chiffres du notebook sont descriptifs et reposent sur un split unique. Ils ne constituent pas une validation confirmatoire de la supériorité d'un modèle.

## Risque de sélection sur le test à corriger

Dans le notebook actuel, les coefficients Qini des quatre méta-apprenants et de la règle métier sont calculés sur `yt, tt`, puis triés pour désigner le meilleur. Le choix du meilleur modèle sur les mêmes observations qui servent à rapporter sa performance crée un biais de sélection (winner's curse).

De même, le taux de ciblage de la règle métier est dérivé du taux de ciblage du S-Learner sur le jeu test. Cette comparaison à taux égal reste descriptive, mais ne doit pas être présentée comme une comparaison confirmatoire indépendante.

## Protocole recommandé

1. Conserver le split commun seed 42 comme base de reproductibilité, mais partitionner les données d'entraînement en apprentissage et validation (stratification sur le traitement si faisable).
2. Ajuster les quatre méta-apprenants uniquement sur la partition d'apprentissage.
3. Choisir le modèle et les hyperparamètres sur validation, avec une métrique Qini définie à l'avance.
4. Figer le modèle, le seuil de décision et le taux de ciblage avant d'ouvrir le test.
5. Évaluer une seule fois sur le test le modèle retenu, la règle métier figée et les politiques témoins (personne/tout le monde).
6. Rapporter les incertitudes des différences de valeur de politique, et ne pas conclure à une supériorité si l'intervalle de confiance de la différence contient zéro.
7. Si la taille d'échantillon le permet, compléter par une validation croisée répétée ou une analyse de sensibilité aux seeds, sans réutiliser le test pour sélectionner.

## Vérifications d'intégration

- Réexécuter le notebook depuis la branche d'intégration courante et régénérer les CSV et figures.
- Vérifier que les fichiers générés correspondent aux paramètres et au commit de code.
- Vérifier que `history` est bien pré-traitement et qu'aucune variable post-traitement n'entre dans les modèles.
- Garder explicite la distinction entre uplift conditionnel prédit et effet individuel observé.
- Présenter les résultats Qini et de politique du split actuel comme exploratoires jusqu'à exécution du protocole train/validation/test.

## Décision de revue

**R3 : contribution prometteuse, intégration conditionnelle.** Les calculs A/B et CUPED sont cohérents avec la structure annoncée, mais le choix du meilleur modèle et la politique à taux égal doivent être séparés de l'évaluation finale sur test avant toute affirmation comparative forte.

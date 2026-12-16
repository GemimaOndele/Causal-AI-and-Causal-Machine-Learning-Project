# Résultats R3 — Hillstrom

Les résultats sont séparés selon le protocole de chaque question :

- **Q7** : test SRM, effets A/B et CUPED calculés sur l'ensemble de l'expérience Hillstrom (64 000 clients). Il ne s'agit pas du split d'apprentissage/test de Q8–Q9.
- **Q8–Q9** : split stratifié commun 70/30 (seed 42) pour comparer les méta-apprenants et évaluer les classements/politiques sur le jeu de test.

Les CSV ci-dessous sont les sorties tabulaires déposées pour la contribution R3.

- `effets_AB_R3.csv` : différences de moyennes et IC à 95 % pour Mens/Womens comparés à No E-Mail, sur visit, conversion et spend.
- `cuped_R3.csv` : ajustement CUPED avec `history` comme covariable pré-expérience, pour visit et spend.
- `qini_R3.csv` : coefficients Qini des quatre méta-apprenants et de la règle métier.
- `calibration_R3.csv` : uplift prédit et effet observé par groupe de score pour S/T/X/DR. Les groupes du DR-Learner sont moins nombreux que dix à cause des prédictions ex aequo ; ils ne sont pas artificiellement découpés.
- `politique_R3.csv` : comparaison économique des politiques, y compris « personne » et « tout le monde ».
- `uplift_par_profil_R3.csv` : uplift moyen prédit selon l'indicateur `womens`.
- `correlations_learners_R3.csv` : corrélations entre les prédictions des quatre learners.

## Reproduction

Depuis la racine du dépôt, installer les dépendances, récupérer les données puis ouvrir le notebook :

```bash
python -m pip install -r requirements.txt
python scripts/recuperer_donnees.py
jupyter notebook notebooks/causal_ai_R3_aminata_Q7_Q9.ipynb
```

Le notebook utilise le module commun `projet_causal.py` de la branche d'intégration et écrit les sorties dans `results/R3/`. Il doit être exécuté depuis la racine du dépôt. Le CSV Hillstrom n'est pas versionné dans ce dossier : il est récupéré par le script prévu à cet effet.

## Limites de validation

Le notebook actuellement déposé sur GitHub est une version source non exécutée (cellules sans sorties enregistrées). Les CSV présents sont les résultats calculés localement ; une réexécution depuis la branche d'intégration reste nécessaire pour confirmer qu'ils sont reproduits à l'identique avec le module commun et les données récupérées par le script. Les tests officiels du professeur ne figuraient pas dans les fichiers fournis ; le contrôle GitHub Actions réussi ne remplace donc pas ces tests pédagogiques.

La comparaison économique S-Learner / règle métier doit rester prudente : l'intervalle de confiance de la différence contient zéro. Le meilleur coefficient Qini sur ce split ne démontre pas à lui seul une supériorité économique ni une généralisation hors échantillon.

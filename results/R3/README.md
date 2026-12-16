# Résultats R3 — Hillstrom

Résultats calculés sur l'échantillon de test du split stratifié 70/30 (seed 42). Les CSV ci-dessous sont des sorties tabulaires de l'analyse R3.

- `effets_AB_R3.csv` : différences de moyennes et IC à 95 % pour les campagnes Mens/Womens comparées à No E-Mail.
- `cuped_R3.csv` : ajustement CUPED avec `history` comme covariable pré-expérience.
- `qini_R3.csv` : coefficients Qini des quatre méta-apprenants et de la règle métier.
- `calibration_R3.csv` : uplift prédit et effet observé par décile, pour S/T/X/DR.
- `politique_R3.csv` : comparaison économique des politiques, y compris « personne » et « tout le monde ».
- `uplift_par_profil_R3.csv` : uplift moyen prédit selon l'indicateur `womens`.
- `correlations_learners_R3.csv` : corrélations entre les prédictions des quatre learners.

## Limites de reproductibilité

Le notebook R3 attend `donnees/hillstrom.csv` et le module commun `projet_causal.py` à la racine. Le notebook doit être réexécuté depuis la branche d'intégration pour confirmer la compatibilité avec l'environnement collectif. Les tests officiels du professeur ne sont pas inclus dans les fichiers fournis. Le fichier de données Hillstrom et les artefacts intermédiaires binaires ne sont pas copiés dans ce dossier de résultats.

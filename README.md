# Former, puis cibler — Causal AI and Causal Machine Learning

ECE Paris — MSc 2 Intelligence Artificielle · 2026–2027

**Équipe :** Gémima ONDELE POUROU (Q1–Q3), Elias CREMINTER (Q4–Q6), Yaye Aminata DIAGNE (Q7–Q8), Omar KRARTI (Q8–Q9).

## Contenu

- `integration_collective.ipynb` : notebook collectif exécuté, analyses NSW/CPS et Hillstrom.
- `projet_causal.py` : fonctions causales et méta-apprenants.
- `notebooks/`, `r4_uplift_evaluation.ipynb`, `results/R1/` : notebooks et analyses par partie.
- `scripts/` : récupération, analyses, validation, reconstruction des notebooks et génération du rapport.
- `results/` : tableaux agrégés et figures ; `docs/` : réponses Q1–Q9, provenance, contrôles et hypothèses.
- `test_socle.py`, `test_r2_estimators.py` : tests indépendants.

## Reproduction (Python 3.12)

Depuis le répertoire du code :

```bash
python -m venv .venv
# Windows : .venv\Scripts\activate
# Linux/macOS : source .venv/bin/activate
python -m pip install -r requirements.txt
python scripts/recuperer_donnees.py
python -m pytest -q test_socle.py test_r2_estimators.py
python scripts/validate_r2_results.py
```

Le notebook collectif utilise des résultats R2 calculés à 200 réplications. Le script R2 permet de les recalculer ; voir `docs/r2_estimators.md` pour les commandes. Les données brutes sont téléchargées localement, pas redistribuées. Les résultats du notebook collectif sont conservés dans la branche d'intégration ; les derniers diagnostics R2 (run 49849540149, commit 704ade2) enrichissent les résumés sans modifier les tableaux et figures.

Pour générer les livrables de revue : `python -m pip install -r requirements-livrables.txt`, puis `python scripts/preparer_livrables_revue.py --police-portable --date-version JJ/MM/AAAA` et `python scripts/generer_rapport.py --police-portable --date-version JJ/MM/AAAA`. La date de version est explicite et doit correspondre à la date réelle de génération.

## Limites scientifiques

Le squelette Python, le notebook et les tests originaux du professeur ne sont pas présents dans les archives disponibles. Notre implémentation est reconstruite à partir de l'énoncé et vérifiée avec des tests indépendants. Les preuves automatisées ne valent pas approbation scientifique collective. Les résultats de matching bootstrap restent descriptifs, et la confusion non observée ne peut être exclue. Les performances ML ne démontrent pas de supériorité face à la règle métier.

Dépôt : https://github.com/GemimaOndele/Causal-AI-and-Causal-Machine-Learning-Project

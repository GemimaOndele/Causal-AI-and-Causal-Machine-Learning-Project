# Causal AI and Causal Machine Learning Project

## Reprise collective du 16 décembre 2026

Cette branche préassemble les contributions R1/R2/R4 pour revue, sans fusion dans `dev` ou `main`. Voir [le point de coordination](docs/reprise_2026-12-16.md), [le notebook collectif exécuté](integration_collective.ipynb) et [la provenance des calculs](docs/provenance_integration.json). **R3 reste à déposer et valider par Aminata ; l'oral, les approbations et la remise finale restent attendus.**

Les deux réglages visuels du tableau sont enregistrés et les dates synchronisées avec `docs/planning.md` jusqu'au 16 décembre. Elias et Omar ont accepté leur accès ; Aminata a également accepté son accès et ses tickets CML-12 à CML-14 lui sont attribués. Les PDF pour revue sont générés localement dans `output/pdf/` avec `scripts/preparer_livrables_revue.py` et `requirements-livrables.txt`.

Les 21 tests du socle et de R2 passent. Le notebook exécute R1/R4 et utilise l'artefact R2 à 200 réplications (mode de recalcul disponible). Les six fichiers R2 discordants ont été restaurés depuis l'artefact validé 49777549838 ; les 14 empreintes sont vérifiées sans modification du manifeste, ainsi que les six figures R2 intégrées au notebook réexécuté. Les sorties R4 réexécutées sont isolées ; les variations de certaines politiques ML doivent être examinées par Omar. Les sections historiques ci-dessous décrivent le lancement du 4 décembre et ne remplacent pas ce point actualisé.

Pour la préparation de Gémima : [notes orales R1](docs/notes_orales_R1.md), [procédure de préparation du rendu](docs/preparation_remise_R1.md) et contrôles du workflow « Livrables de revue ». Générer les PDF puis lancer `python scripts/controler_dossier_revue.py --emballer` pour obtenir un ZIP pour revue avec manifeste, sans données brutes ni supports pédagogiques. Les validations des trois autres membres restent attendues.

Projet ECE Paris — MSc2 Intelligence Artificielle, 2026–2027.

## Équipe et branches

| Rôle | Responsable | Branche |
|---|---|---|
| Identification causale, coordination, Q1–Q3 | Gémima ONDELE POUROU | `R1-causal-identification` |
| Estimateurs causaux, diagnostics, Q4–Q6 | Elias CREMINTER (`eliascre`) | `R2-causal-estimators` |
| A/B testing, CUPED, S/T-Learner, Q7–Q8 | Yaye Aminata DIAGNE (`yayeaminata12`) | `R3-ab-testing-uplift` |
| X/DR-Learner, évaluation, décision, Q8–Q9 | Omar KRARTI (`omk181920`) | `R4-uplift-evaluation` |

Dernière séance : **mercredi 16 décembre 2026** (heure et modalités de remise à confirmer). Cibles internes : développement avant le 13 décembre, intégration le 13, rapport le 14, relecture le 15. Les descriptions des 22 tickets ont été replanifiées. Voir `docs/planning.md` pour les dates et la synchronisation du tableau Projects.

Les contributions passent par une pull request vers `dev`, puis par une validation collective vers `main`. Les deux branches nécessitent une revue, la résolution des conversations et le contrôle `tests` réussi sur une branche à jour. Les invitations doivent être acceptées avant affectation aux comptes des collaborateurs.

[Tableau de suivi public](https://github.com/users/GemimaOndele/projects/8) · [22 tickets CML](https://github.com/GemimaOndele/Causal-AI-and-Causal-Machine-Learning-Project/issues)

Les six vues du tableau sont créées. La vue Par responsable expose les responsables sous forme de table ; son regroupement visuel et les champs de date de la roadmap restent à régler dans l’interface.

## État du socle

Le kit ZIP disponible localement contient seulement `enonce_projet.pdf` et `projet_ml_causal.pdf`. Le squelette `projet_causal.py`, `enonce_projet.ipynb`, `test_projet.py` et les CSV originaux n'y figurent pas. Le code de ce dépôt et son notebook de démarrage ont été écrits indépendamment à partir des exigences des cinq PDF. **Leur compatibilité avec les interfaces et tests originaux reste à confirmer.**

`projet_causal.py` contient les chargeurs, Welch, SMD, diagnostics, propensions, quatre estimateurs ATT, bootstrap, CUPED, S/T/X/DR learners, Qini et évaluation des politiques. `test_socle.py` comporte sept tests indépendants sur données simulées ; ils ne remplacent pas les tests du professeur.

`demarrage_projet.ipynb` est exécuté pour le chargement, la référence NSW, le contraste naïf et l'A/B test Hillstrom. Q1–Q3 sont documentées dans `docs/r1_identification.md`. Les expériences R2 et R3/R4 restantes et leurs réponses doivent être validées collectivement. Les premières sorties sont enregistrées dans `docs/premiers_resultats.json`.

## Installation et reproduction

Python 3.12 recommandé. Depuis la racine du dépôt :

```console
python -m venv .venv
# Windows : .venv\Scripts\activate
# macOS/Linux : source .venv/bin/activate
python -m pip install -r requirements.txt
python scripts/recuperer_donnees.py
python -m pytest -q test_socle.py
python scripts/preparer_notebook.py
python scripts/r1_diagnostics.py
```

Le script de récupération vérifie les effectifs attendus et enregistre les URL, colonnes et SHA-256 dans `docs/audit_donnees.json`. Les fichiers bruts restent dans `donnees/`, exclus de Git. Les bibliothèques causales toutes faites ne sont pas utilisées.

## Sources et décisions scientifiques

- NSW et CPS : versions `causaldata` diffusées par [Rdatasets](https://vincentarelbundock.github.io/Rdatasets/), documentées et reliées aux échantillons de [Dehejia et Wahba / NBER](https://users.nber.org/~rdehejia/nswdata.html). NSW : 445 personnes (185 traitées), CPS : 15 992 témoins.
- Hillstrom : 64 000 clients, trois bras. [Publication de Kevin Hillstrom, mars 2008](https://blog.minethatdata.com/2008/03/?m=1). Le CSV original a été récupéré par HTTP après échec HTTPS ; son contenu tabulaire est strictement identique au miroir W-Tran (les octets diffèrent). Voir les audits.
- La spécification `matrice_ps`, le régresseur de base et les signatures sont reconstruits : à comparer au kit original dès sa récupération.
- Le bootstrap réestime propension et support à chaque réplication ; les témoins seulement sont restreints au support des traités.
- La SMD utilise un dénominateur non pondéré fixe. Qini utilise le gain Horvitz–Thompson divisé par N, avec ex aequo regroupés. Ces conventions sont explicites pour faciliter la comparaison aux tests originaux.
- Un score de propension se juge aussi au recouvrement, à l'équilibre et à la taille effective. Le DAG avec motivation non observée ne permet pas de déclarer l'ignorabilité acquise.
- Choisir le meilleur modèle sur le test puis annoncer sa performance comme indépendante produit un biais de sélection ; prévoir une validation distincte ou déclarer cette limite.

## Livrables à finaliser

1. Notebook complet exécuté, réponses Q1–Q9, code complété et tests vérifiés.
2. Synthèse PDF **d'une page** : deux questions, méthodes, chiffres avec IC, limites et deux recommandations.
3. Oral de cinq minutes par binôme, trois diapositives maximum.
4. Rapport détaillé complémentaire souhaité par l'équipe.

## Droits et publication

Les cinq PDF, leurs extractions, le kit original, les tests pédagogiques et les CSV sont conservés localement. Leur accès public ne constitue pas une autorisation générale de redistribution. Ils ne sont pas publiés dans ce dépôt. Aucune licence globale n'est attribuée avant clarification des droits. Les fichiers de code présents ici sont des créations indépendantes de l'équipe assistée ; aucun corrigé ou test original n'est repris.

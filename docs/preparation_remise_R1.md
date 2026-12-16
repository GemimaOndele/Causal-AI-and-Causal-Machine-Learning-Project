# Préparation du rendu — périmètre de Gémima

## Éléments préparés

- R1 : Q1–Q3, tableaux, DAG, références numériques et notebook exécuté.
- Intégration : notebook collectif avec cellules exécutées sans erreur, résultats R2 tracés jusqu'à l'artefact à 200 réplications, résultats R4 actualisés et validés par Omar dans la PR #27, comparés à la nouvelle réexécution.
- Documents : synthèse d'une page et rapport pour revue ; génération portable Windows/Linux.
- Oral R1 : texte de répétition et repères visuels dans `docs/notes_orales_R1.md`.
- Qualité : script `scripts/controler_dossier_revue.py` vérifiant la cohérence R1/R2, les empreintes des résultats R2, les cellules exécutées et les PDF. Le workflow « Livrables de revue » contrôle aussi leur génération sur Linux.
- Dossier partageable : ZIP de revue avec manifeste SHA-256, résultats agrégés, code et documents ; les CSV bruts et supports pédagogiques sont exclus.

## Reproduire les documents et préparer le ZIP

Depuis la racine du dépôt, après installation des dépendances :

```console
python -m pip install -r requirements-livrables.txt
python scripts/preparer_livrables_revue.py --police-portable
python scripts/controler_dossier_revue.py --emballer
```

Les résultats sont dans `output/pdf/`, le rapport de contrôle dans `output/controle_dossier_revue.json` et l'archive dans `output/dossier_revue_Gemima.zip`. L'archive est explicitement une version **pour revue**, pas un dépôt final. Son manifeste indique le commit source et l'empreinte de chaque fichier. `requirements-integration-pinned.txt` conserve les versions directes de l'environnement local ; il ne certifie pas celui des contributions originales.

## Verrous avant remise

| Validation | Responsable | État |
|---|---|---|
| R2, SMD et incertitude de l'appariement | Elias | Attendue |
| Contribution R3, Q7, S/T et split commun | Aminata | PR #28 corrigée, reproduite et intégrée ; corrections et validation finale attendues |
| Stabilité numérique R4 et conclusions Q8–Q9 | Omar | Validation auteur reçue, PR #27 ; harmonisation R3 attendue |
| Relecture croisée R1 | Autre membre de l'équipe | Attendue |
| Accord sur notebook, synthèse et rapport | Équipe | Attendu |
| Oral de cinq minutes, trois diapositives maximum par binôme | Binôme concerné | Répartition et répétition à confirmer |
| Fusion dans dev puis main, après les revues requises | Gémima / équipe | Non effectuée |
| Remise sur le canal demandé et conservation de sa preuve | Équipe | Non attestée |

Le kit et les tests originaux restent absents : cette limite demeure dans les livrables. Un contrôle automatique réussi ne remplace aucune validation d'auteur. Aucune approbation n'est accordée au nom d'Aminata, d'Elias ou d'Omar.

"""Créer l'archive collective à relire avant remise, sans données brutes ni cours."""
from pathlib import Path
import zipfile
import fitz

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "output"
PDFS = ["Rapport_Causal_AI.pdf", "Synthese_Causal_AI.pdf"]
for name in PDFS:
    with fitz.open(OUT / "pdf" / name) as doc:
        assert len(doc) == 1 if name.startswith("Synthese") else 8 <= len(doc) <= 15
        for page in doc:
            for b in page.get_text("blocks"):
                assert b[0] >= 0 and b[1] >= 0 and b[2] <= page.rect.width + .1 and b[3] <= page.rect.height + .1

exclude = {"notes_orales_R1.md","notes_orales_R2.md","preparation_remise_R1.md",
           "planning.md","point_coordination_2026-12-16.json","reprise_2026-12-16.md",
           "tickets.json","correction_artefact_r2.json","synchroniser_planning_project.ps1",
           "preparer_livrables_revue.py","controler_dossier_revue.py"}
root_files = {"README.md","demarrage_projet.ipynb","integration_collective.ipynb",
              "r4_uplift_evaluation.ipynb","projet_causal.py","requirements.txt",
              "requirements-livrables.txt","requirements-integration-pinned.txt",
              "test_socle.py","test_r2_estimators.py"}
folders = ["notebooks","results","docs","scripts","reports"]
target = OUT / "Causal_AI_Rendu_Collectif_Pour_Validation.zip"
with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as z:
    for name in PDFS:
        z.write(OUT / "pdf" / name, name)
    for name in sorted(root_files):
        z.write(ROOT / name, "Code/" + name)
    for folder in folders:
        for p in sorted((ROOT / folder).rglob("*")):
            if p.is_file() and p.name not in exclude and "__pycache__" not in p.parts:
                z.write(p, "Code/" + p.relative_to(ROOT).as_posix())
with zipfile.ZipFile(target) as z:
    assert z.testzip() is None
    assert "Code/projet_causal.py" in z.namelist()
print("Archive vérifiée :", target)

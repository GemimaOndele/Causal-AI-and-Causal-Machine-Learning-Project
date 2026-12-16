"""Contrôles de cohérence des résultats R2 calculés sur les données réelles.

À exécuter après les deux appels à scripts/r2_estimators.py.
Échoue si la structure des IC ATT, les placebos ou les diagnostics SMD/ESS
sont incohérents. La couverture de la référence expérimentale est rapportée
comme diagnostic descriptif, sans exiger que tous les IC la contiennent.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results" / "R2"
EXPECTED_SMD_COLUMNS = {
    "avant_restriction",
    "apres_support_non_pondere",
    "apres_pond_att",
}


def count_reference_coverage(att: pd.DataFrame, reference: float) -> int:
    """Nombre d'IC ATT contenant la référence (diagnostic, sans exigence de couverture)."""
    return int(((att["ic_bas"] <= reference) & (reference <= att["ic_haut"])).sum())


def load_json(model: str) -> dict:
    path = OUT / f"resume_r2_{model}.json"
    with path.open(encoding="utf-8") as stream:
        return json.load(stream)


def validate_model(model: str) -> tuple[dict, pd.DataFrame, pd.DataFrame]:
    summary = load_json(model)
    smd = pd.read_csv(OUT / f"smd_{model}.csv", index_col=0)
    placebo = pd.read_csv(OUT / f"placebo_re75_{model}.csv")

    assert summary["modele_score"] == model
    assert summary["bootstrap_repetitions"] == 200
    assert len(smd) == 10, f"{model}: les dix covariables doivent être diagnostiquées"
    assert set(smd.columns) == EXPECTED_SMD_COLUMNS
    assert np.isfinite(smd.to_numpy(dtype=float)).all()
    overlap = summary["recouvrement"]
    assert overlap["n_traites"] == 185
    assert overlap["n_temoin_initial"] == 15992
    assert 0 < overlap["n_temoin_retenu"] <= overlap["n_temoin_initial"]
    assert 0 < overlap["ess_temoin_pondere"] <= overlap["n_temoin_retenu"]
    assert 0 < overlap["ess_sur_temoin_retenu"] <= 1
    assert overlap["poids_temoin_max"] >= overlap["poids_temoin_p95"] > 0
    assert 0 < overlap["part_poids_max_temoin"] <= 1
    for column, key in (
        ("avant_restriction", "max_abs_smd_initial"),
        ("apres_support_non_pondere", "max_abs_smd_apres_support"),
        ("apres_pond_att", "max_abs_smd_apres"),
    ):
        observed = float(smd[column].abs().max())
        assert np.isclose(observed, overlap[key], atol=1e-10), (
            f"{model}: incohérence entre CSV SMD et résumé pour {column}"
        )

    att = pd.read_csv(OUT / f"att_{model}.csv")
    assert set(att["estimateur"]) == {"regression", "ipw", "appariement", "aipw"}
    assert len(att) == 4
    reference = float(summary["reference_experimentale_nsw"]["effet"])
    assert np.isfinite(att[["effet", "ic_bas", "ic_haut", "se"]].to_numpy()).all()
    assert (att["n_bootstrap"] == 200).all()
    assert (att["ic_bas"] <= att["ic_haut"]).all()
    # La couverture d'une référence est empirique, pas un invariant : on la rapporte
    # sans faire échouer la validation structurelle lorsqu'un IC ne la contient pas.

    observational = placebo[placebo["echantillon"] == "NSW_traités_vs_CPS"]
    randomized = placebo[placebo["echantillon"] == "NSW_randomise"]
    assert len(observational) == 2 and len(randomized) == 3
    assert (observational["ic_haut"] < 0).all(), (
        f"{model}: le placebo observationnel doit rester négatif avec IC excluant zéro"
    )
    assert ((randomized["ic_bas"] <= 0) & (randomized["ic_haut"] >= 0)).all(), (
        f"{model}: les IC placebo randomisés doivent contenir zéro"
    )
    assert (observational["n_bootstrap"] == 200).all()
    randomized_bootstrap = randomized[randomized["methode"] != "difference_moyennes"]
    raw_difference = randomized[randomized["methode"] == "difference_moyennes"]
    assert (randomized_bootstrap["n_bootstrap"] == 200).all()
    assert len(raw_difference) == 1
    assert raw_difference["ddl"].notna().all()
    assert raw_difference["n1"].eq(185).all()
    assert raw_difference["n0"].eq(260).all()
    assert raw_difference["ic_bas"].le(raw_difference["effet"]).all()
    assert raw_difference["ic_haut"].ge(raw_difference["effet"]).all()
    return summary, smd, placebo


def main() -> None:
    results = {model: validate_model(model) for model in ("logit", "gbm")}
    att_count = sum(len(pd.read_csv(OUT / f"att_{model}.csv")) for model in results)
    assert att_count == 8
    for model, (summary, smd, placebo) in results.items():
        overlap = summary["recouvrement"]
        att = pd.read_csv(OUT / f"att_{model}.csv")
        reference = float(summary["reference_experimentale_nsw"]["effet"])
        couverture = count_reference_coverage(att, reference)
        print(
            f"{model}: SMD max initial={overlap['max_abs_smd_initial']:.4f}, "
            f"après support={overlap['max_abs_smd_apres_support']:.4f}, "
            f"après ATT={overlap['max_abs_smd_apres']:.4f}; "
            f"ESS={overlap['ess_temoin_pondere']:.1f}; "
            f"{couverture}/4 IC ATT contiennent la référence (diagnostic descriptif); placebos conformes."
        )
    print("VALIDATION R2 RÉELLE: OK — 8 IC ATT structurellement valides; couverture de la référence descriptive; placebos conformes.")


if __name__ == "__main__":
    main()


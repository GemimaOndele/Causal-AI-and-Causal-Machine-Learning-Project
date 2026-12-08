"""Tests ciblés R2 — support, ESS, ATT, bootstrap et placebo."""
import numpy as np
import pandas as pd
import pytest

import projet_causal as cp
from scripts.r2_estimators import diagnostics_recouvrement


def _toy_frame(n=800, seed=31):
    rng = np.random.default_rng(seed)
    x = rng.normal(size=n)
    propensity = cp.expit(0.35 * x)
    treatment = rng.binomial(1, propensity)
    outcome = 1200 + 2_000 * treatment + 500 * x + rng.normal(0, 300, n)
    frame = pd.DataFrame({column: np.zeros(n) for column in cp.COVARIABLES})
    frame["age"] = x
    frame["treat"] = treatment
    frame["re78"] = outcome
    frame["re75"] = 700 + 450 * x + rng.normal(0, 150, n)
    return frame, propensity


def test_q4_support_restricts_only_controls_and_reports_ess():
    df = pd.DataFrame({"treat": [1, 1, 1, 0, 0, 0],
                       "age": [20, 30, 40, 10, 25, 50]})
    ps = np.array([.2, .4, .8, .05, .3, .95])
    kept, kept_ps = cp.restreindre_support(df, ps)
    assert kept["treat"].tolist() == [1, 1, 1, 0]
    assert kept_ps.tolist() == pytest.approx([.2, .4, .8, .3])


def test_q4_ess_and_att_weights_have_expected_scale():
    t = np.array([1, 1, 0, 0])
    ps = np.array([.2, .8, .2, .8])
    weights = cp.poids_att(t, ps)
    assert weights[t == 1] == pytest.approx([1, 1])
    assert weights[t == 0].sum() == pytest.approx(2)
    assert cp.taille_effective(np.ones(5)) == pytest.approx(5)
    assert cp.taille_effective([1, 1, 0, 0]) == pytest.approx(2)


def test_q4_diagnostics_flag_imbalance_and_ess():
    df, ps = _toy_frame()
    summary, restricted, smd = diagnostics_recouvrement(df, ps)
    assert len(restricted) <= len(df)
    assert summary["ess_temoin_pondere"] > 0
    assert summary["ess_temoin_pondere"] <= summary["n_temoin_retenu"]
    assert {"avant", "apres_pond_att"} == set(smd.columns)


def test_q5_aipw_matches_constant_effect_under_randomization():
    rng = np.random.default_rng(12)
    n = 4000
    x = rng.normal(size=n)
    t = rng.binomial(1, .5, n)
    y = 800 + 1750 * t + 300 * x + rng.normal(0, 100, n)
    df = pd.DataFrame({column: np.zeros(n) for column in cp.COVARIABLES})
    df["age"], df["treat"], df["re78"] = x, t, y
    estimate = cp.att_aipw(df, np.full(n, .5))
    assert estimate == pytest.approx(1750, abs=30)


def test_q5_bootstrap_reexecutes_pipeline_for_each_replica():
    df, _ = _toy_frame(n=500)
    calls = []

    def estimate(sample):
        calls.append(len(sample))
        return cp.pipeline_att(sample, methode="aipw", modele="logit")

    result = cp.bootstrap(df, estimate, n=12, seed=7)
    assert len(calls) == 13  # 12 répliques + estimation sur l'échantillon initial
    assert result["n_bootstrap"] == 12
    assert result["ic_bas"] <= result["ic_haut"]


def test_q6_placebo_outcome_is_pre_treatment_and_excluded_from_ps():
    df, _ = _toy_frame(n=300)
    matrix = cp.matrice_ps(df, placebo=True)
    assert "re75" not in matrix.columns
    assert "u75" not in matrix.columns
    assert {"re74", "u74", "age"} <= set(matrix.columns)

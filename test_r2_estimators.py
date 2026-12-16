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


def test_reference_coverage_is_a_diagnostic_not_a_validity_invariant():
    # Un IC peut manquer la valeur de référence sans être mal formé.
    from scripts.validate_r2_results import count_reference_coverage

    att = pd.DataFrame({
        "ic_bas": [0.0, 2.0, 4.0, 5.0],
        "ic_haut": [2.0, 4.0, 6.0, 7.0],
    })
    assert count_reference_coverage(att, 3.0) == 1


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
    assert {"avant_restriction", "apres_support_non_pondere", "apres_pond_att"} == set(smd.columns)


@pytest.mark.parametrize("model", ["logit", "gbm"])
def test_q4_both_propensity_models_return_valid_scores(model):
    df, _ = _toy_frame(n=900, seed=52)
    score = cp.score_propension(df, modele=model)
    assert score.shape == (len(df),)
    assert np.isfinite(score).all()
    assert ((score > 0) & (score < 1)).all()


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


def test_q5_all_four_att_estimators_recover_constant_effect_with_known_score():
    rng = np.random.default_rng(20261208)
    n = 6000
    x = rng.normal(size=n)
    e = cp.expit(-0.2 + 0.8 * x)
    treatment = rng.binomial(1, e)
    outcome = 900 + 1700 * treatment + 650 * x + rng.normal(0, 250, n)
    frame = pd.DataFrame({column: np.zeros(n) for column in cp.COVARIABLES})
    frame["age"] = x
    frame["treat"] = treatment
    frame["re78"] = outcome

    estimates = {
        "g_computation": cp.att_regression(frame),
        "ipw": cp.att_ipw(frame, e),
        "appariement": cp.att_appariement(frame, e),
        "aipw": cp.att_aipw(frame, e),
    }
    # Le test porte sur un effet constant connu ; une tolérance large évite
    # de transformer l'aléa Monte-Carlo en test de précision artificielle.
    assert estimates["g_computation"] == pytest.approx(1700, abs=100)
    assert estimates["ipw"] == pytest.approx(1700, abs=120)
    assert estimates["appariement"] == pytest.approx(1700, abs=180)
    assert estimates["aipw"] == pytest.approx(1700, abs=120)


def test_q6_placebo_aipw_is_near_zero_when_pre_treatment_outcome_has_no_effect():
    rng = np.random.default_rng(20261209)
    n = 5000
    x = rng.normal(size=n)
    e = cp.expit(0.3 + 0.7 * x)
    treatment = rng.binomial(1, e)
    # re75 précède le traitement : aucune composante T dans l'équation.
    re75 = 600 + 500 * x + rng.normal(0, 180, n)
    frame = pd.DataFrame({column: np.zeros(n) for column in cp.COVARIABLES})
    frame["age"] = x
    frame["treat"] = treatment
    frame["re75"] = re75
    estimate = cp.att_aipw(frame, e, resultat="re75", placebo=True)
    assert estimate == pytest.approx(0, abs=35)



def test_q6_placebo_ipw_and_aipw_are_null_in_randomized_trial_with_known_probability():
    rng = np.random.default_rng(20261210)
    n = 5000
    x = rng.normal(size=n)
    e_known = 185 / 445
    treatment = rng.binomial(1, e_known, n)
    re75 = 500 + 400 * x + rng.normal(0, 160, n)
    frame = pd.DataFrame({column: np.zeros(n) for column in cp.COVARIABLES})
    frame["age"] = x
    frame["treat"] = treatment
    frame["re75"] = re75

    ps_known = np.full(n, e_known)
    ipw = cp.att_ipw(frame, ps_known, resultat="re75")
    aipw = cp.att_aipw(frame, ps_known, resultat="re75", placebo=True)
    assert ipw == pytest.approx(0, abs=30)
    assert aipw == pytest.approx(0, abs=30)


def test_q4_smd_uses_same_pre_restriction_standard_deviation():
    # The post-weighting SMD must use the pooled SD from the original sample,
    # not a newly shrunken SD after common-support restriction.
    from scripts.r2_estimators import _smd_reference

    x = np.array([0., 2., 4., 6., 8., 10.])
    treatment = np.array([1, 1, 1, 0, 0, 0])
    weights = np.array([1., 1., 1., 1., 3., 1.])
    reference_sd = np.sqrt((x[treatment == 1].var(ddof=1) +
                            x[treatment == 0].var(ddof=1)) / 2)
    observed = _smd_reference(x, treatment, weights, reference_sd)
    expected = (
        np.average(x[treatment == 1], weights=weights[treatment == 1]) -
        np.average(x[treatment == 0], weights=weights[treatment == 0])
    ) / reference_sd
    assert observed == pytest.approx(expected)



def test_q4_reports_weight_concentration_diagnostics():
    df, ps = _toy_frame(n=1200, seed=91)
    summary, restricted, _ = diagnostics_recouvrement(df, ps)
    assert 0 < summary["ess_sur_temoin_retenu"] <= 1
    assert summary["poids_temoin_max"] >= summary["poids_temoin_p95"] > 0
    assert 0 < summary["part_poids_max_temoin"] <= 1


def test_q6_randomized_raw_difference_reports_welch_interval():
    rng = np.random.default_rng(20261216)
    treatment = np.r_[np.ones(185, dtype=int), np.zeros(260, dtype=int)]
    outcome = 500 + rng.normal(0, 150, len(treatment))
    result = cp.difference_moyennes(outcome, treatment)

    assert result["n1"] == 185
    assert result["n0"] == 260
    assert result["ddl"] > 0
    assert result["ic_bas"] < result["effet"] < result["ic_haut"]
    assert "n_bootstrap" not in result


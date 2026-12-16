"""R2 — Diagnostics de recouvrement, ATT et placebo LaLonde/CPS.

Depuis la racine :
    python scripts/r2_estimators.py --bootstrap 200 --modele logit
    python scripts/r2_estimators.py --bootstrap 200 --modele gbm

Les scores et le support sont réestimés dans chaque réplication bootstrap via
cp.pipeline_att ; les fichiers bruts restent dans donnees/ et ne sont pas publiés.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.special import logit

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import projet_causal as cp

OUT = ROOT / "results" / "R2"
METHODS = ("regression", "ipw", "appariement", "aipw")


def _smd_reference(x: np.ndarray, treat: np.ndarray, weights: np.ndarray,
                   reference_sd: float) -> float:
    """SMD pondéré avec écart-type groupé de référence, fixé avant restriction."""
    x = np.asarray(x, dtype=float)
    treat = np.asarray(treat, dtype=int)
    weights = np.asarray(weights, dtype=float)
    if reference_sd == 0:
        difference = np.average(x[treat == 1], weights=weights[treat == 1]) - np.average(
            x[treat == 0], weights=weights[treat == 0]
        )
        return 0.0 if difference == 0 else float(np.copysign(np.inf, difference))
    mean_t = np.average(x[treat == 1], weights=weights[treat == 1])
    mean_c = np.average(x[treat == 0], weights=weights[treat == 0])
    return float((mean_t - mean_c) / reference_sd)


def diagnostics_recouvrement(df: pd.DataFrame, ps: np.ndarray) -> tuple[dict, pd.DataFrame, pd.DataFrame]:
    """Retourne les métriques de support, données retenues et SMD à échelle fixe."""
    treated = df["treat"].to_numpy() == 1
    controls = ~treated
    restricted, ps_restricted = cp.restreindre_support(df, ps)
    weights = cp.poids_att(restricted["treat"], ps_restricted)
    covariates = [c for c in cp.COVARIABLES if c in df.columns]
    reference_sd = {
        c: np.sqrt((df.loc[treated, c].var(ddof=1) + df.loc[controls, c].var(ddof=1)) / 2)
        for c in covariates
    }
    initial = {
        c: _smd_reference(df[c], df["treat"], np.ones(len(df)), reference_sd[c])
        for c in covariates
    }
    before_weighting = {
        c: _smd_reference(restricted[c], restricted["treat"],
                          np.ones(len(restricted)), reference_sd[c])
        for c in covariates
    }
    after = {
        c: _smd_reference(restricted[c], restricted["treat"], weights, reference_sd[c])
        for c in covariates
    }
    smd_table = pd.DataFrame({
        "avant_restriction": initial,
        "apres_support_non_pondere": before_weighting,
        "apres_pond_att": after,
    })
    control_weights = weights[restricted["treat"].to_numpy() == 0]
    n_control_kept = int((restricted["treat"] == 0).sum())
    n_control_original = int(controls.sum())
    summary = {
        "n_total_initial": int(len(df)),
        "n_traites": int(treated.sum()),
        "n_temoin_initial": n_control_original,
        "n_temoin_retenu": n_control_kept,
        "part_temoin_retenue": float(n_control_kept / n_control_original),
        "borne_score_traités": [float(ps[treated].min()), float(ps[treated].max())],
        "borne_score_temoin_initial": [float(ps[controls].min()), float(ps[controls].max())],
        "borne_score_temoin_retenu": [
            float(ps_restricted[restricted["treat"].to_numpy() == 0].min()),
            float(ps_restricted[restricted["treat"].to_numpy() == 0].max()),
        ],
        "ess_temoin_pondere": cp.taille_effective(control_weights),
        "ess_sur_temoin_retenu": float(cp.taille_effective(control_weights) / n_control_kept),
        "poids_temoin_max": float(control_weights.max()),
        "poids_temoin_p95": float(np.quantile(control_weights, 0.95)),
        "part_poids_max_temoin": float(control_weights.max() / control_weights.sum()),
        "max_abs_smd_initial": float(smd_table["avant_restriction"].abs().max()),
        "max_abs_smd_apres_support": float(smd_table["apres_support_non_pondere"].abs().max()),
        "max_abs_smd_apres": float(smd_table["apres_pond_att"].abs().max()),
        "seuil_equilibre": 0.1,
    }
    return summary, restricted, smd_table


def _bootstrap_att(df: pd.DataFrame, method: str, model: str, n_boot: int, seed: int) -> dict:
    # pipeline_att réapprend le score ET le support sur chaque échantillon bootstrap.
    estimator = lambda sample: cp.pipeline_att(
        sample, methode=method, modele=model, resultat="re78"
    )
    return cp.bootstrap(df, estimator, n=n_boot, seed=seed)


def estimer_att(df: pd.DataFrame, n_boot: int = 200, model: str = "logit", seed: int = 42) -> pd.DataFrame:
    rows = []
    for offset, method in enumerate(METHODS):
        result = _bootstrap_att(df, method, model, n_boot, seed + offset)
        rows.append({"estimateur": method, **result})
    return pd.DataFrame(rows).set_index("estimateur")


def placebo_re75(df: pd.DataFrame, n_boot: int = 200, model: str = "logit", seed: int = 142) -> pd.DataFrame:
    """Placebo : re75 comme outcome, sans re75/u75 dans l'ajustement."""
    rows = []
    for method in ("ipw", "aipw"):
        estimator = lambda sample: cp.pipeline_att(
            sample, methode=method, modele=model, resultat="re75", placebo=True
        )
        result = cp.bootstrap(df, estimator, n=n_boot, seed=seed + (method == "aipw"))
        rows.append({"echantillon": "NSW_traités_vs_CPS", "methode": method, **result})

    # Dans l'essai, la probabilité d'assignation est connue par randomisation.
    # On applique les mêmes estimateurs IPW/AIPW au placebo, puis on rapporte
    # aussi la différence brute comme contrôle expérimental.
    nsw, _ = cp.charger_lalonde()
    e_nsw = float(nsw["treat"].mean())
    for method in ("ipw", "aipw"):
        estimator = lambda sample, method=method: (
            cp.att_ipw(sample, np.full(len(sample), e_nsw), resultat="re75")
            if method == "ipw" else
            cp.att_aipw(sample, np.full(len(sample), e_nsw),
                        resultat="re75", placebo=True)
        )
        result = cp.bootstrap(nsw, estimator, n=n_boot,
                              seed=seed + 10 + (method == "aipw"))
        rows.append({"echantillon": "NSW_randomise", "methode": method, **result})
    reference = cp.difference_moyennes(nsw["re75"], nsw["treat"])
    rows.append({"echantillon": "NSW_randomise", "methode": "difference_moyennes", **reference})
    return pd.DataFrame(rows)


def _plot_overlap(df: pd.DataFrame, ps: np.ndarray, path: Path, model: str) -> None:
    fig, ax = plt.subplots(figsize=(7.5, 4.2))
    # L'énoncé demande explicitement la représentation sur l'échelle logit.
    logits = logit(np.clip(ps, 1e-6, 1 - 1e-6))
    bins = np.linspace(np.quantile(logits, .005), np.quantile(logits, .995), 36)
    for arm, label in ((1, "NSW traités"), (0, "Témoins CPS")):
        ax.hist(logits[df["treat"].to_numpy() == arm], bins=bins, density=True,
                alpha=.48, label=label)
    ax.set(xlabel="Logit du score de propension", ylabel="Densité",
           title=f"Support commun — {model}")
    ax.legend()
    fig.tight_layout()
    fig.savefig(path, dpi=180)
    plt.close(fig)


def _plot_love(smd: pd.DataFrame, path: Path) -> None:
    fig, ax = plt.subplots(figsize=(7.5, 5))
    y = np.arange(len(smd))
    ax.scatter(smd["avant_restriction"].abs(), y, label="Avant restriction")
    ax.scatter(smd["apres_support_non_pondere"].abs(), y, label="Après support, sans poids")
    ax.scatter(smd["apres_pond_att"].abs(), y, label="Après pondération ATT")
    ax.axvline(.1, linestyle="--", linewidth=1, label="Seuil |SMD| = 0,1")
    ax.set(yticks=y, yticklabels=smd.index, xlabel="|SMD|",
           title="Équilibre des covariables — love plot")
    ax.invert_yaxis()
    ax.legend()
    fig.tight_layout()
    fig.savefig(path, dpi=180)
    plt.close(fig)


def _plot_forest(table: pd.DataFrame, naive: dict, ols: dict,
                 reference: dict, path: Path) -> None:
    # Q5 exige explicitement naïf, MCO simple, les quatre ATT et la référence NSW.
    rows = [
        ("Naïf NSW vs CPS", naive),
        ("MCO simple", ols),
        *[(name, row.to_dict()) for name, row in table.iterrows()],
        ("Référence expérimentale NSW", reference),
    ]
    labels = [name for name, _ in rows]
    values = [float(row["effet"]) for _, row in rows]
    lower = [float(row["effet"] - row["ic_bas"]) for _, row in rows]
    upper = [float(row["ic_haut"] - row["effet"]) for _, row in rows]
    fig, ax = plt.subplots(figsize=(8.5, 5.2))
    y = np.arange(len(labels))
    ax.errorbar(values, y, xerr=[lower, upper], fmt="o", capsize=4)
    ax.axvline(reference["effet"], linestyle="--", linewidth=1, label="ATT expérimental NSW")
    ax.set(yticks=y, yticklabels=labels, xlabel="Effet sur re78 (dollars de 1982)",
           title="Comparaison des estimations — IC à 95 %")
    ax.invert_yaxis()
    ax.legend()
    fig.tight_layout()
    fig.savefig(path, dpi=180)
    plt.close(fig)


def produire_resultats(n_boot: int = 200, model: str = "logit", seed: int = 42) -> dict:
    OUT.mkdir(parents=True, exist_ok=True)
    nsw, observational = cp.charger_lalonde()
    ps = cp.score_propension(observational, modele=model)
    overlap, restricted, smd = diagnostics_recouvrement(observational, ps)
    smd.to_csv(OUT / f"smd_{model}.csv")
    _plot_overlap(observational, ps, OUT / f"support_{model}.png", model)
    _plot_love(smd, OUT / f"love_plot_{model}.png")

    reference = cp.difference_moyennes(nsw["re78"], nsw["treat"])
    naive = cp.difference_moyennes(observational["re78"], observational["treat"])
    ols = cp.regression_ajustee(observational, "re78 ~ treat")
    adjusted = estimer_att(observational, n_boot, model, seed)
    adjusted.to_csv(OUT / f"att_{model}.csv")
    _plot_forest(adjusted, naive, ols, reference, OUT / f"forest_att_{model}.png")

    placebo = placebo_re75(observational, n_boot, model, seed + 100)
    placebo.to_csv(OUT / f"placebo_re75_{model}.csv", index=False)

    summary = {
        "modele_score": model,
        "bootstrap_repetitions": n_boot,
        "reference_experimentale_nsw": reference,
        "comparaison_naive_nsw_cps": naive,
        "mco_simple_nsw_cps": ols,
        "recouvrement": overlap,
        "att_observationnels": adjusted.reset_index().to_dict(orient="records"),
        "placebo_re75": placebo.to_dict(orient="records"),
        "interpretation": {
            "support": "Les témoins hors de l'étendue du score des traités sont exclus ; les traités définissent la population cible de l'ATT.",
            "equilibre": "Un |SMD| inférieur à 0,1 est une règle diagnostique usuelle, pas une preuve d'absence de confusion non observée.",
            "ess": "Une ESS faible signale que les poids concentrent l'information sur peu de témoins et rendent l'estimation instable.",
            "aipw": "La double robustesse vaut sous ignorabilité et positivité : l'estimateur est consistant si le modèle d'issue ou le score est correctement spécifié.",
            "placebo": "Un effet placebo non nul fragilise la stratégie d'identification ; un effet nul ne prouve pas l'ignorabilité.",
        },
    }
    (OUT / f"resume_r2_{model}.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bootstrap", type=int, default=200)
    parser.add_argument("--modele", choices=("logit", "gbm"), default="logit")
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()
    result = produire_resultats(args.bootstrap, args.modele, args.seed)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

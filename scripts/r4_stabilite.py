"""R4 — Contrôle de stabilité numérique des méta-apprenants (Q8–Q9).

Objectif : expliquer les écarts constatés à la réexécution (docs/controle_reexecution_r4.json)
et vérifier que les conclusions Q8–Q9 ne dépendent pas d'un aléa numérique.

Trois expériences, sans modifier projet_causal.py :
  A. Graine du régresseur (cp._reg) variée de 0 à N-1, découpage 70/30 fixé (graine 42).
     L'arrêt précoce de HistGradientBoosting est actif (n > 10 000) et tire 10 % de
     validation interne avec cette graine : c'est la source d'aléa visée.
  B. Même chose sans arrêt précoce (early_stopping=False, 100 itérations).
  C. Graine du découpage 70/30 variée (régresseur fixé à 42) : robustesse de la décision.

Usage : python scripts/r4_stabilite.py [--n-seeds 20] [--n-splits 10]
Sortie : results/R4/stabilite/*.csv et docs/r4_stabilite.json
"""
import argparse, json, sys
from pathlib import Path
import numpy as np
import pandas as pd
import sklearn
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.model_selection import train_test_split

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import projet_causal as cp

E, VALEUR, COUT = .5, .60, .02
LEARNERS = {'S-learner': cp.s_learner, 'T-learner': cp.t_learner,
            'X-learner': cp.x_learner, 'DR-learner': cp.dr_learner}
_REG_ORIGINAL = cp._reg


def regle(X):
    return (X.womens + X.history / 1e5).to_numpy()


def utiliser_regresseur(seed, early_stopping='auto'):
    def _reg(seed_ignored=42):
        return HistGradientBoostingRegressor(max_iter=100, max_leaf_nodes=7, min_samples_leaf=80,
                                             l2_regularization=5, learning_rate=.05,
                                             random_state=seed, early_stopping=early_stopping)
    cp._reg = _reg


def un_run(hill, split_seed, validation=True):
    Xa, Xt, ta, tt, ya, yt = cp.preparer_uplift(hill, bras='femmes', resultat='visit', seed=split_seed)
    ligne = {}
    for nom, f in LEARNERS.items():
        tau = f(Xa, ta, ya, Xt)
        pol = (tau * VALEUR > COUT).astype(int)
        v = cp.valeur_politique(yt, tt, pol, valeur=VALEUR, cout=COUT, e=E)
        ligne[f'{nom} | uplift moyen'] = float(tau.mean())
        ligne[f'{nom} | Qini test'] = cp.courbe_qini(yt, tt, tau, e=E)['coefficient']
        ligne[f'{nom} | part ciblée'] = v['part_ciblee']
        ligne[f'{nom} | gain / 100 000'] = v['gain_100000']
        ligne[f'{nom} | accord règle'] = float((pol == Xt.womens.to_numpy()).mean())
    ligne['Règle métier | Qini test'] = cp.courbe_qini(yt, tt, regle(Xt), e=E)['coefficient']
    ligne['Règle métier | gain / 100 000'] = cp.valeur_politique(yt, tt, Xt.womens.to_numpy().astype(int),
                                                                 valeur=VALEUR, cout=COUT, e=E)['gain_100000']
    ligne['Envoyer à tous | gain / 100 000'] = cp.valeur_politique(yt, tt, np.ones(len(yt), int),
                                                                   valeur=VALEUR, cout=COUT, e=E)['gain_100000']
    ligne['Effet moyen test'] = cp.difference_moyennes(yt, tt)['effet']
    if validation:
        ia, iv = train_test_split(np.arange(len(ya)), test_size=.25, random_state=split_seed, stratify=ta)
        qv = {nom: cp.courbe_qini(ya[iv], ta[iv], f(Xa.iloc[ia], ta[ia], ya[ia], Xa.iloc[iv]), e=E)['coefficient']
              for nom, f in LEARNERS.items()}
        ligne['Apprenant retenu (validation)'] = max(qv, key=qv.get)
        retenu = max(qv, key=qv.get)
        # Comparaison confirmatoire : l'apprenant choisi en validation, évalué une seule fois sur le test.
        ligne['Apprenant retenu | Qini test'] = ligne[f'{retenu} | Qini test']
        ligne['Apprenant retenu > règle sur le test'] = bool(ligne[f'{retenu} | Qini test'] > ligne['Règle métier | Qini test'])
        ligne['Règle en tête en validation'] = bool(
            cp.courbe_qini(ya[iv], ta[iv], regle(Xa)[iv], e=E)['coefficient'] > max(qv.values()))
    return ligne


def resumer(df):
    num = df.select_dtypes('number')
    r = pd.DataFrame({'moyenne': num.mean(), 'écart-type': num.std(ddof=1),
                      'min': num.min(), 'max': num.max()})
    return r


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--n-seeds', type=int, default=20)
    p.add_argument('--n-splits', type=int, default=10)
    a = p.parse_args()
    hill = cp.charger_hillstrom()
    out = ROOT / 'results' / 'R4' / 'stabilite'; out.mkdir(parents=True, exist_ok=True)

    res = {}
    for cle, es in [('A_graine_regresseur', 'auto'), ('B_sans_arret_precoce', False)]:
        rows = []
        for s in range(a.n_seeds):
            utiliser_regresseur(s, es)
            rows.append({'graine_regresseur': s, **un_run(hill, 42)})
            print(cle, s, flush=True)
        df = pd.DataFrame(rows); df.to_csv(out / f'{cle}.csv', index=False)
        resumer(df.drop(columns='graine_regresseur')).to_csv(out / f'{cle}_resume.csv')
        res[cle] = df

    rows = []
    for s in range(a.n_splits):
        utiliser_regresseur(42, 'auto')
        rows.append({'graine_decoupage': s, **un_run(hill, s)})
        print('C', s, flush=True)
    dfc = pd.DataFrame(rows); dfc.to_csv(out / 'C_graine_decoupage.csv', index=False)
    resumer(dfc.drop(columns='graine_decoupage')).to_csv(out / 'C_graine_decoupage_resume.csv')
    cp._reg = _REG_ORIGINAL

    def plage(df, col):
        return [round(float(df[col].min()), 5), round(float(df[col].max()), 5)]

    synthese = {'environnement': {'python': sys.version.split()[0], 'numpy': np.__version__,
                                  'pandas': pd.__version__, 'scikit-learn': sklearn.__version__},
                'n_graines': a.n_seeds, 'n_decoupages': a.n_splits}
    for cle, df in [*res.items(), ('C_graine_decoupage', dfc)]:
        d = {}
        for nom in LEARNERS:
            d[nom] = {k: plage(df, f'{nom} | {k}') for k in
                      ['uplift moyen', 'Qini test', 'part ciblée', 'gain / 100 000', 'accord règle']}
        d['Règle métier'] = {'Qini test': plage(df, 'Règle métier | Qini test'),
                             'gain / 100 000': plage(df, 'Règle métier | gain / 100 000')}
        d['Envoyer à tous'] = {'gain / 100 000': plage(df, 'Envoyer à tous | gain / 100 000')}
        d['Apprenant retenu (validation)'] = df['Apprenant retenu (validation)'].value_counts().to_dict()
        d['Règle en tête en validation (part des runs)'] = float(df['Règle en tête en validation'].mean())
        d['Règle > apprenant retenu en validation (part des runs)'] = d.pop('Règle en tête en validation (part des runs)')
        d['Apprenant retenu en validation > règle sur le test (part des runs, confirmatoire)'] = float(df['Apprenant retenu > règle sur le test'].mean())
        # Enveloppe oracle : maximum des quatre Qini sur le test, optimiste par construction (post-sélection).
        meilleur_ml = df[[f'{n} | Qini test' for n in LEARNERS]].max(axis=1)
        d['Enveloppe oracle descriptive : max des 4 apprenants > règle sur le test (optimiste)'] = float((meilleur_ml > df['Règle métier | Qini test']).mean())
        d['Règle > envoyer à tous (part des runs)'] = float(
            (df['Règle métier | gain / 100 000'] > df['Envoyer à tous | gain / 100 000']).mean())
        synthese[cle] = d
    (ROOT / 'docs' / 'r4_stabilite.json').write_text(json.dumps(synthese, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps(synthese, ensure_ascii=False, indent=1))


if __name__ == '__main__':
    try:
        main()
    finally:
        # Toujours restaurer le régresseur partagé, même si une expérience échoue.
        cp._reg = _REG_ORIGINAL

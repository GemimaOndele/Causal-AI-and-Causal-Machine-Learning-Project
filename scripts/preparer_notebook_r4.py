"""R4 — étapes 8 et 9 (X/DR-learner, Qini, calibration, politique de ciblage), Q8 et Q9.

Construit puis exécute `r4_uplift_evaluation.ipynb` depuis la racine du dépôt :
    python scripts/preparer_notebook_r4.py
Les figures et tableaux sont exportés dans `results/R4/`. Les CSV bruts restent locaux.
"""
from pathlib import Path
import os
import sys
import nbformat as nbf
from nbclient import NotebookClient
from jupyter_client import KernelManager

root = Path(__file__).resolve().parents[1]
os.chdir(root)
cells = []
def md(s): cells.append(nbf.v4.new_markdown_cell(s))
def code(s): cells.append(nbf.v4.new_code_cell(s))

md('''# Partie B — Étapes 8 et 9 : effets hétérogènes, évaluation et décision (R4)

Responsable : Omar KRARTI (R4). S/T-learner : Yaye Aminata DIAGNE (R3) ; ils sont recalculés ici sur le même découpage pour la comparaison.

**Question.** À qui envoyer l'e-mail « Femmes » ? On compare l'e-mail Femmes à l'absence d'e-mail sur le résultat `visit` (visite du site dans les deux semaines).

**Cadre d'identification.** L'affectation est tirée au sort (un tiers par bras). Restreint aux bras Femmes et Aucun, la propension est connue par construction : e = 0,5 pour tout client. L'uplift τ(x) = E[Y(1) − Y(0) | X = x] est donc identifié grâce à l'ignorabilité issue de la randomisation, sous cohérence et absence d'interférence ; seule la qualité de son *estimation* est en jeu. Toute l'évaluation se fait sur l'échantillon test (30 %), jamais sur l'apprentissage.

Les fonctions utilisées sont dans `projet_causal.py` (S/T/X/DR-learner, `courbe_qini`, `uplift_par_decile`, `valeur_politique`).''')

code('''import os
os.environ['OMP_NUM_THREADS'] = '2'
import json
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split
import projet_causal as cp
plt.rcParams.update({'figure.figsize': (7, 3.6), 'axes.spines.top': False,
                     'axes.spines.right': False, 'font.size': 10})
BLEU, ORANGE, VIOLET, VERT, GRIS = '#2563A8', '#E07B1A', '#7B3FA0', '#2E8B57', '#52606D'
COULEURS = {'S-learner': GRIS, 'T-learner': ORANGE, 'X-learner': BLEU, 'DR-learner': VIOLET, 'Règle métier': VERT}
OUT = Path('results/R4'); OUT.mkdir(parents=True, exist_ok=True)
E = 0.5          # propension connue par le protocole (bras Femmes vs Aucun)
SEED = 42
hill = cp.charger_hillstrom()
Xa, Xt, ta, tt, ya, yt = cp.preparer_uplift(hill, bras='femmes', resultat='visit', seed=SEED)
print(f"Apprentissage : {Xa.shape} | part traitée {ta.mean():.3f}")
print(f"Test          : {Xt.shape} | part traitée {tt.mean():.3f}")
ate_test = cp.difference_moyennes(yt, tt)
ate_app = cp.difference_moyennes(ya, ta)
print(f"Effet moyen observé, apprentissage (visit) : {ate_app['effet']:.4f} "
      f"[{ate_app['ic_bas']:.4f} ; {ate_app['ic_haut']:.4f}]")
print(f"Effet moyen observé, test (visit)          : {ate_test['effet']:.4f} "
      f"[{ate_test['ic_bas']:.4f} ; {ate_test['ic_haut']:.4f}]")''')

md('''## Étape 8 — Les quatre méta-apprenants

Régresseur de base commun : `cp._reg()`, un gradient boosting régularisé (100 arbres de 7 feuilles, au moins 80 clients par feuille, pénalité L2).

* **S-learner** : un seul modèle μ̂(x, t), τ̂(x) = μ̂(x, 1) − μ̂(x, 0).
* **T-learner** : μ̂₁ sur les traités, μ̂₀ sur les témoins, τ̂ = μ̂₁ − μ̂₀.
* **X-learner** (R4) : effets imputés D₁ = Y − μ̂₀(X) chez les traités et D₀ = μ̂₁(X) − Y chez les témoins, régressés sur X (τ̂₁, τ̂₀), puis combinés avec la propension connue : τ̂ = e·τ̂₀ + (1 − e)·τ̂₁. Avec e = 0,5, c'est la moyenne des deux.
* **DR-learner** (R4) : pseudo-résultat AIPW φ = μ̂₁ − μ̂₀ + (T − e)/(e(1 − e))·(Y − μ̂_T), où μ̂₀, μ̂₁ sont appris sur un pli et évalués sur l'autre (validation croisée à 2 plis), puis φ est régressé sur X.''')

code('''learners = {'S-learner': cp.s_learner, 'T-learner': cp.t_learner,
            'X-learner': cp.x_learner, 'DR-learner': cp.dr_learner}
uplifts = {}
for nom, f in learners.items():
    kwargs = {'e': E} if nom in ('X-learner', 'DR-learner') else {}
    uplifts[nom] = f(Xa, ta, ya, Xt, **kwargs)
U = pd.DataFrame(uplifts)
resume = U.describe(percentiles=[.1, .5, .9]).T[['mean', 'std', 'min', '10%', '50%', '90%', 'max']]
resume['part τ̂·0,60 > 0,02'] = (U * 0.60 > 0.02).mean()
display(resume.round(4))''')

md('''### Accord entre apprenants et profil des clients réceptifs

On compare (1) les corrélations de Pearson et de Spearman des uplifts prédits — Spearman mesure l'accord sur le *classement*, qui est ce qui compte pour cibler ; (2) l'uplift moyen prédit selon `womens`, confronté à l'uplift **observé** sur le test (différence de moyennes, IC de Welch), qui ne dépend d'aucun modèle.''')

code('''corr = pd.concat({'Pearson': U.corr(), 'Spearman (classement)': U.corr('spearman')}, axis=1)
display(corr.round(2))

par_womens = U.groupby(Xt.womens.to_numpy()).mean().T
par_womens.columns = ['womens = 0', 'womens = 1']
obs_w = {v: cp.difference_moyennes(yt[Xt.womens == v], tt[Xt.womens == v]) for v in (0, 1)}
par_womens.loc['Observé (test)'] = [obs_w[0]['effet'], obs_w[1]['effet']]
par_womens.loc['  IC 95 % bas'] = [obs_w[0]['ic_bas'], obs_w[1]['ic_bas']]
par_womens.loc['  IC 95 % haut'] = [obs_w[0]['ic_haut'], obs_w[1]['ic_haut']]
par_womens.loc['Effectif test'] = [(Xt.womens == 0).sum(), (Xt.womens == 1).sum()]
display(par_womens.round(4))

fig, axes = plt.subplots(1, 2, figsize=(12, 3.8))
x = np.arange(2); w = .16
for i, nom in enumerate(U):
    axes[0].bar(x + (i - 2) * w, par_womens.loc[nom], w, label=nom, color=COULEURS[nom])
axes[0].errorbar(x + 2 * w, par_womens.loc['Observé (test)'],
                 yerr=[par_womens.loc['Observé (test)'] - par_womens.loc['  IC 95 % bas'],
                       par_womens.loc['  IC 95 % haut'] - par_womens.loc['Observé (test)']],
                 fmt='D', color='black', capsize=4, label='Observé (IC 95 %)')
axes[0].set_xticks(x, ['N\\'a pas acheté femmes', 'A acheté femmes'])
axes[0].axhline(0, color=GRIS, lw=.8)
axes[0].set(ylabel='Uplift sur visit', title='Uplift moyen selon womens (test)')
axes[0].legend(fontsize=8, ncol=2)
im = axes[1].imshow(U.corr('spearman'), vmin=.5, vmax=1, cmap='Blues')
axes[1].set_xticks(range(4), [n.split('-')[0] for n in U]); axes[1].set_yticks(range(4), list(U))
for i in range(4):
    for j in range(4):
        axes[1].text(j, i, f"{U.corr('spearman').iat[i, j]:.2f}", ha='center', va='center', fontsize=9)
axes[1].set_title('Corrélation de Spearman des uplifts prédits'); fig.colorbar(im, ax=axes[1], shrink=.8)
fig.tight_layout(); fig.savefig(OUT / 'uplift_womens_correlations.png', dpi=150); plt.show()''')

md('''**Lecture.** Les barres de gauche montrent que les quatre apprenants concentrent l'effet chez les clientes et clients ayant déjà acheté des articles femmes, ce que confirme l'uplift observé (losanges noirs), qui ne repose sur aucun modèle. La carte de droite mesure l'accord sur l'ordre des clients.

Pour affiner le profil, on regarde l'uplift **observé** sur le test dans quelques segments simples (womens × mens, nouveau client, ancienneté du dernier achat, canal). Ces IC sont non corrigés pour multiplicité : c'est une lecture descriptive, pas une série de tests.''')

code('''test = Xt.copy(); test['t'] = tt; test['y'] = yt
test['achats'] = np.select([(test.womens == 1) & (test.mens == 1), test.womens == 1, test.mens == 1],
                           ['femmes + hommes', 'femmes seulement', 'hommes seulement'], 'aucun')
test['recence'] = pd.cut(test.recency, [0, 3, 6, 12], labels=['1-3 mois', '4-6 mois', '7-12 mois'])
test['canal'] = np.select([test.channel_Web == 1, test.channel_Phone == 1], ['Web', 'Téléphone'], 'Multicanal')
test['client'] = np.where(test.newbie == 1, 'nouveau', 'ancien')
test['pred_DR'] = U['DR-learner'].to_numpy()
lignes = []
for var in ['achats', 'client', 'recence', 'canal']:
    for niveau, g in test.groupby(var, observed=True):
        r = cp.difference_moyennes(g.y, g.t)
        lignes.append({'variable': var, 'niveau': niveau, 'n': len(g), 'uplift observé': r['effet'],
                       'IC bas': r['ic_bas'], 'IC haut': r['ic_haut'], 'uplift prédit (DR)': g.pred_DR.mean()})
profils = pd.DataFrame(lignes).set_index(['variable', 'niveau'])
profils.to_csv(OUT / 'profils_uplift.csv')
display(profils.round(4))''')

md('''### Q8 — Réponse

**Les apprenants sont-ils d'accord ?** Oui sur l'essentiel, moins sur le détail. Les corrélations de rang (Spearman) des uplifts prédits vont de 0,75 (DR face à T) à 0,92 (T et X). Les quatre apprenants placent l'essentiel de l'effet chez les clients ayant acheté des articles femmes l'an passé (6,1 à 7,5 points de visite en plus) et prédisent 1 à 2 points pour les autres. L'uplift observé sur le test, sans aucun modèle, confirme cet écart : +6,2 points [4,5 ; 7,8] contre +0,5 point [−1,1 ; 2,1]. Les désaccords portent surtout sur l'ordre *à l'intérieur* de ces deux groupes, là où le signal est faible. Les uplifts moyens de T, X et DR (≈ 5 points) collent à l'effet moyen de l'apprentissage (4,9 points) ; le test donne 3,6 points [2,4 ; 4,8], écart compatible avec le bruit d'échantillonnage. Sur l'ensemble des bras Femmes et Aucun, le test A/B de Q7 (R3) donne +4,5 points [3,9 ; 5,2] : les trois chiffres sont cohérents.

**Profil le plus réactif.** Les clients ayant acheté des articles femmes, en particulier « femmes seulement » (+6,4 points [4,7 ; 8,2]), et plutôt ceux qui achètent sur le Web. Les clients n'ayant acheté que des articles hommes ne réagissent pas à l'e-mail Femmes. Ni la récence ni le statut de nouveau client ne font apparaître d'écart net. C'est cohérent avec le contenu du message.

**Pourquoi le S-learner « gomme » l'effet.** Le traitement n'est qu'une variable parmi d'autres dans un modèle régularisé qui optimise la *prédiction* de Y, pas celle de τ. Si T explique peu de variance face à `history` ou `recency`, les arbres découpent rarement sur T, et la régularisation (feuilles d'au moins 80 clients, pénalité L2, apprentissage lent) rétrécit sa contribution vers 0. τ̂(x) = μ̂(x,1) − μ̂(x,0) est alors biaisé vers zéro et peu hétérogène. On le voit ici : uplift moyen de 3,8 points contre 4,9 points observés sur l'apprentissage où il a été appris (≈ −24 % ; −9 à −17 % selon la graine du régresseur), et 1,0 point seulement chez les clients sans achat femmes.

**Pourquoi le DR-learner calcule φ hors échantillon.** Si μ̂₀ et μ̂₁ étaient appris sur les clients mêmes où l'on calcule φ, les résidus Y − μ̂_T seraient artificiellement petits (sur-apprentissage) et dépendraient du bruit propre à chaque client. Le terme de correction AIPW serait biaisé, et la régression finale apprendrait en partie ce bruit. Le cross-fitting rend l'erreur de μ̂ indépendante de l'observation corrigée. C'est ce qui donne au DR-learner sa double robustesse et une erreur de second ordre seulement (Kennedy, 2023). Ici e = 0,5 est connu exactement, donc E[φ | X] = τ(X) quel que soit μ̂ ; le cross-fitting sert surtout à ne pas gonfler la variance par sur-apprentissage.''')

md('''## Étape 9 — Évaluer et décider

On ne voit jamais l'effet individuel : on évalue un **classement** sur l'échantillon test randomisé. La convention de `cp.courbe_qini` est le gain incrémental Horvitz–Thompson cumulé, divisé par N : pour la fraction p des clients les mieux classés, Q(p) = (1/N) Σ Yᵢ (Tᵢ/e − (1 − Tᵢ)/(1 − e)). Le ciblage aléatoire donne la diagonale p·Q(1). Le coefficient de Qini est l'aire entre la courbe et cette diagonale.

**Règle métier** fournie : score = `womens` + `history`/10⁵ (clients femmes d'abord, plus gros acheteurs en premier).

**Choix du modèle sans fuite.** Choisir le meilleur apprenant sur le test puis annoncer sa performance sur ce même test serait optimiste. On choisit donc le meilleur apprenant sur une **validation interne** (25 % de l'échantillon d'apprentissage, modèles réappris sur les 75 % restants) ; le test sert ensuite à confirmer.''')

code('''# 1) Sélection sur une validation interne à l'apprentissage
ia, iv = train_test_split(np.arange(len(ya)), test_size=.25, random_state=SEED, stratify=ta)
qini_val = {}
for nom, f in learners.items():
    kwargs = {'e': E} if nom in ('X-learner', 'DR-learner') else {}
    s = f(Xa.iloc[ia], ta[ia], ya[ia], Xa.iloc[iv], **kwargs)
    qini_val[nom] = cp.courbe_qini(ya[iv], ta[iv], s, e=E)['coefficient']
qini_val['Règle métier'] = cp.courbe_qini(ya[iv], ta[iv], (Xa.womens + Xa.history / 1e5).iloc[iv].to_numpy(), e=E)['coefficient']
qini_val = pd.Series(qini_val, name='Qini validation')
meilleur = qini_val.drop('Règle métier').idxmax()
display(qini_val.round(5).to_frame())
print('Apprenant retenu sur la validation :', meilleur)''')

code('''# 2) Courbes de Qini sur le test
classements = dict(uplifts)
classements['Règle métier'] = (Xt.womens + Xt.history / 1e5).to_numpy()
qini = {nom: cp.courbe_qini(yt, tt, s, e=E) for nom, s in classements.items()}

# IC bootstrap (1 000 tirages appariés, stratifiés par bras) du Qini et de l'écart à la règle métier
rng = np.random.default_rng(SEED); B = 1000
groupes = [np.flatnonzero(tt == v) for v in (0, 1)]
boot = {nom: [] for nom in classements}
for _ in range(B):
    idx = np.concatenate([rng.choice(g, len(g), replace=True) for g in groupes])
    for nom, s in classements.items():
        boot[nom].append(cp.courbe_qini(yt[idx], tt[idx], s[idx], e=E)['coefficient'])
boot = pd.DataFrame(boot)
ecart = boot.drop(columns='Règle métier').sub(boot['Règle métier'], axis=0)
tab_qini = pd.DataFrame({
    'Qini test': {n: q['coefficient'] for n, q in qini.items()},
    'IC 95 % bas': boot.quantile(.025), 'IC 95 % haut': boot.quantile(.975),
    'Écart à la règle': ecart.mean(), 'Écart IC bas': ecart.quantile(.025), 'Écart IC haut': ecart.quantile(.975),
    'P(apprenant > règle)': (ecart > 0).mean()})
tab_qini.loc['Règle métier', ['Écart à la règle', 'Écart IC bas', 'Écart IC haut', 'P(apprenant > règle)']] = np.nan
tab_qini['Qini validation'] = qini_val
tab_qini.to_csv(OUT / 'qini.csv')
display(tab_qini.round(5))

fig, ax = plt.subplots(figsize=(8, 4.6))
for nom, q in qini.items():
    ax.plot(q['fraction'], q['gain'] * 100, label=f"{nom} (Qini = {q['coefficient'] * 100:.3f})",
            color=COULEURS[nom], lw=2.4 if nom in (meilleur, 'Règle métier') else 1.3,
            ls='--' if nom == 'Règle métier' else '-')
q1 = qini['X-learner']['gain'][-1] * 100
ax.plot([0, 1], [0, q1], color='black', lw=1, ls=':', label='Ciblage aléatoire')
ax.set(xlabel='Part des clients ciblés (classés par score décroissant)',
       ylabel='Visites incrémentales pour 100 clients',
       title='Courbes de Qini — e-mail Femmes, visit, échantillon test')
ax.legend(fontsize=8, loc='lower right'); fig.tight_layout()
fig.savefig(OUT / 'qini.png', dpi=150); plt.show()''')

md('''**Lecture.** Toutes les courbes dominent la diagonale aléatoire. Le gain grimpe sur les 50 à 55 % premiers clients (les acheteurs d'articles femmes), puis plafonne vers 3,5 visites pour 100 clients : envoyer l'e-mail au reste n'apporte plus de visites. Sur le test, les quatre apprenants ont un Qini de 0,72 à 0,78 (×100) contre 0,58 pour la règle métier : ils classent mieux *à l'intérieur* du groupe des acheteurs femmes. Mais l'IC bootstrap de l'écart à la règle contient 0 pour chaque apprenant. Et sur la validation interne, c'est la règle qui obtient le meilleur Qini (0,96 contre 0,58 à 0,74). Aucun classement ne domine donc nettement les autres : le gain des apprenants sur la règle n'est pas établi.''')

code('''# 3) Calibration par décile — apprenant retenu sur la validation
cal = cp.uplift_par_decile(yt, tt, U[meilleur].to_numpy())
cal.to_csv(OUT / f'calibration_{meilleur}.csv', index=False)
display(cal[['decile', 'n', 'predit', 'effet', 'ic_bas', 'ic_haut']].round(4))

fig, axes = plt.subplots(1, 2, figsize=(12, 3.8))
axes[0].bar(cal.decile - .2, cal.predit * 100, .4, color=COULEURS[meilleur], label='Prédit (moyenne)')
axes[0].errorbar(cal.decile + .2, cal.effet * 100, yerr=[(cal.effet - cal.ic_bas) * 100, (cal.ic_haut - cal.effet) * 100],
                 fmt='o', color='black', capsize=3, label='Observé (IC 95 %)')
axes[0].axhline(0, color=GRIS, lw=.8)
axes[0].set(xlabel='Groupe (1 = uplift prédit le plus fort)', ylabel='Uplift (points de %)',
            title=f'Calibration par groupe de quantile — {meilleur}')
axes[0].legend(fontsize=8)
lim = [min(cal.ic_bas.min(), 0) * 100, max(cal.ic_haut.max(), cal.predit.max()) * 100]
axes[1].errorbar(cal.predit * 100, cal.effet * 100, yerr=[(cal.effet - cal.ic_bas) * 100, (cal.ic_haut - cal.effet) * 100],
                 fmt='o', color=COULEURS[meilleur], capsize=3)
axes[1].plot(lim, lim, color=GRIS, ls='--', lw=1, label='Calibration parfaite')
axes[1].set(xlabel='Uplift prédit (points)', ylabel='Uplift observé (points)', title='Prédit vs observé')
axes[1].legend(fontsize=8); fig.tight_layout()
fig.savefig(OUT / 'calibration.png', dpi=150); plt.show()''')

md('''**Lecture.** `uplift_par_decile` regroupe les ex aequo (un gradient boosting prédit en escalier) ; ici on obtient bien dix groupes d'environ 1 280 clients. La calibration est bonne sur la tendance : les cinq premiers groupes (uplift prédit 5 à 8 points) ont un uplift observé de 5 à 8 points ; les cinq derniers (prédit 0 à 3 points) ont un uplift observé proche de zéro (−0,4 à 1,8 point, IC contenant 0). La frontière tombe entre les groupes 5 et 6, exactement là où passe le seuil de décision 0,02/0,60 ≈ 3,3 points. À l'intérieur de chaque bloc, l'ordre n'est pas vérifiable : les IC (± 4 points) sont plus larges que les écarts prédits. Le modèle sépare donc deux populations, il ne gradue pas finement l'effet.''')

code('''# 4) Valeur des politiques d'envoi
VALEUR, COUT = 0.60, 0.02
seuil = COUT / VALEUR
n = len(yt)
politiques = {'Envoyer à tous': np.ones(n, int), 'Envoyer à personne': np.zeros(n, int),
              'Règle métier (womens = 1)': Xt.womens.to_numpy().astype(int)}
for nom in U:
    politiques[f'{nom} : τ̂·0,60 > 0,02'] = (U[nom].to_numpy() * VALEUR > COUT).astype(int)

def z_politique(p):
    """Contribution individuelle HT à la valeur incrémentale (même formule que cp.valeur_politique)."""
    return p * (VALEUR * yt * (tt / E - (1 - tt) / (1 - E)) - COUT)

lignes = []
z_tous = z_politique(politiques['Envoyer à tous'])
for nom, p in politiques.items():
    v = cp.valeur_politique(yt, tt, p, valeur=VALEUR, cout=COUT, e=E)
    d = z_politique(p) - z_tous  # comparaison appariée à « envoyer à tous »
    se_d = d.std(ddof=1) / np.sqrt(n)
    lignes.append({'politique': nom, 'part ciblée': v['part_ciblee'], 'valeur / client ($)': v['valeur_par_client'],
                   'IC bas': v['ic_bas'], 'IC haut': v['ic_haut'], 'gain pour 100 000 clients ($)': v['gain_100000'],
                   'écart vs tous / 100 000 ($)': 1e5 * d.mean(),
                   'écart IC bas': 1e5 * (d.mean() - 1.96 * se_d), 'écart IC haut': 1e5 * (d.mean() + 1.96 * se_d),
                   'accord avec règle métier': (p == politiques['Règle métier (womens = 1)']).mean()})
tab_pol = pd.DataFrame(lignes).set_index('politique')
tab_pol.to_csv(OUT / 'politiques.csv')
print(f'Seuil de décision : τ̂ > {seuil:.4f} (≈ {seuil * 100:.2f} points de visite)')
display(tab_pol.round(4))

fig, ax = plt.subplots(figsize=(8, 3.8))
y_pos = np.arange(len(tab_pol))[::-1]
ax.errorbar(tab_pol['gain pour 100 000 clients ($)'], y_pos,
            xerr=[1e5 * (tab_pol['valeur / client ($)'] - tab_pol['IC bas']),
                  1e5 * (tab_pol['IC haut'] - tab_pol['valeur / client ($)'])],
            fmt='o', color=BLEU, capsize=4)
ax.axvline(0, color=GRIS, ls='--', lw=1)
ax.set_yticks(y_pos, tab_pol.index)
ax.set(xlabel='Marge incrémentale pour 100 000 clients ($), IC 95 %',
       title='Valeur des politiques d\\'envoi (test, vs aucun e-mail)')
fig.tight_layout(); fig.savefig(OUT / 'politiques.png', dpi=150); plt.show()''')

md('''**Sensibilité au seuil.** Le coût de 0,02 $ inclut un risque de désabonnement difficile à chiffrer. On fait varier la part ciblée en suivant le classement de l'apprenant retenu et celui de la règle métier, pour voir si la recommandation dépend du réglage exact.''')

code('''parts = np.linspace(0.05, 1, 20)
sens = {}
for nom, s in [(meilleur, U[meilleur].to_numpy()), ('Règle métier', classements['Règle métier'])]:
    rang = np.argsort(-s, kind='stable')
    vals = []
    for p in parts:
        pol = np.zeros(n, int); pol[rang[:int(round(p * n))]] = 1
        vals.append(cp.valeur_politique(yt, tt, pol, valeur=VALEUR, cout=COUT, e=E)['gain_100000'])
    sens[nom] = vals
sens = pd.DataFrame(sens, index=np.round(parts, 2))
sens.to_csv(OUT / 'sensibilite_part_ciblee.csv')
fig, ax = plt.subplots()
for nom in sens:
    ax.plot(sens.index * 100, sens[nom], marker='o', ms=3, color=COULEURS[nom], label=nom)
ax.axhline(0, color=GRIS, lw=.8)
ax.set(xlabel='Part des clients ciblés (%)', ylabel='Gain pour 100 000 clients ($)',
       title='Gain selon la part ciblée (test)')
ax.legend(fontsize=8); fig.tight_layout(); fig.savefig(OUT / 'sensibilite.png', dpi=150); plt.show()
print('Part ciblée maximisant le gain :', {k: float(sens[k].idxmax()) for k in sens})''')

code('''resultats = {
    'effet_moyen_test': ate_test,
    'uplift_moyen_predit': U.mean().to_dict(),
    'spearman': U.corr('spearman').round(3).to_dict(),
    'uplift_observe_womens': {str(k): v for k, v in obs_w.items()},
    'qini_validation': qini_val.to_dict(),
    'apprenant_retenu': meilleur,
    'qini_test': tab_qini.drop(columns='Qini validation').to_dict(orient='index'),
    'politiques': tab_pol.to_dict(orient='index'),
}
Path('docs').mkdir(exist_ok=True)
Path('docs/r4_resultats.json').write_text(json.dumps(resultats, ensure_ascii=False, indent=2, default=float), encoding='utf-8')
print('Résultats R4 enregistrés dans docs/r4_resultats.json et results/R4/.')''')

md('''### Q9 — Réponse

**Quel classement ?** Aucun ne se détache. Sur le test, les apprenants battent la règle métier (Qini ×100 de 0,72 à 0,78 contre 0,58), mais aucun écart n'est significatif (IC bootstrap de l'écart contenant 0) et, sur dix autres découpages 70/30, l'apprenant retenu en validation puis évalué une seule fois sur le test ne bat la règle que 2 fois sur 10. Sur la validation interne, la règle est en tête. Entre apprenants, la validation retient le S-learner, mais son biais vers zéro le rend peu fiable pour fixer un seuil. Je recommande donc de **classer par la règle métier** pour décider aujourd'hui, et de garder le **X-learner** (ou le DR-learner) comme challenger : leurs prédictions sont les moins bruitées, non rétrécies, et presque identiques sur la décision.

**Le ML causal bat-il la règle métier ?** Pas de façon démontrée. En valeur économique, les politiques « τ̂·0,60 > 0,02 » ciblent 54 à 64 % des clients, presque exactement les acheteurs d'articles femmes (accord de 85 à 99,7 % avec la règle « womens = 1 »). Elles rapportent 760 à 970 $ pour 100 000 clients, contre 940 $ [360 ; 1 520] pour la règle. Le T-learner est le moins stable : il cible le plus de clients (64 %) et rapporte le moins (760 $) ; selon la graine du régresseur, il cible 57 à 62 % des clients pour 790 à 1 020 $. Tout le signal exploitable passe par une variable que le métier connaissait déjà ; le ML causal la confirme et la chiffre plus qu'il ne la dépasse.

**Politique recommandée.** Envoyer l'e-mail Femmes aux seuls clients ayant acheté des articles femmes l'an passé (≈ 55 % de la base). Par rapport à « envoyer à tous », on gagne ≈ 755 $ pour 100 000 clients [290 ; 1 220] (comparaison appariée) ; « envoyer à tous » ne rapporte que 180 $ [−560 ; 930], non distinguable de zéro, avec presque deux fois plus d'e-mails et donc de risque de désabonnement. La courbe de sensibilité confirme que le gain est maximal autour de 50 à 55 % de clients ciblés. Ces montants sont faibles ; l'enjeu principal est d'éviter d'importuner 45 % des clients pour rien.

**Comment valider avant de généraliser.** (1) Un nouveau test randomisé prospectif à trois bras : politique ciblée, envoi à tous et témoin sans e-mail, avec un effectif calculé pour détecter ≈ 750 $ / 100 000 clients. On peut y ajouter un bras « X-learner » pour trancher entre règle et modèle. (2) Mesurer la valeur réelle (`spend`, marge, désabonnements) plutôt qu'une marge supposée de 0,60 $ par visite. (3) Vérifier la stabilité dans le temps : clients et saisonnalité de 2008. (4) Conserver un petit groupe témoin permanent pour suivre la dérive.

**Limites.** Un seul découpage 70/30 pour les chiffres présentés (la décision est vérifiée sur dix autres découpages, `scripts/r4_stabilite.py`) et un seul essai de 2008 ; arrêt précoce aléatoire du gradient boosting, qui fait varier les prédictions selon la graine ; résultat `visit` et marge par visite supposée ; coût de désabonnement forfaitaire ; IC des politiques non corrigés pour multiplicité (sept politiques comparées).''')

nb = nbf.v4.new_notebook(cells=cells, metadata={'kernelspec': {'name': 'python3', 'display_name': 'Python 3', 'language': 'python'}})
path = root / 'r4_uplift_evaluation.ipynb'
nbf.write(nb, path)
km = KernelManager(kernel_name='python3'); km.kernel_spec.argv[0] = sys.executable
client = NotebookClient(nb, km=km, timeout=600, resources={'metadata': {'path': str(root)}})
client.execute(); nbf.write(nb, path)
print('Notebook exécuté :', path)

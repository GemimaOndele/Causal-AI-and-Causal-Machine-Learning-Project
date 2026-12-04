"""Notebook R1 exécuté sur les données NSW/CPS auditées ; aucune ligne brute affichée."""
from pathlib import Path
import os, sys
import nbformat as nbf
from nbclient import NotebookClient
from jupyter_client import KernelManager

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'results'/'R1'
OUT.mkdir(parents=True,exist_ok=True)
os.chdir(ROOT)
def md(s): return nbf.v4.new_markdown_cell(s)
def code(s): return nbf.v4.new_code_cell(s)
cells=[
md("""# R1 — Identification causale : NSW / CPS
Contribution de Gémima ONDELE POUROU — ECE Paris, MSc2 IA.
Étapes 0 à 3, questions Q1–Q3. Dernière séance : 16 décembre 2026.
Notebook original, à rapprocher du notebook pédagogique si celui-ci est récupéré.
Sources auditées : Rdatasets / causaldata, versions NSW et CPS ; fichier d'audit et empreintes SHA-256 dans le dépôt. Dollars constants de 1982."""),
code("""from pathlib import Path
import pandas as pd
import projet_causal as cp
from scripts.r1_diagnostics import produire_diagnostics, chemins_backdoor
from IPython.display import display, Image
nsw, obs = cp.charger_lalonde()
assert len(nsw)==445 and int(nsw.treat.sum())==185 and len(obs)==16177
display(pd.DataFrame({'jeu':['NSW','NSW/CPS'],'n':[len(nsw),len(obs)],'traites':[int(nsw.treat.sum()),int(obs.treat.sum())]}))
resume=produire_diagnostics(nsw,obs)
"""),
md("""## Étape 1 — Référence expérimentale et Q1
La différence des moyennes identifie l'effet moyen de l'affectation dans la population expérimentale éligible sous randomisation, cohérence et absence d'interférence. Si affectation et traitement reçu coïncident, elle estime l'ATE du programme. Sous affectation indépendante des résultats potentiels, ATT et ATE coïncident en espérance dans cette population. L'ajustement prétraitement vise la précision et la correction des déséquilibres aléatoires. Ici, l'erreur standard ajustée est légèrement plus grande : aucune garantie d'amélioration de précision. La référence reste une estimation incertaine et ne se généralise pas automatiquement."""),
code("""display(pd.DataFrame([resume['reference'],resume['ajustee']],index=['Welch NSW','OLS HC3 NSW']))
display(pd.read_csv('results/R1/moyennes_nsw.csv',index_col=0))
"""),
md("""## Étape 2 — Biais de sélection et Q2
Les bénéficiaires étaient en difficulté avant le programme ; les témoins CPS constituent une population différente. Le contraste brut est égal à ATT + E[Y(0) | T=1] − E[Y(0) | T=0]. La référence randomisée fournit une approximation de l'ATT de ces bénéficiaires : l'écart de −10 291,86 $ est donc un diagnostic du biais, avec l'incertitude et l'hypothèse de comparabilité correspondantes. Les SMD sont des diagnostics de déséquilibre et non une preuve d'identification."""),
code("""display(pd.DataFrame([resume['naif']],index=['Contraste brut NSW/CPS']))
print('Biais approximatif :',round(resume['biais_approx'],2),'$')
display(pd.read_csv('results/R1/moyennes_nsw_cps.csv',index_col=0))
display(pd.read_csv('results/R1/smd_nsw_cps.csv',index_col=0))
for name in ['histogrammes_re75_re78.png','smd_avant.png','comparaison_estimations.png']:
    display(Image(filename='results/R1/'+name))
"""),
md("""## Étape 3 — Graphe et identification, Q3
D : démographie ; R74/R75 : revenus antérieurs ; M : motivation/capacités non observées ; T : programme ; Y : revenu postérieur. Le DAG comporte 26 chemins backdoor simples. Le contrôle de D, R74 et R75 bloque les chemins passant par ces variables en tant que non-collisionneurs ; le chemin T ← M → Y reste ouvert. Aucun ensemble seulement observé n'identifie donc l'effet dans le DAG proposé. Pour l'ATT, on pose l'hypothèse supplémentaire d'indépendance de Y(0) et T conditionnellement aux covariables observées, ainsi que cohérence et recouvrement. re78 est le résultat et non une covariable ; les variables post-traitement peuvent être médiatrices ou collisionneuses. re75 précède T, et l'omettre laisse ouvert le chemin de confusion T ← R75 → Y. Les indicateurs de revenus nuls sont des fonctions des revenus antérieurs."""),
code("""paths=chemins_backdoor()
display(paths)
assert len(paths)==26 and int(paths.ouvert_sans_controle.sum())==16 and int(paths.ouvert_apres.sum())==1
display(Image(filename='results/R1/dag_nsw.png'))
"""),
md("""## Transmission et limites
La référence de comparaison R2 est +1 794,34 $ (IC 95 % [474,01 ; 3 114,67]). L'ajustement observationnel, le recouvrement, les quatre ATT et le placebo restent de la responsabilité R2. Les données originales du professeur et ses tests n'ont pas été obtenus ; ce notebook n'établit pas la compatibilité avec eux. Les fichiers publiés sont des résultats agrégés, non les CSV bruts."""),
]
nb=nbf.v4.new_notebook(cells=cells,metadata={'kernelspec':{'name':'python3','display_name':'Python 3','language':'python'}})
km=KernelManager(kernel_name='python3');km.kernel_spec.argv[0]=sys.executable
NotebookClient(nb,km=km,timeout=180,resources={'metadata':{'path':str(ROOT)}}).execute()
nbf.write(nb,OUT/'R1_identification_execute.ipynb')
print('Notebook R1 exécuté :',OUT/'R1_identification_execute.ipynb')

"""Créer et exécuter un notebook de démarrage original, sans copier les PDF."""
from pathlib import Path
import os
import sys
import nbformat as nbf
from nbclient import NotebookClient
from jupyter_client import KernelManager

root=Path(__file__).resolve().parents[1]
os.chdir(root)
cells=[]
def md(s):cells.append(nbf.v4.new_markdown_cell(s))
def code(s):cells.append(nbf.v4.new_code_cell(s))
md('''# Former, puis cibler — démarrage scientifique

Équipe : Gémima ONDELE POUROU, Yaye Aminata DIAGNE, Elias CREMINTER, Omar KRARTI.

Ce notebook original constitue une première exécution reproductible. Il ne remplace pas le notebook pédagogique absent du kit disponible. Les estimations initiales sont calculées sur les versions publiques auditées ; R1 couvre les étapes 0 à 3 ; les étapes 4 à 6 et 8 à 9 restent à intégrer et à relire collectivement avant la remise.

Les CSV et les cinq PDF restent locaux. Voir `docs/audit_donnees.json` pour les sources et empreintes des CSV.''')
code('''import os
os.environ['OMP_NUM_THREADS']='2'
import json
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import projet_causal as cp
plt.rcParams.update({'figure.figsize':(8,4),'axes.spines.top':False,'axes.spines.right':False})
nsw, obs = cp.charger_lalonde()
hill = cp.charger_hillstrom()
print('NSW :', nsw.shape, '| traités :', int(nsw.treat.sum()))
print('Observationnel :',obs.shape, '| Hillstrom :',hill.shape)
assert len(obs)==16177
assert not any(d.isna().any().any() for d in [nsw,obs,hill])
display(pd.DataFrame({'jeu':['NSW','Observationnel','Hillstrom'],'lignes':[len(nsw),len(obs),len(hill)]}))''')
md('''## 1. Référence expérimentale NSW — R1

L'estimand de référence est l'effet moyen de l'affectation au programme dans la population expérimentale étudiée, sous randomisation, cohérence et absence d'interférence. Son extrapolation à la population générale n'est pas automatique. La différence observée entre bras estime cet effet avec une incertitude d'échantillonnage ; elle n'est pas une valeur vraie connue exactement.''')
code('''ref=cp.difference_moyennes(nsw.re78,nsw.treat)
ref_reg=cp.regression_ajustee(nsw,'re78 ~ treat + '+' + '.join(cp.COVARIABLES))
display(pd.DataFrame([ref,ref_reg],index=['Différence / Welch','Régression ajustée / HC3']))
equilibre=pd.DataFrame({'NSW':[cp.smd(nsw[c],nsw.treat) for c in cp.COVARIABLES], 'NSW traités / CPS':[cp.smd(obs[c],obs.treat) for c in cp.COVARIABLES]},index=cp.COVARIABLES)
display(equilibre.round(3))''')
md('''### Q1 — éléments pour la rédaction collective

La randomisation identifie l'ATE dans la population expérimentale éligible. L'ATT de cette même population coïncide avec l'ATE en espérance sous affectation indépendante des résultats potentiels. L'ajustement prétraitement vise surtout à améliorer la précision et à absorber les déséquilibres dus au hasard. Il peut aussi déplacer l'estimation ponctuelle dans cet échantillon fini : il faut commenter les chiffres calculés plutôt que présupposer l'absence de changement.''')
md('## 2. Comparaison naïve et biais de sélection — R1')
code('''naif=cp.difference_moyennes(obs.re78,obs.treat)
display(pd.DataFrame([naif],index=['Comparaison naïve NSW/CPS']))
biais=naif['effet']-ref['effet']
print(f'Écart naïf moins référence expérimentale : {biais:,.2f} dollars de 1982')
fig,axes=plt.subplots(1,2,figsize=(11,4))
for ax,col in zip(axes,['re75','re78']):
    bins=np.histogram_bin_edges(obs[col],bins=35)
    for arm,label,color in [(0,'CPS','#E07B1A'),(1,'NSW traités','#2563A8')]:
        ax.hist(obs.loc[obs.treat==arm,col],bins=bins,density=True,alpha=.5,label=label,color=color)
    ax.set(title=col,xlabel='Dollars de 1982',ylabel='Densité');ax.legend()
fig.tight_layout();plt.show()''')
md('''### Q2 — décomposition

Comparaison naïve = ATT + {E[Y(0) | T=1] − E[Y(0) | T=0]}. Les bénéficiaires NSW étaient en grande difficulté avant le programme ; les témoins CPS représentent un autre recrutement. Le contraste brut confond donc programme et sélection. L'écart entre contraste naïf et référence expérimentale fournit une approximation empirique du biais, avec l'incertitude et les hypothèses de comparabilité correspondantes.

## 3. Identification causale — Q3 (R1)

Le chemin T ← M → Y reste ouvert si M agit directement sur T et Y. Aucun ensemble observé ne suffit dans ce DAG. Ajuster sur D, R74, R75 sous l'hypothèse supplémentaire d'absence de confusion résiduelle pour Y(0), avec cohérence et recouvrement. Le résultat re78 et les variables post-traitement ne doivent pas être contrôlés pour l'effet total ; re75 est une cause prétraitement et doit rester dans l'ajustement. Voir `docs/r1_identification.md` pour les 26 chemins et les réponses complètes.''')
code('''from scripts.r1_diagnostics import produire_diagnostics, chemins_backdoor
from IPython.display import Image, display
resume_r1=produire_diagnostics(nsw,obs)
assert resume_r1['backdoor_residuels']==1
display(chemins_backdoor())
display(pd.read_csv('results/R1/moyennes_nsw_cps.csv',index_col=0))
display(Image(filename='results/R1/dag_nsw.png'))
display(Image(filename='results/R1/smd_avant.png'))''')
md('''## 4 à 6. Recouvrement, ATT, placebo — à intégrer

R2 : confronter `matrice_ps` à la version originale du professeur, puis produire diagnostics de recouvrement, SMD, ESS et love plot. Comparer les quatre ATT et leurs IC bootstrap sur 200 réplications. Le pipeline réestime la propension et le support à chaque appel. Pour le placebo re75, exclure re75 et u75 de l'ajustement. Les fonctions sont disponibles dans `projet_causal.py` ; les résultats et réponses Q4–Q6 restent à établir.''')
md('## 7. A/B test Hillstrom et CUPED — résultats initiaux R3')
code('''srm=cp.test_srm(hill)
print('SRM :',srm)
ab=[];cup=[]
for arm in ['Mens E-Mail','Womens E-Mail']:
    d=hill[hill.segment.isin([arm,'No E-Mail'])].copy()
    t=(d.segment==arm).astype(int).to_numpy()
    for outcome in ['visit','conversion','spend']:
        ab.append({'bras':arm,'resultat':outcome,**cp.difference_moyennes(d[outcome],t)})
    for outcome in ['visit','spend']:
        cup.append({'bras':arm,'resultat':outcome,**cp.cuped(d[outcome],t,d.history)})
ab=pd.DataFrame(ab);cup=pd.DataFrame(cup)
display(ab);display(cup)
fig,ax=plt.subplots()
d=ab[ab.resultat=='visit']
ax.errorbar(d.effet*100,np.arange(len(d)),xerr=[(d.effet-d.ic_bas)*100,(d.ic_haut-d.effet)*100],fmt='o',capsize=4)
ax.set_yticks(np.arange(len(d)),d.bras);ax.axvline(0,color='gray',linestyle='--')
ax.set(xlabel='Effet sur visit (points de pourcentage)',title='Hillstrom : e-mail vs aucun — IC 95 % non corrigés pour multiplicité')
fig.tight_layout();plt.show()''')
md('''### Q7 — interprétation à finaliser

Le SRM teste la compatibilité des effectifs avec la répartition prévue à un tiers par bras. Une grande p-valeur ne prouve pas à elle seule une randomisation sans défaut. Comparer chaque indicateur séparément, leurs IC et les tailles d'effet. Les six comparaisons présentées sont exploratoires et leurs IC ne sont pas corrigés pour multiplicité. La réduction de variance CUPED dépend du lien entre `history` et le résultat ; elle ne doit pas être présupposée.

## 8 à 9. Uplift et décision — à intégrer R3/R4

Utiliser un split commun 70/30, femmes vs aucun e-mail et `visit`, avec propension connue 0,5. Les fonctions S/T/X/DR sont disponibles. Le pseudo-résultat DR est calculé avec validation croisée à deux plis. Évaluer Qini, calibration et politiques sur le test. La convention Qini choisie est le gain Horvitz–Thompson divisé par N ; sa compatibilité avec le test original reste à vérifier.

Éviter de sélectionner le meilleur modèle et de présenter sa performance sur le même test comme une validation indépendante : réserver une validation supplémentaire ou signaler ce biais de sélection. Comparer tous, personne, règle métier et politiques à seuil 0,02 / 0,60. Les réponses Q8–Q9 et la recommandation finale attendent ces résultats.''')
code('''premiers={'reference_nsw':ref,'reference_ajustee':ref_reg,'naif':naif,'ecart_naif_reference':biais,'srm':srm,'ab':ab.to_dict(orient='records'),'cuped':cup.to_dict(orient='records')}
Path('docs').mkdir(exist_ok=True)
Path('docs/premiers_resultats.json').write_text(json.dumps(premiers,ensure_ascii=False,indent=2),encoding='utf-8')
print('Premiers résultats enregistrés ; analyses restantes signalées dans le notebook.')''')
md('''## Contrôle avant remise

Le livrable final doit comporter les étapes 0–9 exécutées, Q1–Q9 rédigées, le code validé et les graphiques interprétés. Ajouter la synthèse obligatoire d'une page avec chiffres et IC, limites et deux recommandations. Préparer cinq minutes d'oral avec trois diapositives maximum. Le rapport détaillé souhaité par l'équipe est complémentaire. Aucun test original du professeur n'a été exécuté, car ce fichier est absent du kit local.''')
nb=nbf.v4.new_notebook(cells=cells,metadata={'kernelspec':{'name':'python3','display_name':'Python 3','language':'python'}})
path=root/'demarrage_projet.ipynb';nbf.write(nb,path)
km=KernelManager(kernel_name='python3');km.kernel_spec.argv[0]=sys.executable
client=NotebookClient(nb,km=km,timeout=180,resources={'metadata':{'path':str(root)}})
client.execute();nbf.write(nb,path)
print('Notebook exécuté :',path)

"""Diagnostics R1 reproductibles à partir des CSV locaux audités.
Exécution : python scripts/r1_diagnostics.py (depuis la racine).
Les données brutes ne sont jamais publiées par ce script.
"""
from pathlib import Path
import sys
import json
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import projet_causal as cp
OUT=ROOT/'results'/'R1'
EDGES = [('D','R74'),('D','R75'),('R74','R75'),('D','T'),('R75','T'),('R74','T'),('D','Y'),('R75','Y'),('R74','Y'),('T','Y'),('M','T'),('M','Y'),('M','R75')]

def chemins_backdoor(edges=EDGES, traitement='T', resultat='Y', ajustes=('D','R74','R75')):
    """Chemins simples et d-connexion conditionnelle, descendants des colliders inclus."""
    arrows=set(edges); nodes=sorted({n for e in arrows for n in e}); z=set(ajustes)
    def descendants(node):
        seen=set(); stack=[node]
        while stack:
            a=stack.pop()
            for u,v in arrows:
                if u==a and v not in seen: seen.add(v); stack.append(v)
        return seen
    def ouvert(path, controls):
        for a,b,c in zip(path,path[1:],path[2:]):
            collider=(a,b) in arrows and (c,b) in arrows
            if collider and not ({b}|descendants(b)) & controls: return False
            if not collider and b in controls: return False
        return True
    rows=[]
    def visit(path):
        a=path[-1]
        if a==resultat:
            if len(path)>1 and (path[1],traitement) in arrows:
                label=''.join(u+(' → ' if (u,v) in arrows else ' ← ') for u,v in zip(path,path[1:]))+resultat
                rows.append({'chemin':label,'ouvert_sans_controle':ouvert(path,set()),'ouvert_apres':ouvert(path,z)})
            return
        for b in nodes:
            if b not in path and ((a,b) in arrows or (b,a) in arrows): visit(path+[b])
    visit([traitement]); return pd.DataFrame(rows)

def produire_diagnostics(nsw,obs,out=OUT):
    out=Path(out);out.mkdir(parents=True,exist_ok=True)
    paths=chemins_backdoor(); paths.to_csv(out/'chemins_backdoor.csv',index=False)
    cov=cp.COVARIABLES
    for name,df in [('nsw',nsw),('nsw_cps',obs)]:
        df.groupby('treat')[cov+['re78']].mean().T.to_csv(out/f'moyennes_{name}.csv')
    smd=pd.DataFrame({'NSW':[cp.smd(nsw[c],nsw.treat) for c in cov],
                      'NSW_CPS':[cp.smd(obs[c],obs.treat) for c in cov]},index=cov)
    smd.to_csv(out/'smd_nsw_cps.csv')
    estimates=[cp.difference_moyennes(nsw.re78,nsw.treat),
               cp.regression_ajustee(nsw,'re78 ~ treat + '+' + '.join(cov)),
               cp.difference_moyennes(obs.re78,obs.treat)]
    table=pd.DataFrame(estimates,index=['Welch NSW','OLS HC3 NSW','Contraste brut NSW/CPS'])
    table.to_csv(out/'estimations_nsw.csv')
    fig,ax=plt.subplots(figsize=(8,3.8))
    for j,(label,row) in enumerate(table.iterrows()):
        ax.errorbar(row.effet,j,xerr=[[row.effet-row.ic_bas],[row.ic_haut-row.effet]],fmt='o',capsize=4)
    ax.axvline(0,color='gray',linestyle='--');ax.set_yticks(range(len(table)),table.index);ax.invert_yaxis()
    ax.set_xlabel('Effet estimé et IC 95 % — dollars de 1982');fig.tight_layout()
    fig.savefig(out/'comparaison_estimations.png',dpi=180);plt.close(fig)
    resume={'reference':estimates[0],'ajustee':estimates[1],'naif':estimates[2],
            'biais_approx':estimates[2]['effet']-estimates[0]['effet'],
            'backdoor_total':len(paths),'backdoor_ouverts':int(paths.ouvert_sans_controle.sum()),
            'backdoor_residuels':int(paths.ouvert_apres.sum())}
    (out/'resume_r1.json').write_text(json.dumps(resume,ensure_ascii=False,indent=2),encoding='utf-8')
    fig,axes=plt.subplots(1,2,figsize=(11,4))
    for ax,col in zip(axes,['re75','re78']):
        bins=np.histogram_bin_edges(obs[col],bins=35)
        for arm,label,color in [(0,'CPS','#E07B1A'),(1,'NSW traités','#2563A8')]:
            ax.hist(obs.loc[obs.treat==arm,col],bins=bins,density=True,alpha=.5,label=label,color=color)
        ax.set(title=col,xlabel='Dollars de 1982',ylabel='Densité');ax.legend()
    fig.tight_layout();fig.savefig(out/'histogrammes_re75_re78.png',dpi=180);plt.close(fig)
    fig,ax=plt.subplots(figsize=(7,4.5))
    y=np.arange(len(cov))
    ax.axvline(.1,ls='--',color='gray')
    for col in smd: ax.scatter(smd[col].abs(),y,label=col)
    ax.set_yticks(y,cov);ax.invert_yaxis();ax.set_xlabel('|SMD|');ax.legend()
    fig.tight_layout();fig.savefig(out/'smd_avant.png',dpi=180);plt.close(fig)
    pos={'D':(0,1.8),'M':(2.4,2.7),'R74':(1.0,1.0),'R75':(2.2,1.0),'T':(3.2,1.8),'Y':(4.5,1.0)}
    edges=EDGES
    fig,ax=plt.subplots(figsize=(9,4.3))
    for a,b in edges:
        c='#2E8B57' if (a,b)==('T','Y') else ('#7B3FA0' if a=='M' else '#2563A8')
        ax.add_patch(FancyArrowPatch(pos[a],pos[b],arrowstyle='-|>',mutation_scale=14,color=c,lw=1.5,shrinkA=17,shrinkB=17,linestyle='--' if a=='M' else '-'))
    for n,(x,y) in pos.items():
        ax.text(x,y,n,ha='center',va='center',bbox=dict(boxstyle='round',fc='white',ec='#7B3FA0' if n=='M' else 'black'))
    ax.set(xlim=(-.5,5),ylim=(.6,3),title='DAG NSW — hypothèses causales');ax.axis('off')
    fig.tight_layout();fig.savefig(out/'dag_nsw.png',dpi=180);plt.close(fig)
    return resume

def main():
    nsw,obs=cp.charger_lalonde()
    print(produire_diagnostics(nsw,obs)); print('Diagnostics R1 exportés dans',OUT)
if __name__=='__main__': main()

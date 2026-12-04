"""Diagnostics R1 reproductibles à partir des CSV locaux audités.
Exécution : python scripts/r1_diagnostics.py (depuis la racine).
Les données brutes ne sont jamais publiées par ce script.
"""
from pathlib import Path
import sys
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
OUT.mkdir(parents=True,exist_ok=True)
def main():
    nsw,obs=cp.charger_lalonde()
    cov=cp.COVARIABLES
    for name,df in [('nsw',nsw),('nsw_cps',obs)]:
        df.groupby('treat')[cov+['re78']].mean().T.to_csv(OUT/f'moyennes_{name}.csv')
    smd=pd.DataFrame({'NSW':[cp.smd(nsw[c],nsw.treat) for c in cov],
                      'NSW_CPS':[cp.smd(obs[c],obs.treat) for c in cov]},index=cov)
    smd.to_csv(OUT/'smd_nsw_cps.csv')
    estimates=[cp.difference_moyennes(nsw.re78,nsw.treat),
               cp.regression_ajustee(nsw,'re78 ~ treat + '+' + '.join(cov)),
               cp.difference_moyennes(obs.re78,obs.treat)]
    pd.DataFrame(estimates,index=['Welch NSW','OLS HC3 NSW','Contraste brut NSW/CPS']).to_csv(OUT/'estimations_nsw.csv')
    fig,axes=plt.subplots(1,2,figsize=(11,4))
    for ax,col in zip(axes,['re75','re78']):
        bins=np.histogram_bin_edges(obs[col],bins=35)
        for arm,label,color in [(0,'CPS','#E07B1A'),(1,'NSW traités','#2563A8')]:
            ax.hist(obs.loc[obs.treat==arm,col],bins=bins,density=True,alpha=.5,label=label,color=color)
        ax.set(title=col,xlabel='Dollars de 1982',ylabel='Densité');ax.legend()
    fig.tight_layout();fig.savefig(OUT/'histogrammes_re75_re78.png',dpi=180);plt.close(fig)
    fig,ax=plt.subplots(figsize=(7,4.5))
    y=np.arange(len(cov))
    ax.axvline(.1,ls='--',color='gray')
    for col in smd: ax.scatter(smd[col].abs(),y,label=col)
    ax.set_yticks(y,cov);ax.invert_yaxis();ax.set_xlabel('|SMD|');ax.legend()
    fig.tight_layout();fig.savefig(OUT/'smd_avant.png',dpi=180);plt.close(fig)
    pos={'D':(0,1.8),'M':(2.4,2.7),'R74':(1.0,1.0),'R75':(2.2,1.0),'T':(3.2,1.8),'Y':(4.5,1.0)}
    edges=[('D','R74'),('D','R75'),('R74','R75'),('D','T'),('R75','T'),('R74','T'),('D','Y'),('R75','Y'),('R74','Y'),('T','Y'),('M','T'),('M','Y'),('M','R75')]
    fig,ax=plt.subplots(figsize=(9,4.3))
    for a,b in edges:
        c='#2E8B57' if (a,b)==('T','Y') else ('#7B3FA0' if a=='M' else '#2563A8')
        ax.add_patch(FancyArrowPatch(pos[a],pos[b],arrowstyle='-|>',mutation_scale=14,color=c,lw=1.5,shrinkA=17,shrinkB=17,linestyle='--' if a=='M' else '-'))
    for n,(x,y) in pos.items():
        ax.text(x,y,n,ha='center',va='center',bbox=dict(boxstyle='round',fc='white',ec='#7B3FA0' if n=='M' else 'black'))
    ax.set(xlim=(-.5,5),ylim=(.6,3),title='DAG NSW — hypothèses causales');ax.axis('off')
    fig.tight_layout();fig.savefig(OUT/'dag_nsw.png',dpi=180);plt.close(fig)
    print('Diagnostics R1 exportés dans',OUT)
if __name__=='__main__': main()

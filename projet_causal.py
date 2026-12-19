"""Estimateurs développés pour l'équipe à partir de l'énoncé PDF.

Ce fichier est une reconstruction indépendante : le squelette et les tests
originaux du professeur ne sont pas disponibles. Compatibilité à confirmer.
"""
from pathlib import Path
import numpy as np
import pandas as pd
from scipy import stats
from scipy.special import expit, logit
from sklearn.ensemble import HistGradientBoostingClassifier, HistGradientBoostingRegressor
from sklearn.linear_model import LogisticRegression, LinearRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split, StratifiedKFold
from sklearn.neighbors import NearestNeighbors
import statsmodels.formula.api as smf

DATA = Path(__file__).resolve().parent / 'donnees'
COVARIABLES = ['age','educ','black','hisp','marr','nodegree','re74','re75','u74','u75']

def _binaire(t):
    t=np.asarray(t)
    if not np.isin(t,[0,1]).all() or len(np.unique(t))!=2:
        raise ValueError('Le traitement doit contenir les deux bras 0 et 1.')
    return t.astype(int)

def _score(e,n):
    e=np.asarray(e,dtype=float)
    if e.shape!=(n,) or not np.isfinite(e).all() or ((e<=0)|(e>=1)).any():
        raise ValueError('Propensions finies strictement entre 0 et 1 requises.')
    return e

def charger_lalonde(dossier=DATA):
    def lire(name):
        df=pd.read_csv(Path(dossier)/name).drop(columns=['rownames','data_id'],errors='ignore')
        required=['treat','age','educ','black','hisp','marr','nodegree','re74','re75','re78']
        if not set(required)<=set(df): raise ValueError('Colonnes LaLonde manquantes.')
        if df[required].isna().any().any(): raise ValueError('Données LaLonde manquantes.')
        for year in ['74','75']: df['u'+year]=(df['re'+year]==0).astype(int)
        return df
    nsw=lire('nsw_experimental.csv');cps=lire('cps_controles.csv')
    if len(nsw)!=445 or int(nsw.treat.sum())!=185 or len(cps)!=15992 or cps.treat.any():
        raise ValueError('Effectifs ou traitements NSW/CPS inattendus.')
    return nsw,pd.concat([nsw[nsw.treat==1],cps],ignore_index=True)

def charger_hillstrom(dossier=DATA):
    df=pd.read_csv(Path(dossier)/'hillstrom.csv')
    required=['recency','history','mens','womens','zip_code','newbie','channel','segment','visit','conversion','spend']
    if not set(required)<=set(df) or len(df)!=64000: raise ValueError('Schéma Hillstrom inattendu.')
    if df[required].isna().any().any(): raise ValueError('Valeurs manquantes Hillstrom.')
    if set(df.segment)!= {'Mens E-Mail','Womens E-Mail','No E-Mail'}: raise ValueError('Bras inconnus.')
    return df

def difference_moyennes(y,t):
    """Différence traité-témoin et IC de Welch à 95 %."""
    y=np.asarray(y,dtype=float);t=_binaire(t)
    a,b=y[t==1],y[t==0]
    if min(len(a),len(b))<2 or not np.isfinite(y).all(): raise ValueError('Au moins deux observations finies par bras.')
    v1,v0=a.var(ddof=1)/len(a),b.var(ddof=1)/len(b)
    se=np.sqrt(v1+v0);delta=a.mean()-b.mean()
    df=(v1+v0)**2/(v1*v1/(len(a)-1)+v0*v0/(len(b)-1)) if se else np.inf
    radius=stats.t.ppf(.975,df)*se
    return {'effet':float(delta),'ic_bas':float(delta-radius),'ic_haut':float(delta+radius),'se':float(se),'ddl':float(df),'n1':len(a),'n0':len(b)}

def regression_ajustee(df,formule):
    fit=smf.ols(formule,data=df).fit(cov_type='HC3')
    lo,hi=fit.conf_int().loc['treat']
    return {'effet':float(fit.params['treat']),'ic_bas':float(lo),'ic_haut':float(hi),'se':float(fit.bse['treat'])}

def smd(x,t,poids=None):
    """SMD avec dénominateur non pondéré fixe pour comparer avant/après."""
    x=np.asarray(x,float);t=_binaire(t);w=np.ones(len(t)) if poids is None else np.asarray(poids,float)
    if w.shape!=t.shape or (w<0).any() or not np.isfinite(w).all(): raise ValueError('Poids invalides.')
    a,b=x[t==1],x[t==0];wa,wb=w[t==1],w[t==0]
    if min(wa.sum(),wb.sum())<=0: raise ValueError('Poids total nul dans un bras.')
    den=np.sqrt((a.var(ddof=1)+b.var(ddof=1))/2)
    num=np.average(a,weights=wa)-np.average(b,weights=wb)
    return float(num/den) if den else (0. if num==0 else np.copysign(np.inf,num))

def taille_effective(poids):
    w=np.asarray(poids,float)
    if not np.isfinite(w).all() or (w<0).any() or not np.any(w>0): raise ValueError('Poids invalides.')
    return float(w.sum()**2/np.dot(w,w))

def matrice_ps(df,placebo=False):
    """Spécification reconstruite ; à comparer à matrice_ps originale."""
    cols=[c for c in COVARIABLES if not (placebo and c in ['re75','u75'])]
    x=df[cols].astype(float).copy()
    for c in ['re74','re75']:
        if c in x: x[c]=x[c]/10000
    for c in ['age','educ','re74','re75']:
        if c in x: x[c+'_carre']=x[c]**2
    return x

def score_propension(df,modele='logit',placebo=False,seed=42):
    x=matrice_ps(df,placebo);t=_binaire(df.treat)
    if modele=='logit': model=make_pipeline(StandardScaler(),LogisticRegression(C=1e6,max_iter=2000,random_state=seed))
    elif modele in ['gbm','boosting']: model=HistGradientBoostingClassifier(max_iter=100,max_leaf_nodes=7,min_samples_leaf=40,l2_regularization=1,random_state=seed)
    else: raise ValueError('Choisir logit ou gbm.')
    return np.clip(model.fit(x,t).predict_proba(x)[:,1],1e-6,1-1e-6)

def restreindre_support(df,ps):
    t=_binaire(df.treat);e=_score(ps,len(df))
    keep=(t==1)|((e>=e[t==1].min())&(e<=e[t==1].max()))
    return df.loc[keep].reset_index(drop=True),e[keep]

def poids_att(t,ps):
    t=_binaire(t);e=_score(ps,len(t))
    w=np.where(t==1,1,e/(1-e))
    w[t==0]*=(t==1).sum()/w[t==0].sum()
    return w

def _m0(df,resultat='re78',placebo=False):
    x=matrice_ps(df,placebo);t=_binaire(df.treat)
    return LinearRegression().fit(x[t==0],df.loc[t==0,resultat]).predict(x)

def att_regression(df,resultat='re78',placebo=False):
    t=_binaire(df.treat);m=_m0(df,resultat,placebo)
    return float(np.mean(df.loc[t==1,resultat]-m[t==1]))

def att_ipw(df,ps,resultat='re78'):
    t=_binaire(df.treat);w=poids_att(t,ps);y=np.asarray(df[resultat])
    return float(y[t==1].mean()-np.average(y[t==0],weights=w[t==0]))

def att_appariement(df,ps,resultat='re78'):
    t=_binaire(df.treat);e=_score(ps,len(df));y=np.asarray(df[resultat])
    idx=NearestNeighbors(n_neighbors=1).fit(logit(e[t==0]).reshape(-1,1)).kneighbors(logit(e[t==1]).reshape(-1,1),return_distance=False).ravel()
    return float(np.mean(y[t==1]-y[t==0][idx]))

def att_aipw(df,ps,resultat='re78',placebo=False):
    t=_binaire(df.treat);e=_score(ps,len(df));y=np.asarray(df[resultat]);m=_m0(df,resultat,placebo)
    return float(np.sum(t*(y-m)-(1-t)*e/(1-e)*(y-m))/t.sum())

def pipeline_att(df,methode='aipw',modele='logit',resultat='re78',placebo=False):
    # Réestimation de la propension et nouvelle restriction à chaque appel/bootstrap.
    ps=score_propension(df,modele,placebo)
    d,e=restreindre_support(df,ps)
    if methode=='regression': return att_regression(d,resultat,placebo)
    if methode=='ipw': return att_ipw(d,e,resultat)
    if methode=='appariement': return att_appariement(d,e,resultat)
    if methode=='aipw': return att_aipw(d,e,resultat,placebo)
    raise ValueError('Méthode ATT inconnue.')

def bootstrap(df,estimateur,n=200,seed=42):
    """Bootstrap stratifié par traitement, IC percentile ; échecs non masqués."""
    if n<2: raise ValueError('Au moins deux réplications.')
    rng=np.random.default_rng(seed);t=_binaire(df.treat)
    groups=[np.flatnonzero(t==v) for v in [0,1]]
    values=[]
    for _ in range(n):
        indices=np.concatenate([rng.choice(g,size=len(g),replace=True) for g in groups])
        values.append(estimateur(df.iloc[indices].reset_index(drop=True)))
    values=np.asarray(values)
    if not np.isfinite(values).all(): raise ValueError('Réplication non finie.')
    lo,hi=np.quantile(values,[.025,.975])
    return {'effet':float(estimateur(df)),'ic_bas':float(lo),'ic_haut':float(hi),'n_bootstrap':n,'se':float(values.std(ddof=1))}

def test_srm(hill):
    counts=hill.segment.value_counts().reindex(['Mens E-Mail','Womens E-Mail','No E-Mail'])
    result=stats.chisquare(counts.to_numpy())
    return {'chi2':float(result.statistic),'pvalue':float(result.pvalue),'effectifs':counts.to_dict()}

def cuped(y,t,x):
    y=np.asarray(y,float);x=np.asarray(x,float);t=_binaire(t)
    # Centrage dans chaque bras pour ne pas absorber l'effet du traitement.
    yc=y.copy();xc=x.copy()
    for arm in [0,1]:
        yc[t==arm]-=y[t==arm].mean();xc[t==arm]-=x[t==arm].mean()
    theta=float(np.dot(xc,yc)/np.dot(xc,xc)) if np.dot(xc,xc)>0 else 0.
    raw=difference_moyennes(y,t);adjusted=difference_moyennes(y-theta*(x-x.mean()),t)
    adjusted.update(theta=theta,reduction_variance=1-adjusted['se']**2/raw['se']**2 if raw['se'] else 0.)
    return adjusted

def preparer_uplift(hill,bras='femmes',resultat='visit',seed=42):
    arm={'femmes':'Womens E-Mail','hommes':'Mens E-Mail'}[bras]
    d=hill[hill.segment.isin([arm,'No E-Mail'])].reset_index(drop=True)
    t=(d.segment==arm).astype(int).to_numpy();y=d[resultat].to_numpy()
    x=pd.get_dummies(d[['recency','history','mens','womens','zip_code','newbie','channel']],drop_first=False,dtype=float)
    a,b=train_test_split(np.arange(len(d)),test_size=.3,random_state=seed,stratify=t)
    return x.iloc[a].reset_index(drop=True),x.iloc[b].reset_index(drop=True),t[a],t[b],y[a],y[b]

def _reg(seed=42):
    return HistGradientBoostingRegressor(max_iter=100,max_leaf_nodes=7,min_samples_leaf=80,l2_regularization=5,learning_rate=.05,random_state=seed)

def s_learner(x,t,y,xt):
    t=_binaire(t);x=np.asarray(x,float);xt=np.asarray(xt,float)
    model=_reg().fit(np.column_stack([x,t]),y)
    return model.predict(np.column_stack([xt,np.ones(len(xt))]))-model.predict(np.column_stack([xt,np.zeros(len(xt))]))

def t_learner(x,t,y,xt):
    t=_binaire(t);x=np.asarray(x,float);y=np.asarray(y)
    m0=_reg().fit(x[t==0],y[t==0]);m1=_reg().fit(x[t==1],y[t==1])
    return m1.predict(np.asarray(xt))-m0.predict(np.asarray(xt))

def x_learner(x,t,y,xt,e=.5):
    t=_binaire(t);x=np.asarray(x,float);y=np.asarray(y);xt=np.asarray(xt,float)
    if not 0<e<1: raise ValueError('Propension connue entre 0 et 1.')
    m0=_reg().fit(x[t==0],y[t==0]);m1=_reg().fit(x[t==1],y[t==1])
    tau1=_reg().fit(x[t==1],y[t==1]-m0.predict(x[t==1]))
    tau0=_reg().fit(x[t==0],m1.predict(x[t==0])-y[t==0])
    return e*tau0.predict(xt)+(1-e)*tau1.predict(xt)

def dr_learner(x,t,y,xt,e=.5,seed=42):
    t=_binaire(t);x=np.asarray(x,float);y=np.asarray(y);xt=np.asarray(xt,float)
    if not 0<e<1: raise ValueError('Propension connue entre 0 et 1.')
    phi=np.empty(len(y))
    for train,valid in StratifiedKFold(2,shuffle=True,random_state=seed).split(x,t):
        m0=_reg().fit(x[train][t[train]==0],y[train][t[train]==0])
        m1=_reg().fit(x[train][t[train]==1],y[train][t[train]==1])
        mu0,mu1=m0.predict(x[valid]),m1.predict(x[valid])
        mut=np.where(t[valid]==1,mu1,mu0)
        phi[valid]=mu1-mu0+(t[valid]-e)/(e*(1-e))*(y[valid]-mut)
    return _reg().fit(x,phi).predict(xt)

def courbe_qini(y,t,score,e=.5):
    """Gain HT par client classé ; coefficient = aire au-dessus de la diagonale.

    Propension connue, courbe de gain incrémental normalisée par N.
    Les ex aequo sont regroupés pour ne pas dépendre de l'ordre des lignes.
    """
    t=_binaire(t);y=np.asarray(y,float);score=np.asarray(score,float)
    if not 0<e<1 or score.shape!=y.shape or not np.isfinite(score).all(): raise ValueError('Entrées Qini invalides.')
    order=np.argsort(-score,kind='stable');s=score[order]
    z=y[order]*(t[order]/e-(1-t[order])/(1-e))
    endpoints=np.r_[np.flatnonzero(s[:-1]!=s[1:])+1,len(s)]
    fraction=np.r_[0,endpoints/len(s)];gain=np.r_[0,np.cumsum(z)[endpoints-1]/len(s)]
    coefficient=np.trapezoid(gain-gain[-1]*fraction,fraction) if hasattr(np,'trapezoid') else np.trapz(gain-gain[-1]*fraction,fraction)
    return {'fraction':fraction,'gain':gain,'coefficient':float(coefficient)}

def uplift_par_decile(y,t,score):
    y=np.asarray(y);t=_binaire(t);score=np.asarray(score,float)
    # Les mêmes prédictions restent dans le même groupe.
    groups=pd.qcut(pd.Series(score),10,labels=False,duplicates='drop')
    rows=[]
    for decile in sorted(groups.dropna().unique(),reverse=True):
        keep=groups.to_numpy()==decile
        if len(np.unique(t[keep]))<2: continue
        effect=difference_moyennes(y[keep],t[keep])
        rows.append({'decile':len(rows)+1,'n':int(keep.sum()),'predit':float(score[keep].mean()),**effect})
    return pd.DataFrame(rows)

def valeur_politique(y,t,politique,valeur=.60,cout=.02,e=.5):
    """Valeur incrémentale HT vs aucun envoi, par client, sur test indépendant."""
    t=_binaire(t);y=np.asarray(y,float);p=np.asarray(politique)
    if p.shape!=y.shape or not np.isin(p,[0,1]).all() or not 0<e<1: raise ValueError('Politique binaire et propension valide requises.')
    z=p*(valeur*y*(t/e-(1-t)/(1-e))-cout)
    effect=float(z.mean());se=float(z.std(ddof=1)/np.sqrt(len(z)))
    return {'part_ciblee':float(p.mean()),'valeur_par_client':effect,'ic_bas':effect-1.96*se,'ic_haut':effect+1.96*se,'gain_100000':100000*effect}

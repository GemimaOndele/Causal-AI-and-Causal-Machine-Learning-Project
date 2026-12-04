"""Tests indépendants ; ne remplacent pas test_projet.py du professeur."""
import numpy as np
import pandas as pd
import pytest
import projet_causal as cp

def test_welch_constant_et_decalage():
    t=np.r_[np.zeros(40),np.ones(40)]
    y=np.tile(np.arange(40),2)+3*t
    r=cp.difference_moyennes(y,t)
    assert r['effet']==pytest.approx(3)
    assert r['ic_bas']<3<r['ic_haut']
    assert cp.difference_moyennes(2*t,t)['se']==0

def test_poids_support_et_ess():
    d=pd.DataFrame({'treat':[1,1,0,0,0]});e=np.array([.3,.7,.1,.4,.9])
    ds,es=cp.restreindre_support(d,e)
    assert ds.treat.tolist()==[1,1,0]
    w=cp.poids_att(ds.treat,es)
    assert w[ds.treat==0].sum()==pytest.approx(2)
    assert cp.taille_effective(np.ones(7))==pytest.approx(7)
    with pytest.raises(ValueError): cp.poids_att(d.treat,np.ones(5))

def test_aipw_double_robustesse():
    rng=np.random.default_rng(2026);n=30000;x=rng.normal(size=n)
    e=cp.expit(.6*x);t=rng.binomial(1,e);y=2*t+3*x+rng.normal(size=n)
    d=pd.DataFrame({c:np.zeros(n) for c in cp.COVARIABLES});d['age']=x;d['treat']=t;d['re78']=y
    assert abs(cp.att_aipw(d,np.full(n,.5))-2)<.08  # issue correcte, propension erronée
    d['age']=0  # issue mal spécifiée, propension vraie
    assert abs(cp.att_aipw(d,e)-2)<.10

def test_qini_et_politique_sans_effet():
    t=np.tile([0,1],1000);y=np.ones(len(t));scores=np.zeros(len(t))
    q=cp.courbe_qini(y,t,scores)
    assert q['coefficient']==pytest.approx(0)
    assert q['gain'][-1]==pytest.approx(0)
    assert cp.valeur_politique(y,t,np.ones(len(t)))['valeur_par_client']==pytest.approx(-.02)
    assert cp.valeur_politique(y,t,np.zeros(len(t)))['valeur_par_client']==0

def test_qini_classement_heterogene():
    # Toutes les unités à effet positif sont classées avant les unités sans effet.
    t=np.tile([0,1],1000);x=np.repeat([1,0],1000);y=t*x
    assert cp.courbe_qini(y,t,x)['coefficient']>cp.courbe_qini(y,t,-x)['coefficient']

def test_meta_apprenants_effet_connu():
    rng=np.random.default_rng(15);x=rng.normal(size=(2400,3));t=rng.binomial(1,.5,len(x));y=x[:,0]+2*t+rng.normal(0,.15,len(x))
    for learner in [cp.s_learner,cp.t_learner,cp.x_learner,cp.dr_learner]:
        pred=learner(x,t,y,x[:200])
        assert pred.shape==(200,)
        assert abs(pred.mean()-2)<.4

def test_bootstrap_reappelle_estimateur():
    df=pd.DataFrame({'treat':[0]*20+[1]*20,'y':np.arange(40)})
    calls=[]
    def estimateur(d):
        calls.append(d)
        return cp.difference_moyennes(d.y,d.treat)['effet']
    result=cp.bootstrap(df,estimateur,n=20)
    assert len(calls)==21
    assert result['ic_bas']<result['effet']<result['ic_haut']


def test_r1_chemins_backdoor():
    from scripts.r1_diagnostics import chemins_backdoor
    p=chemins_backdoor()
    assert len(p)==26
    assert int(p.ouvert_sans_controle.sum())==16
    assert p.loc[p.ouvert_apres,'chemin'].tolist()==['T ← M → Y']
    # Un descendant conditionné ouvre une collision.
    edges=[('A','T'),('A','C'),('B','C'),('B','Y'),('C','Z')]
    q=chemins_backdoor(edges=edges,ajustes=('Z',))
    assert len(q)==1 and not bool(q.iloc[0].ouvert_sans_controle) and bool(q.iloc[0].ouvert_apres)

def test_r1_exports_sur_simulation(tmp_path):
    from scripts.r1_diagnostics import produire_diagnostics
    rng=np.random.default_rng(42)
    n=120
    d=pd.DataFrame({c:rng.normal(size=n) for c in cp.COVARIABLES})
    d['treat']=np.tile([0,1],n//2)
    d['re78']=1000+300*d.treat+80*d.age+rng.normal(0,20,n)
    res=produire_diagnostics(d,d.copy(),tmp_path)
    assert abs(res['reference']['effet']-300)<100
    assert abs(res['biais_approx'])<1e-10
    assert res['backdoor_residuels']==1
    for name in ['moyennes_nsw.csv','moyennes_nsw_cps.csv','smd_nsw_cps.csv','estimations_nsw.csv','chemins_backdoor.csv','resume_r1.json','comparaison_estimations.png','histogrammes_re75_re78.png','smd_avant.png','dag_nsw.png']:
        assert (tmp_path/name).stat().st_size>0

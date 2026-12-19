"""Contrôler et préparer le dossier de revue sans présumer les validations d'auteur."""
from pathlib import Path
import argparse,base64,hashlib,json,subprocess,zipfile
import fitz

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'output';OUT.mkdir(exist_ok=True)

def sha(raw):return hashlib.sha256(raw).hexdigest()

def controler(emballer=False):
    # Contrôle croisé des résultats publiés, sans relancer ni modifier les estimateurs.
    r1=json.loads((ROOT/'results/R1/resume_r1.json').read_text(encoding='utf-8'))
    assert abs(r1['reference']['effet']-1794.34238185)<1e-4
    assert abs(r1['naif']['effet']+8497.51614813)<1e-4
    assert (r1['backdoor_total'],r1['backdoor_ouverts'],r1['backdoor_residuels'])==(26,16,1)
    for model in ['logit','gbm']:
        r=json.loads((ROOT/f'results/R2/resume_r2_{model}.json').read_text(encoding='utf-8'))
        assert r['bootstrap_repetitions']==200
        assert abs(r['reference_experimentale_nsw']['effet']-r1['reference']['effet'])<1e-6
        assert len(r['att_observationnels'])==4
    provenance=json.loads((ROOT/'docs/provenance_integration.json').read_text(encoding='utf-8'))
    # Deux contrôles complémentaires : cohérence des résultats R2 et fidélité
    # aux fichiers de l'artefact explicitement cité par la provenance.
    import sys
    sys.path.insert(0,str(ROOT/'scripts'))
    from validate_r2_results import validate_model
    for model in ('logit','gbm'):
        validate_model(model)
    r2_fichiers=list((ROOT/'results/R2').glob('*.csv'))+list((ROOT/'results/R2').glob('*.json'))
    assert r2_fichiers and all(p.stat().st_size>0 for p in r2_fichiers), 'Résultats R2 manquants ou vides'
    for path,expected in provenance['artefact_r2']['sha256_resultats'].items():
        raw=(ROOT/path).read_bytes()
        if Path(path).suffix in ['.json','.csv','.md','.py','.ipynb']:
            raw=raw.replace(b'\r\n',b'\n')
        assert sha(raw)==expected,f'Artefact R2 différent : {path}'
    nb=json.loads((ROOT/'integration_collective.ipynb').read_text(encoding='utf-8'))
    cells=[c for c in nb['cells'] if c['cell_type']=='code']
    assert cells and all(c['execution_count'] is not None for c in cells)
    assert not any(o['output_type']=='error' for c in cells for o in c['outputs'])
    assert str(provenance['artefact_r2']['run']) in nb['metadata']['integration']['r2'], 'Référence R2 du notebook différente du manifeste.'
    embedded=set()
    for cell in cells:
        for output in cell['outputs']:
            encoded=output.get('data',{}).get('image/png')
            if encoded:
                if isinstance(encoded,list):encoded=''.join(encoded)
                embedded.add(sha(base64.b64decode(encoded)))
    images_r2={path:digest for path,digest in provenance['artefact_r2']['sha256_resultats'].items() if path.endswith('.png')}
    for path,digest in images_r2.items():
        assert digest in embedded,f'Figure R2 absente ou périmée dans le notebook : {path}'
    # La réexécution doit reproduire les chiffres explicitement validés par R4.
    import numpy as np
    import pandas as pd
    source_r4=json.loads((ROOT/'docs/r4_resultats.json').read_text(encoding='utf-8'))
    recalcul_r4=json.loads((ROOT/'docs/resultats_integration_r4.json').read_text(encoding='utf-8'))
    def comparer_r4(a,b):
        if isinstance(a,dict):
            assert a.keys()==b.keys(), 'Structure JSON R4 différente'
            for k in a:comparer_r4(a[k],b[k])
        elif isinstance(a,list):
            assert len(a)==len(b)
            for x,y in zip(a,b):comparer_r4(x,y)
        elif isinstance(a,(int,float)):
            assert np.isclose(a,b,rtol=1e-10,atol=1e-12,equal_nan=True), 'Chiffre R4 différent de la validation auteur'
        else:assert a==b
    comparer_r4(source_r4,recalcul_r4)
    csv_r4=list((ROOT/'results/R4').glob('*.csv'))
    for path in csv_r4:
        pd.testing.assert_frame_equal(pd.read_csv(path),pd.read_csv(ROOT/'results/integration/R4'/path.name),check_exact=False,rtol=1e-10,atol=1e-12)
    import ast
    r3nb=json.loads((ROOT/'notebooks/causal_ai_R3_aminata_Q7_Q9.ipynb').read_text(encoding='utf-8'))
    r3cells=[c for c in r3nb['cells'] if c['cell_type']=='code']
    for cell in r3cells:
        ast.parse(''.join(cell['source']))
        assert cell['execution_count'] is not None
        assert not any(o['output_type']=='error' for o in cell['outputs'])
    r3=json.loads((ROOT/'docs/reproduction_R3.json').read_text(encoding='utf-8'))
    comparer_r4(r3['uplift_moyen_predit'],source_r4['uplift_moyen_predit'])
    r3q=pd.read_csv(ROOT/'results/R3/qini_R3.csv').set_index('modele')
    r4q=pd.read_csv(ROOT/'results/R4/qini.csv',index_col=0)
    for name in ['S','T','X','DR']:
        assert np.isclose(r3q.loc[name+'-Learner','coefficient_qini'],r4q.loc[name+'-learner','Qini test'],rtol=1e-10,atol=1e-12)
    assert r3['split']['n_test']==12808
    for path,digest in r3['csv_sha256'].items():
        assert sha((ROOT/path).read_bytes().replace(b'\r\n',b'\n'))==digest, f'CSV R3 différent du manifeste : {path}'
    pages={}
    for name in ['synthese_une_page_pour_revue.pdf','rapport_collectif_pour_revue.pdf']:
        with fitz.open(OUT/'pdf'/name) as doc:
            text='\n'.join(p.get_text() for p in doc)
            assert 'pour revue' in text.lower(),f'Statut de revue manquant : {name}'
            assert '\ufffd' not in text,f'Caractère invalide dans {name}'
            assert len(doc)==1 if name.startswith('synthese') else len(doc)>=1
            for page in doc:
                for block in page.get_text('blocks'):
                    assert block[0]>=0 and block[1]>=0 and block[2]<=page.rect.width+.1 and block[3]<=page.rect.height+.1,f'Texte hors page : {name}'
            pages[name]=len(doc)
    report={'statut':'POUR REVUE — NON VALIDÉ POUR REMISE','r1_coherence':True,'r2_artefact_sha256':True,'r2_validation_scientifique':True,'r4_validation_auteur_pr':27,'r4_reexecution_conforme':True,'r4_csv_compares':len(csv_r4),'r3_notebook_execute':len(r3cells),'r3_r4_coherents':True,
            'notebook_cellules_executees':len(cells),'notebook_erreurs':0,'images_r2_verifiees_dans_notebook':len(images_r2),'pages_pdf':pages,
            'validations_auteur':{'Aminata_R3':'contribution PR #28 reproduite ; corrections et validation finale attendues','Elias_R2':'attendue','Omar_R4':'validation auteur reçue dans la PR #27 ; revue collective attendue'},
            'relecture_R1':'attendue','approbation_collective':'attendue','kit_et_tests_originaux':'absents',
            'donnees_brutes_incluses':False,'remise_institutionnelle':'non attestée'}
    (OUT/'controle_dossier_revue.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    if emballer:
        tracked=subprocess.check_output(['git','ls-files','-z'],cwd=ROOT).decode('utf-8').split('\0')
        paths=[]
        for path in tracked:
            if not path:continue
            allowed=(path in ['README.md','.gitignore','projet_causal.py','test_socle.py','test_r2_estimators.py','integration_collective.ipynb','notebooks/causal_ai_R3_aminata_Q7_Q9.ipynb','r4_uplift_evaluation.ipynb','reports/R3_synthese_Aminata.md','requirements.txt','requirements-livrables.txt','requirements-integration-pinned.txt']
                     or path.startswith(('docs/','scripts/','results/R1/','results/R2/','results/R4/','results/R3/','results/integration/')))
            if allowed and 'notes_orales' not in path and path!='results/R3/predictions_R3.csv' and (ROOT/path).is_file():paths.append((path,ROOT/path))
        paths += [('livrables/'+name,OUT/'pdf'/name) for name in pages]
        paths += [('controle_dossier_revue.json',OUT/'controle_dossier_revue.json')]
        hashes={name:sha(path.read_bytes()) for name,path in paths}
        manifest={'commit_source':subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
                  'statut':report['statut'],'fichiers_sha256':hashes,'validations_auteur':report['validations_auteur']}
        target=OUT/'dossier_revue_Gemima.zip'
        with zipfile.ZipFile(target,'w',zipfile.ZIP_DEFLATED) as z:
            for name,path in paths:z.write(path,name)
            z.writestr('manifest.json',json.dumps(manifest,ensure_ascii=False,indent=2))
        with zipfile.ZipFile(target) as z:
            assert z.testzip() is None
            assert not any(n.startswith(('donnees/','references_privees/','.git/')) for n in z.namelist())
            assert {n for n in z.namelist() if n.endswith('.pdf')}=={'livrables/'+n for n in pages}
            for name,expected in hashes.items():assert sha(z.read(name))==expected
        print(f'Archive contrôlée : {target} ({len(paths)} fichiers + manifeste)',flush=True)
    print(json.dumps(report,ensure_ascii=False,indent=2))
    return report

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--emballer',action='store_true',help='Créer le ZIP de revue après contrôle.')
    controler(parser.parse_args().emballer)

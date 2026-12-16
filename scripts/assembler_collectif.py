"""Préassembler les contributions reçues, avec provenance et réserves explicites."""
from pathlib import Path
import os,sys,copy,json
import nbformat as nbf
from nbclient import NotebookClient
from jupyter_client import KernelManager

ROOT=Path(__file__).resolve().parents[1];os.chdir(ROOT)
provenance=json.loads((ROOT/'docs/provenance_integration.json').read_text(encoding='utf-8'))
run_r2=str(provenance['artefact_r2']['run'])
md=nbf.v4.new_markdown_cell;code=nbf.v4.new_code_cell
cells=[md('''# Former, puis cibler — intégration collective pour revue

Gémima ONDELE POUROU · Yaye Aminata DIAGNE · Elias CREMINTER · Omar KRARTI

État au 16 décembre 2026. **Cette version n'est pas le rendu validé.** R1, R2 et R4 sont préassemblés à partir des contributions disponibles. R3 est intégrée depuis la PR #28 après correction technique et reproduction ; la relecture des corrections et la validation finale d’Aminata restent attendues. Aucune fusion dans dev/main ni remise institutionnelle n'est attestée.

R1 est réexécuté ; R2 utilise les résultats du run GitHub Actions __RUN_R2__, calculés avec 200 réplications par méthode et par score. L'artefact est conservé dans `results/R2/` et sa provenance dans `docs/provenance_integration.json`. Le code permet le recalcul complet via `scripts/r2_estimators.py`. Les étapes R4 sont réexécutées sur le même split. Le kit Python original et ses tests restent absents.
''')]
r1=nbf.read(ROOT/'results/R1/R1_identification_execute.ipynb',as_version=4)
cells.extend(copy.deepcopy(r1.cells))
cells.append(md('''# R2 — Étapes 4 à 6, Q4–Q6

Contribution d'Elias CREMINTER, PR #25. Les sorties ci-dessous sont celles de l'artefact vérifié : elles ne sont pas un nouveau bootstrap local. Le paramètre `RECALCULER_R2` permet de les régénérer (200 réplications, temps de calcul plus long).'''))
cells.append(code('''import json
from pathlib import Path
import pandas as pd
from IPython.display import display, Image
RECALCULER_R2=False
if RECALCULER_R2:
    from scripts.r2_estimators import produire_resultats
    for model in ['logit','gbm']: produire_resultats(n_boot=200,model=model)
resumes_r2={m:json.loads(Path(f'results/R2/resume_r2_{m}.json').read_text(encoding='utf-8')) for m in ['logit','gbm']}
for model,r in resumes_r2.items():
    assert r['bootstrap_repetitions']==200
    assert r['recouvrement']['n_total_initial']==16177
    assert abs(r['reference_experimentale_nsw']['effet']-resume['reference']['effet'])<1e-6
    print('Score :',model,'; résultats de l’artefact CI à 200 réplications')
    display(pd.DataFrame([r['recouvrement']]))
    display(pd.DataFrame(r['att_observationnels']))
    display(pd.DataFrame(r['placebo_re75']))
    for name in ['support','love_plot','forest_att']:
        display(Image(filename=f'results/R2/{name}_{model}.png'))
'''))
r2=(ROOT/'docs/resultats_reels_r2.md').read_text(encoding='utf-8')
responses=r2.split('## Réponses Q4–Q6 prêtes à intégrer')[1].split('## Figures et reproduction')[0]
cells.append(md('## Réponses Q4–Q6 reçues\n'+responses))
cells.append(md('''### Réserve méthodologique pour la revue R2

Le bootstrap d'appariement est conservé conformément à l'exercice, mais sa couverture ne doit pas être présentée comme garantie : le bootstrap usuel peut échouer pour l'appariement au plus proche voisin à nombre fixe de voisins (Abadie et Imbens, 2008, https://www.nber.org/papers/t0325). Les quantiles à 200 réplications ont aussi une erreur Monte-Carlo. Elias a corrigé les SMD : les trois étapes (échantillon initial, support restreint sans poids, pondération ATT) utilisent maintenant le dénominateur de référence initial. Les résultats restent à approuver par l'auteur et en revue croisée. Q6 : IC bootstrap pour IPW/AIPW, IC de Welch pour la différence brute NSW randomisée. Convention SMD : moyenne équipondérée des variances initiales, fixée aux trois étapes.'''))
# Q7 provient désormais de la contribution R3 reproduite, pas du socle de départ.
r3=nbf.read(ROOT/'notebooks/causal_ai_R3_aminata_Q7_Q9.ipynb',as_version=4)
cells.append(md('# R3 — contribution Aminata, PR #28, corrections d’intégration à relire'))
for c in copy.deepcopy(r3.cells):
    if c.cell_type=='markdown' and c.source.startswith('## Q8'):break
    cells.append(c)
reponses_r3=next(c.source for c in r3.cells if c.cell_type=='markdown' and c.source.startswith('# Réponses rédigées'))
cells.append(md(reponses_r3.split('## Q8')[0]))
cells.append(md('Les S/T/X/DR de R3 ont été reproduits avec le même split et les mêmes modèles que R4 (docs/reproduction_R3.json). Les corrélations R3 sont de Pearson, celles de R4 de Spearman. Les tableaux de classement et la comparaison R3 à taux égal restent exploratoires ; la décision collective ci-dessous conserve la règle fixe R4. Les corrections restent à relire par Aminata.'))
r4=nbf.read(ROOT/'r4_uplift_evaluation.ipynb',as_version=4)
for c in copy.deepcopy(r4.cells):
    if c.cell_type=='markdown':
        c.source=c.source.replace("identifié sans hypothèse d'ignorabilité", "identifié grâce à l'ignorabilité issue de la randomisation, sous cohérence et absence d'interférence")
        if 'Q8 — Réponse' in c.source or 'Q9 — Réponse' in c.source:
            c.source='**Texte R4 validé par Omar (R4).** Les chiffres de ce texte sont ceux de la réexécution reproductible (graine 42), identiques aux tableaux ci-dessus. Les chiffres d\'origine de la PR #24 pour les modèles ML sont remplacés. Voir `docs/validation_R4.md` et `docs/r4_stabilite.json`.\n\n'+c.source
    else:
        c.source=c.source.replace("Path('results/R4')","Path('results/integration/R4')").replace("Path('docs/r4_resultats.json')","Path('docs/resultats_integration_r4.json')")
    cells.append(c)
cells.append(md('''# Validation et remise encore attendues

- R1/R2/R4 : revue croisée des réponses et chiffres avant approbation.
- R3 : PR #28 intégrée : corrections, Q7 et harmonisation S/T à relire par Aminata.
- Recalcul complet de R2 sur l'environnement final si les dépendances ou les estimateurs changent.
- Vérification de la synthèse une page, de l'oral cinq minutes / trois diapositives et du rapport détaillé.
- Kit original et tests pédagogiques : non retrouvés ; ne pas déclarer leur réussite.
- Fusion après respect des protections, puis remise par l'équipe et conservation de sa preuve.
'''))
nb=nbf.v4.new_notebook(cells=cells,metadata={'kernelspec':{'name':'python3','display_name':'Python 3','language':'python'},'integration':{'date':'2026-12-16','statut':'pour revue','r2':'artefact __RUN_R2__ / 200 réplications','r3':'PR #28 reproduite et intégrée ; corrections à relire'}})
# Le générateur lit une seule référence de provenance pour toutes les mentions du run.
for cell in nb.cells:
    cell.source=cell.source.replace('__RUN_R2__',run_r2)
nb.metadata['integration']['r2']=f'artefact {run_r2} / 200 réplications'
os.environ['IPYTHONDIR']=str(ROOT/'tmp/ipython');os.environ['JUPYTER_RUNTIME_DIR']=str(ROOT/'tmp/jupyter-runtime')
km=KernelManager(kernel_name='python3');km.kernel_spec.argv[0]=sys.executable
NotebookClient(nb,km=km,timeout=600,resources={'metadata':{'path':str(ROOT)}}).execute()
nbf.write(nb,ROOT/'integration_collective.ipynb')
print('Notebook collectif exécuté ; mode R2 = résultats CI vérifiés, R3 à valider.',flush=True)

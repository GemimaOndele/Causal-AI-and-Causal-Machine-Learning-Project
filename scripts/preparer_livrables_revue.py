"""Produire une synthèse une page et un rapport de revue à partir des résultats reçus."""
from pathlib import Path
import argparse
import json,re,html,hashlib
from datetime import datetime
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet,ParagraphStyle
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,Table,TableStyle,PageBreak,Image,KeepTogether
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'output/pdf';OUT.mkdir(parents=True,exist_ok=True)
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--police-portable',action='store_true',help='Utiliser les polices incluses avec ReportLab, même sur Windows.')
parser.add_argument('--date-version',default=None,help='Date affichée dans les PDF (JJ/MM/AAAA). Par défaut : date de génération.')
args=parser.parse_args()
DATE_VERSION=args.date_version or datetime.now().strftime('%d/%m/%Y')
import reportlab
POLICES_CALIBRI=not args.police_portable and all((Path('C:/Windows/Fonts')/f).is_file() for f in ['calibri.ttf','calibrib.ttf'])
for name,file in [('Corps','calibri.ttf'),('Gras','calibrib.ttf')]:
    font=(Path('C:/Windows/Fonts')/file if POLICES_CALIBRI else
          Path(reportlab.__file__).parent/'fonts'/('Vera.ttf' if name=='Corps' else 'VeraBd.ttf'))
    pdfmetrics.registerFont(TTFont(name,str(font)))
# Italiques réelles pour le rendu de *…* : Calibri (calibrii/calibriz) ou Vera (VeraIt/VeraBI).
for name,calibri,vera in [('Italique','calibrii.ttf','VeraIt.ttf'),('GrasItalique','calibriz.ttf','VeraBI.ttf')]:
    font=Path('C:/Windows/Fonts')/calibri
    if not (POLICES_CALIBRI and font.is_file()):
        font=Path(reportlab.__file__).parent/'fonts'/vera
    pdfmetrics.registerFont(TTFont(name,str(font)))
pdfmetrics.registerFontFamily('Corps',normal='Corps',bold='Gras',italic='Italique',boldItalic='GrasItalique')
styles=getSampleStyleSheet()
styles.add(ParagraphStyle(name='Corps',fontName='Corps',fontSize=10.2,leading=14,spaceAfter=7,textColor=colors.HexColor('#243247')))
styles.add(ParagraphStyle(name='TitreProjet',fontName='Gras',fontSize=24,leading=29,textColor=colors.HexColor('#173254'),spaceAfter=14))
styles.add(ParagraphStyle(name='Rubrique',fontName='Gras',fontSize=14,leading=18,spaceBefore=13,spaceAfter=7,textColor=colors.HexColor('#1f6282'),keepWithNext=True))
styles.add(ParagraphStyle(name='SousRubrique',fontName='Gras',fontSize=11,leading=15,spaceBefore=9,spaceAfter=5,keepWithNext=True))
styles.add(ParagraphStyle(name='Petit',fontName='Corps',fontSize=8.5,leading=11,spaceAfter=5,textColor=colors.HexColor('#52606d')))
styles.add(ParagraphStyle(name='Cellule',fontName='Corps',fontSize=8.6,leading=11))
# Vera est plus large que Calibri ; garder la synthèse sur une page sur Linux aussi.
if not POLICES_CALIBRI:
    for name in ['Corps','Petit','Cellule']:
        styles[name].fontSize*=.94;styles[name].leading*=.94
W=A4[0]-88

def fmt(value):return f'{value:,.0f}'.replace(',',' ')
def clean(text):
    text=text.replace('−','-').replace('–','-').replace('—','-').replace('τ̂','tau').replace('μ̂','mu').replace('φ','phi').replace('τ','tau').replace('μ','mu').replace('₀','0').replace('₁','1').replace('≈','environ ').replace('→',' -> ').replace('←',' <- ').replace('×',' x ')
    text=re.sub(r'\[([^]]+)\]\(([^)]+)\)',r'\1 (\2)',text)
    text=html.escape(text)
    text=re.sub(r'\*\*(.+?)\*\*',r'<b>\1</b>',text)
    text=re.sub(r'(?<![*\w])\*(?=\S)([^*]+?)\*(?![*\w])',r'<i>\1</i>',text)
    text=re.sub(r'`([^`]+)`',r'\1',text)
    return text
def p(t,style='Corps'):return Paragraph(clean(t),styles[style])
def table(rows,widths=None):
    t=Table([[p(str(c),'Cellule') for c in r] for r in rows],colWidths=widths or [W/len(rows[0])]*len(rows[0]),repeatRows=1,hAlign='LEFT')
    t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#e8eff5')),('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),7),('RIGHTPADDING',(0,0),(-1,-1),7),('TOPPADDING',(0,0),(-1,-1),5),('BOTTOMPADDING',(0,0),(-1,-1),5),('LINEBELOW',(0,0),(-1,0),.7,colors.HexColor('#a9bacb')),('LINEBELOW',(0,1),(-1,-1),.3,colors.HexColor('#dce3eb'))]))
    return t
def footer(canvas,doc):
    canvas.saveState();canvas.setStrokeColor(colors.HexColor('#d9e2ec'));canvas.line(44,40,A4[0]-44,40)
    canvas.setFont('Corps',8);canvas.setFillColor(colors.HexColor('#52606d'));canvas.drawString(44,28,f'ECE Paris | Causal Machine Learning | Version pour revue - {DATE_VERSION}')
    canvas.drawRightString(A4[0]-44,28,str(doc.page));canvas.restoreState()
def build(path,story):SimpleDocTemplate(str(path),pagesize=A4,leftMargin=44,rightMargin=44,topMargin=40,bottomMargin=54,title='Former, puis cibler - version pour revue',author='Equipe Causal AI and Causal Machine Learning').build(story,onFirstPage=footer,onLaterPages=footer)
def image(path):
    from PIL import Image as PILImage
    w,h=PILImage.open(path).size
    scale=min(W/w,270/h)
    return Image(str(path),width=w*scale,height=h*scale)

r1=json.loads((ROOT/'results/R1/resume_r1.json').read_text(encoding='utf-8'))
r2={m:json.loads((ROOT/f'results/R2/resume_r2_{m}.json').read_text(encoding='utf-8')) for m in ['logit','gbm']}
r4=json.loads((ROOT/'docs/r4_resultats.json').read_text(encoding='utf-8'))
first=json.loads((ROOT/'docs/premiers_resultats.json').read_text(encoding='utf-8'))
reference=r1['reference'];naive=r1['naif']
summary=[p('Former, puis cibler','TitreProjet'),p('Synthèse scientifique - une page | VERSION POUR REVUE','SousRubrique'),
 p('Gémima ONDELE POUROU · Yaye Aminata DIAGNE · Elias CREMINTER · Omar KRARTI','Petit'),
 p('Deux décisions : le programme NSW augmente-t-il les revenus de ses bénéficiaires ? À quels clients envoyer un e-mail promotionnel ? Les analyses disponibles combinent un essai NSW (445 personnes), 15 992 témoins CPS et un essai Hillstrom (64 000 clients).'),
 p('Évaluer la formation','Rubrique'),
 p(f"L'essai randomisé estime un effet moyen de <b>+{fmt(reference['effet'])} $</b>, IC 95 % [{fmt(reference['ic_bas'])} ; {fmt(reference['ic_haut'])}], sur le revenu de 1978. Le contraste brut avec CPS donne {fmt(naive['effet'])} $ : le recrutement différent crée un fort biais de sélection.".replace('<b>','**').replace('</b>','**')),
 p('Propensions logit/GBM, support commun et quatre estimateurs ATT corrigent largement ce contraste. Les points vont de 1 339 à 1 794 $, mais le placebo sur le revenu de 1975 reste négatif, avec des IC excluant zéro. Une proximité avec la référence ne démontre donc pas une identification causale fiable sur CPS.'),
 p('Décider du ciblage','Rubrique'),
 p("Sur le test indépendant Femmes vs aucun, l'effet sur la visite est de +3,6 points [2,4 ; 4,8]. Il est de +6,2 points [4,5 ; 7,8] chez les acheteurs d'articles femmes. La règle « womens = 1 » cible 54,7 % des clients : gain estimé de **938 $ [358 ; 1 519] pour 100 000 clients**, soit +755 $ [292 ; 1 218] vs envoyer à tous. Hypothèses : marge 0,60 $ par visite et coût 0,02 $ par e-mail."),
 p("Les S/T/X/DR-learners sont comparés sur un split commun ; le choix de l'apprenant utilise une validation interne. Les écarts Qini au classement métier restent incertains : aucune supériorité du ML n'est démontrée."),
 p('Deux recommandations','Rubrique'),
 p("**1. Politique publique :** privilégier la preuve randomisée et présenter l'analyse CPS comme sensible à la sélection résiduelle. **2. Marketing :** tester prospectivement la règle simple ciblant les acheteurs d'articles femmes avant de la généraliser ; mesurer marge et désabonnements réels."),
 p("Limites : confusion non observée, ESS faible (106 logit / 71 GBM), erreur Monte-Carlo avec 200 bootstrap, réserve sur le bootstrap d'appariement, un seul split et données Hillstrom de 2008. IC exploratoires non corrigés pour multiplicité.",'Petit'),
 p("Statut au moment de la génération : contributions R1–R4 intégrées au dossier de revue. Les workflows GitHub Actions dédiés exécutent les tests scientifiques, les analyses R2 sur données réelles et les contrôles/générations de livrables ; leur statut doit être vérifié sur la tête courante du dépôt et n'est pas déduit de la génération du PDF. Même lorsqu'ils réussissent, ces contrôles ne constituent ni une exécution exhaustive indépendante de chaque notebook R3/R4, ni une approbation scientifique collective. Les validations de référence sont R3 PR #28 (Aminata) et R4 PR #27 (Omar) ; leurs approbations antérieures doivent être renouvelées sur la tête courante. Le kit Python, le notebook et les tests originaux de l’enseignant restent absents. Aucune fusion vers main ni remise institutionnelle n’est attestée.",'Petit')]
build(OUT/'synthese_une_page_pour_revue.pdf',summary)

def markdown(text):
    result=[];lines=text.splitlines();i=0
    while i<len(lines):
        line=lines[i].strip()
        if not line:i+=1;continue
        if line.startswith('|'):
            rows=[]
            while i<len(lines) and lines[i].strip().startswith('|'):
                row=[c.strip() for c in lines[i].strip().replace('`|SMD|`','abs(SMD)').strip('|').split('|')]
                if not all(re.fullmatch(r'[:\- ]+',c or ' ') for c in row):rows.append(row)
                i+=1
            width=max(map(len,rows));rows=[r+['']*(width-len(r)) for r in rows]
            result.append(table(rows));result.append(Spacer(1,8));continue
        if line.startswith('#'):
            result.append(p(line.lstrip('# ').strip(),'Rubrique' if line.startswith('## ') else 'SousRubrique'));i+=1;continue
        paragraph=[line];i+=1
        while i<len(lines) and lines[i].strip() and not lines[i].lstrip().startswith(('#','|')):
            paragraph.append(lines[i].strip());i+=1
        result.append(p(' '.join(paragraph)))
    return result

story=[p('Former, puis cibler','TitreProjet'),p("Du biais de sélection à la décision marketing",'Rubrique'),
 p(f'Rapport collectif préassemblé - version pour revue du {DATE_VERSION}'),
 p('Équipe : Gémima ONDELE POUROU (R1), Elias CREMINTER (R2), Yaye Aminata DIAGNE (R3), Omar KRARTI (R4).'),
 p("Ce document rassemble les contributions R1–R4 intégrées et les chiffres calculés. Les contrôles automatisés sont exécutés séparément dans GitHub Actions ; leur réussite doit être vérifiée sur la tête courante. Ils restent distincts des approbations humaines et de la remise institutionnelle. La synthèse d'une page est livrée séparément."),
 table([['Partie','Preuve disponible','Reste à valider'],['R1 / Q1-Q3','Notebook et diagnostic réexécutés','Relecture croisée'],['R2 / Q4-Q6','PR #25, artefact CI à 200 réplications','Relecture technique à renouveler sur cette tête'], ['R3 / Q7, S/T','PR #28 intégrée et contribution reproduite','Approbation antérieure d’Aminata à renouveler sur cette tête'], ['R4 / Q8-Q9','PR #27 validée ; résultats reproductibles intégrés','Approbation antérieure d’Omar à renouveler sur cette tête'], ['Intégration','CI scientifique et livrables verts sur la tête courante','Revues actualisées, fusion vers dev/main et preuve de remise']]),
 p('Le code original du professeur, son notebook et ses tests ne sont pas dans l’archive locale (deux PDF seulement). Les cinq PDF restent le référentiel ; les CSV bruts et supports ne sont pas redistribués.'),
 p('Lecture scientifique','Rubrique'),p('La référence NSW est positive, mais le placebo observationnel révèle une sélection résiduelle. Pour Hillstrom, une règle métier simple obtient un gain chiffré sans que le ML démontre un avantage. Les recommandations sont conditionnelles aux hypothèses et attendent une validation collective.'),PageBreak()]
text=(ROOT/'docs/r1_identification.md').read_text(encoding='utf-8').split('### Inventaire exhaustif')[0]
story+=markdown(text)+[image(ROOT/'results/R1/dag_nsw.png'),p('Figure R1 - DAG proposé : la motivation non observée laisse un chemin de confusion ouvert.','Petit'),PageBreak()]
text=(ROOT/'docs/resultats_reels_r2.md').read_text(encoding='utf-8').split('## Réponses Q4–Q6 prêtes à intégrer')[0]
story+=markdown(text)
story +=[p('Réserves pour la validation R2','Rubrique'),p("Le bootstrap est celui demandé par l'exercice. Pour l'appariement à nombre fixe de voisins, le bootstrap usuel n'est pas valide en général (Abadie et Imbens, 2008 ; https://www.nber.org/papers/t0325) : les IC d'appariement restent indicatifs. Les SMD ont été corrigées par Elias : le même dénominateur initial sert aux trois étapes (avant restriction, après restriction, après pondération). La réserve sur le matching et les réponses finales restent à valider par Elias ; les fichiers de l'artefact source sont conservés à l'identique."),image(ROOT/'results/R2/forest_att_logit.png'),p('Figure R2 - Estimations avec score logit ; IC bootstrap à 200 réplications. Réserves sur l’appariement ci-dessus.','Petit'),PageBreak()]
story +=[p('R3 - A/B test et CUPED : contribution reproduite','TitreProjet'),p("Responsable : Yaye Aminata DIAGNE. La PR #28 est intégrée après correction et reproduction. Q7 utilise l’expérience complète ; les S/T sont cohérents avec R4. Aminata a approuvé ces corrections sur une tête antérieure ; une confirmation sur la tête courante reste attendue."),p(f"SRM : chi-deux = {first['srm']['chi2']:.3f}, p = {first['srm']['pvalue']:.3f}. L'absence de signal de SRM ne prouve pas l'absence de tous les défauts de randomisation."),p('Effets e-mail vs aucun - IC 95 % non corrigés pour multiplicité','Rubrique')]
rows=[['Bras','Résultat','Effet','IC 95 %']]
for r in first['ab']:
    scale=100 if r['resultat']!='spend' else 1;unit=' points' if scale==100 else ' $'
    rows.append([r['bras'],r['resultat'],f"{r['effet']*scale:.2f}{unit}",f"[{r['ic_bas']*scale:.2f} ; {r['ic_haut']*scale:.2f}]"])
story+=[table(rows),p('CUPED avec history prétraitement','Rubrique')]
rows=[['Bras','Résultat','Réduction de variance']]+[[r['bras'],r['resultat'],f"{100*r['reduction_variance']:.3f} %"] for r in first['cuped']]
story +=[table(rows),p("La réduction obtenue est faible (0,04 à 0,44 %). history est une covariable prétraitement. Ces IC CUPED restent approximatifs car le coefficient estimé est traité comme fixé. Les six comparaisons au contrôle ne sont pas corrigées pour multiplicité ; elles ne suffisent pas à prouver Mens supérieur à Womens.")]
story +=[p('Harmonisation R3/R4','Rubrique'),p('La contribution R3 a été reproduite : même split stratifié 70/30 seed 42, mêmes variables et modèles du module commun, arrêt précoce inchangé. Les uplifts moyens S/T/X/DR sont 3,756 / 5,013 / 5,027 / 4,914 points. R3 rapporte les corrélations de Pearson, R4 celles de Spearman. Le Qini S régénéré est 0,00780549. La comparaison R3 à taux égal (gain S 973 $ contre 926 $, écart 47 $) reste exploratoire : le taux dépend des prédictions sur le test. Elle ne sert pas à sélectionner une politique. La décision collective conserve la règle fixe womens = 1 de R4 ; aucune supériorité du ML n’est démontrée. Voir docs/reproduction_R3.json et docs/revue_R3_integration.md.'),PageBreak()]
text=(ROOT/'docs/r4_uplift_evaluation.md').read_text(encoding='utf-8')
# Le paragraphe « Contrôle de réexécution R4 » ci-dessous reprend déjà l'encadré de validation du markdown : on ne retire que cet encadré.
text='\n'.join(l for l in text.splitlines() if not l.startswith('> **Validation R4'))
text=text.replace("identifié sans hypothèse d'ignorabilité", "identifié grâce à la randomisation, sous cohérence et absence d'interférence")
story +=[p('Contrôle de réexécution R4','Rubrique'),p("Validation R4 (Omar) : les chiffres et figures de cette section sont ceux de la réexécution reproductible (graine 42), identiques sous Python 3.12 avec scikit-learn 1.4 à 1.8 et 1 à 4 threads, et identiques aux sorties du notebook collectif. Les chiffres d'origine de la PR #24 pour les modèles ML ne se reproduisent pas (code et données identiques) et sont remplacés ; le gain de T passe ainsi d'environ 862 à 763 $ pour 100 000 clients. Les effets observés, le gain de la règle métier (938 $) et l'écart de 755 $ vs tous sont inchangés. Un contrôle sur 20 graines du régresseur et 10 découpages confirme les conclusions Q8-Q9 (voir docs/validation_R4.md).")]
story+=markdown(text)
story +=[image(ROOT/'results/R4/qini.png'),p('Figure R4 - Qini test. Les IC des écarts au classement métier contiennent zéro.','Petit'),image(ROOT/'results/R4/politiques.png'),p('Figure R4 - Valeur incrémentale estimée des politiques, selon la marge et le coût supposés.','Petit'),PageBreak(),p('Validation et contributions attendues','TitreProjet'),table([['Responsable','Actions concrètes restantes'],['Gémima','Préassembler notebook et rapport ; faire relire Q1-Q3 ; vérifier cohérence et livrables ; préparer les fusions après revues.'],['Elias','Confirmer sa revue technique R2 et son approbation d’intégration sur la tête courante.'],['Aminata','Renouveler sa confirmation de l’intégration R3 (#28), Q7, S/T et split commun sur la tête courante.'],['Omar','Renouveler son approbation de l’intégration R4 (#27) sur la tête courante ; confirmer la formulation commune R3/R4.'],['Tous','Approuver la version collective ; synthèse une page ; preuve de remise.']]),p('Traçabilité','Rubrique'),p('R1 : branche 2905708 ; R2 : PR #25, artefact de référence du run 49849540149 sur le commit 704ade23 (200 réplications, résultats validés automatiquement). R3 : PR #28, source 9ffef756, intégrée après reproduction. R4 : PR #27, validation de référence commit e3f6e08. Les archives de résultats ne contiennent pas les CSV bruts.'),p('Les dates du tableau sont synchronisées avec docs/planning.md (5 au 16 décembre). L’heure de remise n’est pas confirmée dans ce planning. Les statuts « En revue » attestent une contribution disponible ; ils ne signifient pas « validé ». Aucune approbation ni remise n’est fabriquée.')]
build(OUT/'rapport_collectif_pour_revue.pdf',story)
print('PDF créés :',*[str(p) for p in OUT.glob('*.pdf')],sep='\n')

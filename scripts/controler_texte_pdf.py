"""Contrôle textuel des PDF générés : symboles R4 et mise en forme markdown.

Depuis la racine, après preparer_livrables_revue.py et generer_rapport.py :
    python scripts/controler_texte_pdf.py
"""
from pathlib import Path
import re
import sys

import pymupdf

ROOT = Path(__file__).resolve().parents[1]
PDF = ROOT / 'output' / 'pdf'
RAPPORTS = ['Rapport_Causal_AI.pdf', 'rapport_collectif_pour_revue.pdf']
SYNTHESES = ['Synthese_Causal_AI.pdf', 'synthese_une_page_pour_revue.pdf']

# Traces d'un symbole perdu (τ, μ₀, μ₁ non rendus par la police) ou d'un markdown brut.
INTERDITS = {
    'symbole perdu « mu  »': r'\bmu  ',
    'symbole perdu « =  ( »': r'=  \(',
    'symbole perdu « tau  + »': r'tau  \+',
    'astérisque markdown': r'\*',
    'citation markdown brute': r'(^|\s)> (\*\*|Validation)',
}
ATTENDUS = ['mu0', 'mu1', 'tau0', 'tau1', 'E[phi | X] = tau(X)']


def texte(path: Path) -> tuple[str, int]:
    doc = pymupdf.open(path)
    return '\n'.join(page.get_text() for page in doc), doc.page_count


def main() -> int:
    erreurs = []
    for nom in RAPPORTS + SYNTHESES:
        path = PDF / nom
        if not path.is_file():
            erreurs.append(f'{nom} : absent')
            continue
        brut, pages = texte(path)
        plat = re.sub(r'\s*\n\s*', ' ', brut)
        for libelle, motif in INTERDITS.items():
            if re.search(motif, plat):
                erreurs.append(f'{nom} : {libelle}')
        if nom in RAPPORTS:
            erreurs += [f'{nom} : « {a} » absent' for a in ATTENDUS if a not in plat]
            if plat.count('Validation R4 (Omar') != 1:
                erreurs.append(f'{nom} : encadré de validation R4 absent ou dupliqué')
        if nom in SYNTHESES and pages != 1:
            erreurs.append(f'{nom} : {pages} pages au lieu d\'une')
    for e in erreurs:
        print('ERREUR', e)
    print('Contrôle textuel des PDF :', 'échec' if erreurs else 'OK')
    return 1 if erreurs else 0


if __name__ == '__main__':
    sys.exit(main())

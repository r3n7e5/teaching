"""Construit l'archive .zip à distribuer pour un module : version étudiant (par défaut) ou formateur.

Usage (depuis n'importe où) :
    python scripts/_build/archive.py linux1 --slides 01 --tp 1          # jour 1 : intro + TP1
    python scripts/_build/archive.py linux1 --slides 01 --tp 1 2        # jour 2 : + TP2
    python scripts/_build/archive.py linux1                             # tout le module
    python scripts/_build/archive.py linux1 --tp 1 2 bonus --formateur  # + slides complètes, HTML, corrigés
    python scripts/_build/archive.py linux1 --tp 1 2 --corrections      # + corrections étudiant (*.correction.md)
    python scripts/_build/archive.py asm_x86 --tp 1a                    # TP découpé en séances : tp-01a-…, tp-01b-…

Contenu de l'archive étudiant :
    slides/NN-*.pdf         version étudiant des slides (diapos <!-- formateur --> retirées)
    tp/tp-NN-*.pdf          sujets seuls, jamais les corrigés ; en Word SEUL (.docx) si le sujet porte « docx: true »
    tp/tp-NN-*.memo.pdf     fiche mémo remise avec ce TP (tp-NN-sujet.memo.md), s'il y en a une
    tp/fichiers/tp-NN/      fichiers fournis avec le TP (modules/<module>/assets/tp-NN/)
    cadre-pedagogique.pdf   si le module en a un
    memo-virtualbox.pdf     et les autres documents de modules/commun/, sauf « commun: false » dans module.yaml
L'archive formateur ajoute : slides complètes (PDF + HTML avec notes), corrigés (*.solution.pdf)
et slides de correction à projeter (slides/tp-NN-*.solution.md → tp/corriges/*.slides.pdf|html).

Refus : tout document sélectionné contenant un encadré « ::: a-completer » bloque l'archive.
Les PDF absents ou plus anciens que leur source sont régénérés (build.py, slides.py) ;
--reconstruire force tout. Sortie : dist/archives/<module>-<etudiant|formateur>-<date>.zip
"""

import argparse
import datetime
import re
import subprocess
import sys
import zipfile
from pathlib import Path

from build import A_COMPLETER, BUILD, DIST, REPO, read_metadata

PY = sys.executable


def main() -> None:
    sys.stdout.reconfigure(encoding='utf-8')
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('module', help='nom du dossier dans modules/ (ex. linux1)')
    parser.add_argument('--slides', nargs='+', metavar='NN', help='numéros des decks (ex. 01 02) ; défaut : tous')
    parser.add_argument('--tp', nargs='+', metavar='N', help='numéros des TP (ex. 1 2 noel bonus) ; défaut : tous')
    parser.add_argument('--formateur', action='store_true', help='archive formateur : slides complètes, HTML, corrigés')
    parser.add_argument('--corrections', action='store_true', help='ajoute les corrections étudiant (*.correction.md) des TP choisis')
    parser.add_argument('--sans-commun', action='store_true', help='ne pas inclure les documents de modules/commun/')
    parser.add_argument('--reconstruire', action='store_true', help='régénérer tous les PDF, même à jour')
    args = parser.parse_args()

    module = REPO / 'modules' / args.module
    if not module.is_dir():
        sys.exit(f'Module introuvable : {module}')

    decks = selection(sorted((module / 'slides').glob('[0-9][0-9]-*.md')), args.slides, r'^(\d\d)-', 'deck')
    sujets = [p for p in sorted((module / 'tp').glob('tp-*.md')) if p.name.count('.') == 1]   # ni .solution ni .correction
    # « 1 » → tp-01-…, « 1a » → tp-01a-… (TP découpé en séances), « bonus », « noel »
    sujets = selection(sujets, [re.sub(r'^(\d)([a-z]?)$', r'0\1\2', n) for n in args.tp] if args.tp else None,
                       r'^tp-(\d\d[a-z]?|bonus|noel)-', 'TP')
    documents = [p for p in [module / 'cadre-pedagogique.md'] if p.exists()]
    reglages = module / 'module.yaml'
    meta = read_metadata(reglages.read_text(encoding='utf-8')) if reglages.exists() else {}
    if not args.sans_commun and meta.get('commun', 'true').lower() != 'false':
        documents += sorted((REPO / 'modules' / 'commun').glob('*.md'))   # racine seulement : les sous-dossiers (ctfd/…) sont des notes formateur

    corriges = [c for s in sujets if (c := s.with_name(s.stem + '.solution.md')).exists()] if args.formateur else []
    if args.formateur:   # slides de correction à projeter (slides/tp-NN-*.solution.md)
        corriges += [c for s in sujets if (c := module / 'slides' / f'{s.stem}.solution.md').exists()]
    corrections = [c for s in sujets if (c := s.with_name(s.stem + '.correction.md')).exists()] if args.corrections else []
    memos = {s: m for s in sujets if (m := s.with_name(s.stem + '.memo.md')).exists()}
    controle_a_completer(decks + sujets + list(memos.values()) + corriges + corrections + documents)   # avant tout rendu : on échoue vite

    contenu: list[tuple[Path, str]] = []   # (PDF généré, chemin dans l'archive)
    for deck in decks:
        if args.formateur:
            contenu.append((rendre_slides(deck, '', 'pdf', args.reconstruire), f'slides/{deck.stem}.pdf'))
            contenu.append((rendre_slides(deck, '', 'html', args.reconstruire), f'slides/{deck.stem}.html'))
        else:
            contenu.append((rendre_slides(deck, '.etudiant', 'pdf', args.reconstruire), f'slides/{deck.stem}.pdf'))
    for sujet in sujets:
        # « docx: true » dans l'en-tête : les étudiants reçoivent le Word à remplir, sans le PDF qui ferait doublon.
        if args.formateur or not veut_docx(sujet):
            contenu.append((rendre_doc(sujet, args.reconstruire), f'tp/{sujet.stem}.pdf'))
        if veut_docx(sujet):
            contenu.append((rendre_doc(sujet, args.reconstruire, 'docx'), f'tp/{sujet.stem}.docx'))
        if sujet in memos:     # fiche mémo remise avec ce TP
            contenu.append((rendre_doc(memos[sujet], args.reconstruire), f'tp/{memos[sujet].stem}.pdf'))
        corrige = sujet.with_name(sujet.stem + '.solution.md')
        if args.formateur and corrige.exists():
            contenu.append((rendre_doc(corrige, args.reconstruire), f'tp/corriges/{corrige.stem}.pdf'))
        # Slides de correction à projeter : slides/tp-NN-*.solution.md, archive formateur seulement
        projection = module / 'slides' / f'{sujet.stem}.solution.md'
        if args.formateur and projection.exists():
            contenu.append((rendre_slides(projection, '', 'pdf', args.reconstruire), f'tp/corriges/{projection.stem}.slides.pdf'))
            contenu.append((rendre_slides(projection, '', 'html', args.reconstruire), f'tp/corriges/{projection.stem}.slides.html'))
        # Fichiers fournis aux étudiants pour ce TP : modules/<module>/assets/tp-NN/ (ou tp-noel/, tp-bonus/)
        prefixe = '-'.join(sujet.name.split('-')[:2])
        dossier = module / 'assets' / prefixe
        if dossier.is_dir():
            for f in sorted(x for x in dossier.rglob('*') if x.is_file()):
                contenu.append((f, f'tp/fichiers/{prefixe}/{f.relative_to(dossier).as_posix()}'))
    for correction in corrections:
        contenu.append((rendre_doc(correction, args.reconstruire), f'tp/corrections/{correction.stem}.pdf'))
    for doc in documents:
        contenu.append((rendre_doc(doc, args.reconstruire), f'{doc.stem}.pdf'))

    if not args.formateur:
        controle_etudiant(contenu)

    version = 'formateur' if args.formateur else 'etudiant'
    racine = f'{args.module}-{version}'
    sortie = DIST / 'archives' / f'{racine}-{datetime.date.today():%Y-%m-%d}.zip'
    sortie.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(sortie, 'w', zipfile.ZIP_DEFLATED) as z:
        for fichier, nom in contenu:
            z.write(fichier, f'{racine}/{nom}')
    print(f'\nArchive {version} : {sortie.relative_to(REPO)}')
    for _, nom in contenu:
        print(f'  {racine}/{nom}')


def selection(fichiers: list[Path], voulus: list[str] | None, motif: str, quoi: str) -> list[Path]:
    """Garde les fichiers dont le numéro (capturé par motif) est demandé ; tous si rien n'est demandé."""
    if voulus is None:
        return fichiers
    numeros = {re.match(motif, f.name).group(1): f for f in fichiers if re.match(motif, f.name)}
    absents = [v for v in voulus if v not in numeros]
    if absents:
        sys.exit(f'{quoi} introuvable(s) : {", ".join(absents)} (disponibles : {", ".join(numeros) or "aucun"})')
    return [numeros[v] for v in voulus]


def a_jour(sortie: Path, source: Path, forcer: bool) -> bool:
    return not forcer and sortie.exists() and sortie.stat().st_mtime >= source.stat().st_mtime


def rendre_doc(source: Path, forcer: bool, fmt: str = 'pdf') -> Path:
    sortie = DIST / source.parent.relative_to(REPO) / f'{source.stem}.{fmt}'
    if not a_jour(sortie, source, forcer):
        lancer([PY, str(BUILD / 'build.py'), str(source), *(['--docx'] if fmt == 'docx' else [])])
    return verifier(sortie)


def veut_docx(source: Path) -> bool:
    """Le document demande-t-il une version Word (« docx: true » dans son en-tête YAML) ?"""
    entete = source.read_text(encoding='utf-8').split('\n---', 1)[0]
    return re.search(r'^docx:\s*["\']?true\b', entete, re.MULTILINE) is not None


def rendre_slides(deck: Path, suffixe: str, fmt: str, forcer: bool) -> Path:
    sortie = DIST / deck.parent.relative_to(REPO) / f'{deck.stem}{suffixe}.{fmt}'
    if not a_jour(sortie, deck, forcer):
        options = (['--etudiant'] if suffixe else []) + (['--html'] if fmt == 'html' else [])
        lancer([PY, str(BUILD / 'slides.py'), str(deck), *options])
    return verifier(sortie)


def lancer(commande: list[str]) -> None:
    print('→', ' '.join(Path(c).name if i < 2 else str(Path(c).relative_to(REPO)) if Path(c).is_absolute() else c
                         for i, c in enumerate(commande)))
    if subprocess.run(commande).returncode != 0:
        sys.exit('Échec du rendu : archive non créée.')


def verifier(sortie: Path) -> Path:
    if not sortie.exists():
        sys.exit(f'Fichier attendu absent après le rendu : {sortie}')
    return sortie


def controle_a_completer(sources: list[Path]) -> None:
    """Refuse l'archive tant qu'un document inclus contient un encadré « à compléter » (même règle que build.py --final)."""
    restes = []
    for src in sources:
        texte = src.read_text(encoding='utf-8')
        for m in A_COMPLETER.finditer(texte):
            restes.append(f'  {src.relative_to(REPO)}:{texte.count(chr(10), 0, m.start()) + 1}')
    if restes:
        print('[ERREUR] encadrés « à compléter » dans des documents de l\'archive :', *restes, sep='\n')
        sys.exit('Compléter ou supprimer ces encadrés (ou retirer le document de la sélection) : archive non créée.')


def controle_etudiant(contenu: list[tuple[Path, str]]) -> None:
    """Garde-fou : jamais de corrigé ni de slides complètes dans l'archive étudiant."""
    for fichier, nom in contenu:
        if '.solution' in fichier.name or 'corriges/' in nom or (nom.startswith('tp/fichiers/') and 'solution' in nom.lower()):
            sys.exit(f'Corrigé dans l\'archive étudiant : {fichier.name}')
        if nom.startswith('slides/') and not fichier.name.endswith('.etudiant.pdf'):
            sys.exit(f'Slides non « étudiant » dans l\'archive étudiant : {fichier.name}')


if __name__ == '__main__':
    main()

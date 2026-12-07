"""Génère un support ELIDEN (HTML autonome + PDF) depuis ses sources Markdown.

Deux formes de document :
  - un fichier .md seul, avec son en-tête YAML (TP, TD, évaluation, corrigé…) ;
  - un dossier contenant metadata.yaml et des chapitres NN-*.md (support de cours long).

Les métadonnées communes (école/client, logo du client, année, module…) viennent des fichiers
module.yaml trouvés en remontant depuis le document jusqu'à la racine du dépôt : le plus proche l'emporte,
et l'en-tête du document l'emporte sur tout.

Usage (depuis n'importe où) :
    python scripts/_build/build.py modules/linux1/tp/tp-01-shell.md           # HTML + PDF
    python scripts/_build/build.py modules/linux1/tp/tp-01-shell.solution.md  # corrigé
    python scripts/_build/build.py modules/linux1/supports/cours              # dossier de chapitres
    python scripts/_build/build.py modules/linux1/tp/*.md                     # plusieurs à la suite
    options : --html (HTML seul, relecture rapide)  --docx (en plus)  --final (refuse les « à compléter »)

Prérequis : pandoc dans le PATH, Google Chrome ou Microsoft Edge installé (rendu PDF).
Les fichiers produits vont dans dist/, en reproduisant l'arborescence des sources.
"""

import argparse
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

BUILD = Path(__file__).resolve().parent
REPO = BUILD.parent.parent
DIST = REPO / 'dist'
LOGO = BUILD / 'eliden-logo-inverse.png'  # la couverture et le bandeau sont sur fond bleu nuit

# Chapitre 00 : placé avant le sommaire, non numéroté (avant-propos, consignes…).
FRONT_MATTER_GLOB = '00-*.md'
CHAPTERS_GLOB = '[0-9][0-9]-*.md'

BROWSERS = [
    r'C:\Program Files\Google\Chrome\Application\chrome.exe',
    r'C:\Program Files (x86)\Google\Chrome\Application\chrome.exe',
    r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe',
    r'C:\Program Files\Microsoft\Edge\Application\msedge.exe',
    'google-chrome',
    'chromium',
    'msedge',
]

# Encadrés laissés volontairement dans les sources tant qu'une info manque.
A_COMPLETER = re.compile(r'^:::+\s*\{?\s*\.?a-completer\b', re.MULTILINE)


def main() -> None:
    # Console Windows : forcer l'UTF-8 pour les accents des messages.
    sys.stdout.reconfigure(encoding='utf-8')
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('documents', nargs='+', help='fichier .md ou dossier (metadata.yaml + NN-*.md)')
    parser.add_argument('--html', action='store_true', help='HTML seul, sans PDF')
    parser.add_argument('--docx', action='store_true', help='produit aussi un .docx')
    parser.add_argument('--final', action='store_true', help='échoue s\'il reste des encadrés « à compléter »')
    args = parser.parse_args()

    if shutil.which('pandoc') is None:
        sys.exit('[ERREUR] pandoc introuvable dans le PATH.')

    for doc in args.documents:
        build(Path(doc).resolve(), args)


def build(source: Path, args: argparse.Namespace) -> None:
    if source.is_dir():
        root = source
        meta_file = root / 'metadata.yaml'
        if not meta_file.is_file():
            sys.exit(f'[ERREUR] {meta_file} introuvable.')
        own_meta = read_metadata(meta_file.read_text(encoding='utf-8'))
        front = sorted(root.glob(FRONT_MATTER_GLOB))
        chapters = sorted(p for p in root.glob(CHAPTERS_GLOB) if p not in front)
        if not chapters:
            sys.exit(f'[ERREUR] aucun chapitre {CHAPTERS_GLOB} dans {root}.')
        default_name, default_toc, default_classe = root.name, 'true', ''
    elif source.is_file() and source.suffix == '.md':
        root = source.parent
        meta_file = None
        own_meta = read_metadata(front_matter(source))
        front, chapters = [], [source]
        # Un fichier seul = TP, TD, évaluation : bandeau compact plutôt que pleine page de couverture.
        default_name, default_toc, default_classe = source.stem, 'false', 'compact'
    else:
        sys.exit(f'[ERREUR] {source} : ni un fichier .md ni un dossier.')

    # module.yaml du plus général (racine) au plus proche, puis le document lui-même.
    module_files = module_yamls(root)
    meta = {}
    for f in module_files:
        meta.update(read_metadata(f.read_text(encoding='utf-8')))
    meta.update(own_meta)

    basename = meta.get('fichier') or default_name
    sommaire = meta.get('sommaire', default_toc).lower() != 'false'
    want_docx = args.docx or meta.get('docx', 'false').lower() == 'true'
    dist = DIST / root.relative_to(REPO)
    dist.mkdir(parents=True, exist_ok=True)

    print(f'{meta.get("title", basename)} : {len(chapters)} fichier(s)')
    check_a_completer(front + chapters, root, strict=args.final)

    common = []
    for f in module_files:
        common += ['--metadata-file', f]
    if meta_file:
        common += ['--metadata-file', meta_file]
    common += ['--lua-filter', BUILD / 'typographie.lua']

    # Valeurs calculées : -M l'emporte sur l'en-tête du document, on ne l'utilise que pour ce qui doit être résolu.
    computed = ['--metadata', f'logo={rel(LOGO, root)}']
    client_logo = meta.get('client-logo')
    if client_logo:
        path = (REPO / client_logo)
        if path.is_file():
            computed += ['--metadata', f'client-logo={rel(path, root)}']
        else:
            print(f'[ATTENTION] logo client introuvable : {client_logo} (chemin depuis la racine du dépôt)')
            computed += ['--metadata', 'client-logo=']
    if 'classe' not in meta and default_classe:
        computed += ['--metadata', f'classe={default_classe}']

    html = dist / f'{basename}.html'
    with tempfile.TemporaryDirectory() as tmp:
        extra = []
        if front:
            front_html = Path(tmp) / 'avant-propos.html'
            pandoc(root, *front, '--lua-filter', BUILD / 'typographie.lua',
                   '--section-divs', '-t', 'html5', '-o', front_html)
            extra += ['--include-before-body', front_html]
        if sommaire:
            extra += ['--toc', '--toc-depth=2']
        pandoc(
            root,
            *chapters,
            *common,
            *computed,
            '--template', BUILD / 'template.html',
            '--css', rel(BUILD / 'style.css', root),
            *extra,
            *(['--number-sections'] if meta.get('numerotation', 'true').lower() != 'false' else []),
            '--section-divs',
            # Sans ça, pandoc replie le titre et casse le pied de page généré dans le template.
            '--wrap=none',
            '--standalone', '--embed-resources',
            '-t', 'html5',
            '-o', html,
        )
    print(f'  HTML : {html.relative_to(REPO)}')

    if not args.html:
        pdf = dist / f'{basename}.pdf'
        print_pdf(html, pdf)
        print(f'  PDF  : {pdf.relative_to(REPO)}')

    if want_docx:
        docx = dist / f'{basename}.docx'
        docx_args = ['--toc', '--toc-depth=2'] if sommaire else []
        reference = BUILD / 'reference.docx'
        if reference.is_file():
            docx_args += ['--reference-doc', reference]
        # docx.lua traduit les blocs de la charte (zones de réponse, encadrés…) en styles du modèle.
        pandoc(root, *front, *chapters, *common, '--lua-filter', BUILD / 'docx.lua', *docx_args, '-o', docx)
        finaliser_docx(docx, meta)
        print(f'  DOCX : {docx.relative_to(REPO)}')


def finaliser_docx(docx: Path, meta: dict[str, str]) -> None:
    """En-tête (logo ELIDEN) et pied de page (titre · client · année · version · ©, n° de page) du .docx."""
    try:
        from docx import Document
        from docx.enum.text import WD_TAB_ALIGNMENT
        from docx.oxml import OxmlElement
        from docx.oxml.ns import qn
        from docx.shared import Cm
    except ImportError:
        print('[ATTENTION] python-docx absent (pip install python-docx) : .docx sans en-tête ni pied de page.')
        return
    doc = Document(str(docx))
    section = doc.sections[0]
    if section.page_width is None:                      # modèle sans format de page : A4, marges de 2 cm
        section.page_width, section.page_height = Cm(21), Cm(29.7)
        section.left_margin = section.right_margin = Cm(2)
    largeur = section.page_width - section.left_margin - section.right_margin

    entete = section.header.paragraphs[0]
    entete.add_run().add_picture(str(BUILD / 'eliden-logo.png'), height=Cm(0.85))

    version = meta.get('version')
    droits = meta.get('droits-court')
    texte = ' · '.join(x for x in (meta.get('title'), meta.get('client'), meta.get('annee'),
                                   f'v{version}' if version else None, f'© {droits}' if droits else None) if x)
    pied = section.footer.paragraphs[0]
    pied.paragraph_format.tab_stops.add_tab_stop(largeur, WD_TAB_ALIGNMENT.RIGHT)
    pied.add_run(texte + '\t')
    for genre, contenu in (('begin', None), (None, 'PAGE'), ('end', None)):   # champ « numéro de page »
        run = pied.add_run()._r
        if genre:
            champ = OxmlElement('w:fldChar')
            champ.set(qn('w:fldCharType'), genre)
        else:
            champ = OxmlElement('w:instrText')
            champ.text = contenu
        run.append(champ)
    doc.save(str(docx))


def module_yamls(start: Path) -> list[Path]:
    """module.yaml de la racine du dépôt jusqu'à start (ordre : général → particulier)."""
    found = []
    for d in [start, *start.parents]:
        if (d / 'module.yaml').is_file():
            found.append(d / 'module.yaml')
        if d == REPO:
            break
    return found[::-1]


def front_matter(path: Path) -> str:
    text = path.read_text(encoding='utf-8')
    match = re.match(r'^---\s*\n(.*?)\n(?:---|\.\.\.)\s*\n', text, re.DOTALL)
    return match.group(1) if match else ''


def check_a_completer(files: list[Path], root: Path, strict: bool) -> None:
    """Liste les encadrés « à compléter » restants ; bloque la production si --final."""
    found = []
    for path in files:
        text = path.read_text(encoding='utf-8')
        for match in A_COMPLETER.finditer(text):
            line = text.count('\n', 0, match.start()) + 1
            found.append(f'  {path.relative_to(root)}:{line}')
    if not found:
        return
    print(f'[ATTENTION] {len(found)} encadré(s) « à compléter » restant(s) :')
    print('\n'.join(found))
    if strict:
        sys.exit('[ERREUR] --final : compléter ou supprimer ces encadrés avant de produire la version définitive.')


def read_metadata(text: str) -> dict[str, str]:
    """Lit les clés simples de premier niveau (clé: valeur) ; suffisant sans dépendre de PyYAML."""
    meta = {}
    # clé: "valeur"  |  clé: valeur  — commentaire « # … » en fin de ligne ignoré.
    pattern = r'^([A-Za-z_-]+):[ \t]*(?:"([^"\n]*)"|\'([^\'\n]*)\'|([^#\n]*?))[ \t]*(?:#.*)?$'
    for match in re.finditer(pattern, text, re.MULTILINE):
        meta[match.group(1)] = (match.group(2) or match.group(3) or match.group(4) or '').strip()
    return meta


def rel(path: Path, root: Path) -> str:
    # Chemins relatifs au dossier de travail de pandoc et en « / » : embarqués sans souci sous Windows.
    return Path(os.path.relpath(path, root)).as_posix()


def pandoc(root: Path, *args) -> None:
    # Lancé depuis le dossier du document : les chemins d'images relatifs des sources se résolvent.
    result = subprocess.run(['pandoc', *map(str, args)], cwd=root)
    if result.returncode != 0:
        sys.exit('[ERREUR] pandoc a échoué, voir le message ci-dessus.')


def print_pdf(html: Path, pdf: Path) -> None:
    browser = next((b for b in BROWSERS if Path(b).is_file() or shutil.which(b)), None)
    if browser is None:
        sys.exit('[ERREUR] Chrome ou Edge introuvable : impossible de produire le PDF (relancer avec --html).')

    with tempfile.TemporaryDirectory() as profile:
        # Profil jetable : évite le conflit avec un navigateur déjà ouvert.
        # Le budget de temps virtuel laisse les polices et images se charger avant l'impression.
        subprocess.run([
            browser,
            '--headless=new',
            '--disable-gpu',
            f'--user-data-dir={profile}',
            '--no-pdf-header-footer',
            '--generate-pdf-document-outline',
            '--virtual-time-budget=10000',
            f'--print-to-pdf={pdf}',
            html.as_uri(),
        ], check=True, capture_output=True)

    if not pdf.is_file():
        sys.exit('[ERREUR] Le navigateur n\'a pas produit de PDF.')


if __name__ == '__main__':
    main()

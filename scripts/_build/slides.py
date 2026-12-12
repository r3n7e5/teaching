"""Génère des slides Marp (PDF par défaut) avec le thème ELIDEN.

Le thème marp-eliden.css est complété à la volée : polices et logos embarqués (data URI), pied de page
« ELIDEN · client · année » et logo du client lus dans les module.yaml (comme build.py) et l'en-tête du deck.

Usage (depuis n'importe où) :
    python scripts/_build/slides.py modules/linux1/slides/01-introduction.md     # PDF
    python scripts/_build/slides.py modules/linux1/slides/*.md --html            # HTML seul (présentation)
    python scripts/_build/slides.py modules/linux1/slides/01-introduction.md --pptx
    python scripts/_build/slides.py modules/linux1/slides/01-introduction.md --etudiant   # version à distribuer

Version étudiant : les diapos qui contiennent le commentaire <!-- formateur --> sont retirées
(présentation personnelle, solutions…). Fichier produit : <deck>.etudiant.<format>.

En-tête du deck : marp: true, theme: eliden, paginate: true (+ client/annee pour surcharger module.yaml).
Prérequis : Node (npx), Chrome ou Edge. Sortie dans dist/, comme build.py.
"""

import argparse
import base64
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from build import BUILD, DIST, REPO, front_matter, module_yamls, read_metadata

MARP = '@marp-team/marp-cli@4.1.2'  # version figée : rendu reproductible
THEME = BUILD / 'marp-eliden.css'
LOGO = BUILD / 'eliden-logo-inverse.png'

# Couverture : position du logo client (en haut à droite) et hauteur de la zone.
CLIENT_TOP, CLIENT_H, MARGE = 44, 76, 80


def main() -> None:
    sys.stdout.reconfigure(encoding='utf-8')
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('decks', nargs='+', help='fichier(s) .md Marp')
    group = parser.add_mutually_exclusive_group()
    group.add_argument('--html', action='store_true', help='HTML seul (présentation dans le navigateur)')
    group.add_argument('--pptx', action='store_true', help='PowerPoint (diapos en images, non éditables)')
    parser.add_argument('--etudiant', action='store_true', help='retire les diapos marquées <!-- formateur -->')
    args = parser.parse_args()

    npx = shutil.which('npx')
    if npx is None:
        sys.exit('[ERREUR] npx introuvable : installer Node.js.')

    fmt = 'html' if args.html else 'pptx' if args.pptx else 'pdf'
    for deck in args.decks:
        render(Path(deck).resolve(), fmt, npx, args.etudiant)


MARQUE_FORMATEUR = '<!-- formateur -->'


def version_etudiant(texte: str) -> tuple[str, int]:
    """Retire les diapos marquées <!-- formateur --> ; les `---` dans les blocs de code sont ignorés."""
    lignes = texte.split('\n')
    debut = 0
    if lignes and lignes[0].strip() == '---':          # en-tête YAML : conservé tel quel
        debut = next(i for i in range(1, len(lignes)) if lignes[i].strip() == '---') + 1
    diapos, courante, dans_code = [], [], False
    for ligne in lignes[debut:]:
        if ligne.lstrip().startswith('```'):
            dans_code = not dans_code
        if ligne.strip() == '---' and not dans_code:
            diapos.append(courante)
            courante = []
        else:
            courante.append(ligne)
    diapos.append(courante)
    gardees = [d for d in diapos if not any(MARQUE_FORMATEUR in ligne for ligne in d)]
    corps = '\n---\n'.join('\n'.join(d) for d in gardees)
    return '\n'.join(lignes[:debut]) + '\n' + corps, len(diapos) - len(gardees)


def render(deck: Path, fmt: str, npx: str, etudiant: bool = False) -> None:
    if not deck.is_file():
        sys.exit(f'[ERREUR] {deck} introuvable.')
    meta = {}
    for f in module_yamls(deck.parent):
        meta.update(read_metadata(f.read_text(encoding='utf-8')))
    meta.update(read_metadata(front_matter(deck)))

    suffixe = '.etudiant' if etudiant else ''
    out = DIST / deck.parent.relative_to(REPO) / f'{deck.stem}{suffixe}.{fmt}'
    out.parent.mkdir(parents=True, exist_ok=True)

    texte = deck.read_text(encoding='utf-8')
    if etudiant:
        texte, retirees = version_etudiant(texte)
        print(f'  version étudiant : {retirees} diapo(s) formateur retirée(s)')
    texte += diapo_droits(meta)
    # Copie temporaire à côté du deck : les chemins relatifs des images restent valides.
    source = deck.with_name(f'.{deck.stem}{suffixe}.rendu.md')
    source.write_text(texte, encoding='utf-8')
    try:
        _marp(source, out, fmt, npx, meta)
    finally:
        source.unlink(missing_ok=True)
    print(f'{meta.get("title", deck.stem)}\n  {fmt.upper():4} : {out.relative_to(REPO)}')


def diapo_droits(meta: dict[str, str]) -> str:
    """Dernière diapo « Avez-vous des questions ? », avec la mention de droits en petit en bas
    si module.yaml définit droits-titulaire."""
    titulaire = meta.get('droits-titulaire')
    droits = ''
    if titulaire:
        annee = f"{meta['annee']} " if meta.get('annee') else ''
        droits = ('<div class="droits">\n\n'
                  f'**© {annee}{titulaire}.** Tous droits réservés, sauf mentions contraires. '
                  f"{meta.get('droits-mention', '')}\n\n</div>\n")
    return ('\n\n---\n\n<!-- _class: fin -->\n<!-- _paginate: skip -->\n\n'
            f'# Avez-vous des questions ?\n\n{droits}')


def _marp(deck: Path, out: Path, fmt: str, npx: str, meta: dict[str, str]) -> None:
    with tempfile.TemporaryDirectory() as tmp:
        theme = Path(tmp) / 'eliden.css'
        theme.write_text(build_theme(meta), encoding='utf-8')
        cmd = [npx, '-y', MARP, str(deck), '--theme', str(theme), '--html', '--allow-local-files',
               f'--{fmt}', '-o', str(out),
               '--no-stdin']   # sinon Marp attend la fin de l'entrée standard et se bloque hors d'un terminal
        out.unlink(missing_ok=True)
        # npx échoue parfois sans rien afficher (cache npm encore verrouillé), ou Marp reste bloqué
        # sans rien produire : délai de 2 min par tentative, puis nouvel essai.
        # Sortie dans un fichier, pas dans un tube : sous Windows, Chrome (petit-enfant) garde le tube ouvert
        # et Python attendrait sa fermeture indéfiniment.
        journal = ''
        for _ in range(3):
            with tempfile.TemporaryFile() as log:
                proc = subprocess.Popen(cmd, stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT)
                try:
                    code = proc.wait(timeout=120)
                except subprocess.TimeoutExpired:
                    tuer_arborescence(proc)
                    print('  Marp bloqué depuis 2 min : nouvel essai.')
                    continue
                log.seek(0)
                journal = log.read().decode('utf-8', errors='replace')
            if code == 0 and out.is_file():
                break
        else:
            print(journal)
            sys.exit('[ERREUR] Marp a échoué, voir le message ci-dessus.')


def tuer_arborescence(proc: subprocess.Popen) -> None:
    """Arrête npx et tout ce qu'il a lancé (node, Chrome)."""
    if sys.platform == 'win32':
        subprocess.run(['taskkill', '/T', '/F', '/PID', str(proc.pid)], capture_output=True)
    else:
        proc.kill()
    proc.wait()


def build_theme(meta: dict[str, str]) -> str:
    css = THEME.read_text(encoding='utf-8')
    # Polices embarquées : le thème est copié ailleurs, les chemins relatifs ne tiendraient pas.
    css = re.sub(r'url\("(fonts/[^"]+)"\)', lambda m: f'url("{data_uri(BUILD / m.group(1))}")', css)

    pied = ' · '.join(x for x in ('ELIDEN', meta.get('client'), meta.get('annee')) if x)
    if meta.get('version'):                       # « version: "1.0" » dans l'en-tête du deck
        pied += f" · v{meta['version']}"
    if meta.get('droits-court'):
        pied = f'© {pied}'
    bas_couverture = ' · '.join(x for x in (meta.get('client'), meta.get('annee')) if x)
    css += '\n/* ---- Généré par slides.py ---- */\n'
    css += f'section::before {{ content: {css_string(pied)}; }}\n'
    css += titre_rule(meta, bas_couverture)
    return css


def titre_rule(meta: dict[str, str], texte: str) -> str:
    """Couverture : texte du bas + logos ELIDEN et client, placés avant les calques du thème.

    Les images sont écrites directement en data URI : passées par une variable CSS, Chrome invalidait
    tout l'arrière-plan."""
    layers = [f'url("{data_uri(LOGO)}") 80px 54px / auto 50px no-repeat']
    client_logo = meta.get('client-logo')
    if client_logo:
        path = REPO / client_logo
        if not path.is_file():
            print(f'[ATTENTION] logo client introuvable : {client_logo} (chemin depuis la racine du dépôt)')
        elif meta.get('client-logo-sans-cadre', 'false').lower() == 'true':
            layers.append(f'url("{data_uri(path)}") right {MARGE}px top {CLIENT_TOP}px / auto {CLIENT_H}px no-repeat')
        else:
            # Logo sur cartouche blanc, quelle que soit sa couleur.
            from PIL import Image
            with Image.open(path) as im:
                ratio = im.width / im.height
            pad = 12
            h = CLIENT_H - 2 * pad
            w = round(h * ratio)
            layers.append(f'url("{data_uri(path)}") right {MARGE + pad}px top {CLIENT_TOP + pad}px / {w}px {h}px no-repeat')
            layers.append(f'linear-gradient(#fff, #fff) right {MARGE}px top {CLIENT_TOP}px / {w + 2 * pad}px {CLIENT_H}px no-repeat')
    # Calques du thème (filet du bas + filigrane), repris de marp-eliden.css.
    theme_layers = re.search(r'section\.titre::before \{.*?background:\s*(.*?);\s*\}', THEME.read_text(encoding='utf-8'), re.S)
    layers.append(theme_layers.group(1).strip())
    return (f'section.titre::before {{ content: {css_string(texte)};\n  background: '
            + ',\n    '.join(layers) + '; }\n')


def data_uri(path: Path) -> str:
    mime = {'.woff2': 'font/woff2', '.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg',
            '.svg': 'image/svg+xml'}[path.suffix.lower()]
    return f'data:{mime};base64,{base64.b64encode(path.read_bytes()).decode()}'


def css_string(text: str) -> str:
    return '"' + text.replace('\\', '\\\\').replace('"', '\\"') + '"'


if __name__ == '__main__':
    main()

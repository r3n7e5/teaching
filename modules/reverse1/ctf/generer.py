"""Génère le mini CTF de rétro-ingénierie d'une année à partir de son fichier de configuration.

    python modules/reverse1/ctf/generer.py modules/reverse1/ctf/ctf-2026.toml

Deux épreuves, chacune avec un seul nom (programme, TP, catégorie CTFd) :
  - Meridian  (meridian/meridian.c, l'ancien EZ)        : six étapes, une saisie par étape ;
  - Osterval  (osterval/osterval.c, l'ancien KEYGENME)  : un compte et une licence, des contraintes à découvrir.

À partir de ctf-AAAA.toml (univers, réponses), le script :
  1. calcule les constantes et les DRAPEAUX de chaque épreuve, puis écrit leur secrets.h ;
  2. compile chaque épreuve pour chaque [[variante]] ;
  3. VÉRIFIE chaque binaire : les bonnes entrées affichent tous les drapeaux, les mauvaises s'arrêtent au
     bon endroit, et rien de secret n'est lisible dans le fichier ;
  4. écrit, pour le formateur, les réponses de l'année et les épreuves pour CTFd.

Un drapeau par étape : une empreinte SHA-256 (64 chiffres hexadécimaux), que le programme affiche dès que
l'étape est franchie. On suit la progression de chacun, étape par étape. Le drapeau est rangé chiffré dans
le binaire et déchiffré avec ce que l'étape vient de valider : forcer un saut affiche un drapeau faux.

Tout sort dans dist/modules/reverse1/ctf/<dossier>/ :
    binaires/     à distribuer aux étudiants (rien d'autre)
    formateur/    reponses-<épreuve>.md, ctfd.csv, <épreuve>/secrets.h : NE PAS DISTRIBUER

Les sources versionnés ne contiennent aucune réponse. Changer d'année = changer le .toml et relancer.
"""

import csv
import hashlib
import shutil
import subprocess
import sys
import tomllib
from pathlib import Path
from types import SimpleNamespace

ICI = Path(__file__).resolve().parent
REPO = ICI.parents[2]
NB = 6                      # étapes de Meridian
TAILLE_SAISIE = 30          # doit rester égal à TAILLE_SAISIE dans meridian.c
TAILLE_DRAPEAU = 64         # SHA-256 en hexadécimal


def erreur(message: str):
    sys.exit(f'[ERREUR] {message}')


# ---------- Commun aux épreuves ----------

def chiffrer(drapeau: str, graine: int) -> list[int]:
    """Xor avec le flux que le programme régénère à partir de ce que l'étape vient de valider."""
    res = []
    for octet in drapeau.encode('ascii'):
        graine = (graine * 1103515245 + 12345) & 0xFFFFFFFF
        res.append(octet ^ ((graine >> 16) & 0xFF))
    return res


def chaine_c(texte: str) -> str:
    if not texte.isascii():
        erreur(f'texte affiché par le programme avec un caractère non ASCII : {texte!r}')
    return '"' + texte.replace('\\', '\\\\').replace('"', '\\"').replace('\n', '\\n') + '"'


def tableau_c(octets) -> str:
    return '{' + ', '.join(f'0x{o:02x}' for o in octets) + '}'


def lancer(exe: Path, arguments: list[str], entree: str = '') -> str:
    return subprocess.run([str(exe), *arguments], input=entree, capture_output=True, text=True, timeout=20).stdout


def compiler(programme: str, source: Path, variante: dict, dossier_secrets: Path, sortie: Path) -> Path:
    compilateur = shutil.which(variante.get('compilateur', 'gcc'))
    if compilateur is None:
        erreur(f'compilateur introuvable : {variante.get("compilateur", "gcc")}')
    exe = sortie / f'{programme}{variante.get("suffixe", "")}.exe'
    commande = [compilateur, *variante['options'], '-I', str(dossier_secrets), str(source), '-o', str(exe)]
    resultat = subprocess.run(commande, capture_output=True, text=True)
    if resultat.returncode != 0 or not exe.is_file():
        print(resultat.stdout, resultat.stderr)
        erreur(f'la compilation de {exe.name} a échoué')
    return exe


OUTILS = SimpleNamespace(erreur=erreur, chiffrer=chiffrer, chaine_c=chaine_c, tableau_c=tableau_c, lancer=lancer)


# ---------- Meridian : les mêmes calculs que dans meridian.c ----------

def rand_msvcrt(graine: int) -> int:
    """Premier rand() après srand(graine) avec la bibliothèque C de Windows (msvcrt), utilisée par MinGW."""
    etat = (graine * 214013 + 2531011) & 0xFFFFFFFF
    return (etat >> 16) & 0x7FFF


def table_permutee(phrase: bytes) -> list[int]:
    table = list(range(256))
    for i in range(256):
        a = phrase[i % len(phrase)]
        table[i], table[a] = table[a], table[i]
    return table


def terme_suite(rang: int) -> int:
    courant = precedent = 0
    for i in range(rang):
        if i == 0:
            precedent = 0
        elif i == 1:
            courant = 1
        else:
            courant, precedent = courant + precedent, courant
    return courant


def empreinte(texte: str) -> int:
    h = 0
    for octet in texte.encode('ascii'):
        h = (h * 31 + octet) & 0xFFFFFFFF
    return h


def preparer(cfg: dict) -> dict:
    """Réponses, constantes et drapeaux de l'année."""
    v = [cfg[f'verrou{i}'] for i in range(NB)]

    r0 = v[0]['reponse']
    r1 = int(v[1]['reponse'])
    r2 = v[2]['reponse'].upper()
    cle2 = int(v[2]['cle'], 16)
    valeur2 = int(r2, 16)
    graine3 = valeur2                      # l'étape 3 réutilise la valeur trouvée à l'étape 2
    r3 = rand_msvcrt(graine3)
    r4 = v[4]['reponse']
    rang = int(v[5]['rang'])
    r5 = terme_suite(rang)
    reponses = [r0, str(r1), r2, str(r3), r4, str(r5)]

    # Garde-fous : ce que le programme impose à chaque saisie.
    for i, r in enumerate(reponses):
        if not r.isascii() or not r.isprintable():
            erreur(f'étape {i} : la réponse doit être en ASCII affichable ({r!r})')
        if len(r) > TAILLE_SAISIE - 2:
            erreur(f'étape {i} : réponse trop longue ({len(r)} caractères, {TAILLE_SAISIE - 2} au plus)')
    for i in (1, 3, 5):
        if len(reponses[i]) < 2:
            erreur(f'étape {i} : la réponse doit avoir au moins 2 chiffres ({reponses[i]})')
    if not (0 < valeur2 <= 0xFFFFFFFF) or len(r2) < 2:
        erreur('étape 2 : la réponse doit être un nombre hexadécimal de 2 à 8 chiffres')
    if len(r4) < 10:
        erreur('étape 4 : la phrase doit avoir au moins 10 caractères')

    # Un drapeau par étape, et la graine qui le déchiffre : la valeur numérique saisie, ou l'empreinte du texte.
    sel = cfg['sel']
    drapeaux = [hashlib.sha256(f'{sel}:{i}:{r}'.encode('utf-8')).hexdigest() for i, r in enumerate(reponses)]
    graines = [empreinte(r0), r1, valeur2, r3, empreinte(r4), r5]

    return {
        'reponses': reponses, 'drapeaux': drapeaux,
        'chiffres': [chiffrer(d, g) for d, g in zip(drapeaux, graines)],
        'masque2': valeur2 ^ cle2, 'cle2': cle2, 'graine3': graine3, 'rang': rang,
        'table': table_permutee(r4.encode('ascii')),
    }


def secrets_h(cfg: dict, c: dict) -> str:
    u = cfg['univers']
    v = [cfg[f'verrou{i}'] for i in range(NB)]
    lignes = [
        f'/* GENERE par generer.py pour {cfg["annee"]} : ne pas modifier, ne pas versionner, ne pas distribuer. */',
        f'#define INTRODUCTION {chaine_c(chr(10).join(u["introduction"]) + chr(10))}',
        f'#define ECHEC {chaine_c(chr(10) + u["echec"] + chr(10))}',
        f'#define VICTOIRE {chaine_c(u["victoire"] + chr(10))}',
        f'#define ETIQUETTE_DRAPEAU {chaine_c(u["etiquette_drapeau"])}',
        '#define INVITES {' + ', '.join(chaine_c(x['invite']) for x in v) + '}',
        '#define SUCCES {' + ', '.join(chaine_c(x['succes'] + '\n') for x in v) + '}',
        f'#define V0_ATTENDU {chaine_c(c["reponses"][0])}',
        f'#define V1_ATTENDU {c["reponses"][1]}u',
        f'#define V2_MASQUE 0x{c["masque2"]:08X}u',
        f'#define V2_CLE 0x{c["cle2"]:08X}u',
        f'#define V3_GRAINE 0x{c["graine3"]:08X}u',
        f'#define V4_TABLE {tableau_c(c["table"])}',
        f'#define V5_RANG {c["rang"]}u',
        f'#define TAILLE_DRAPEAU {TAILLE_DRAPEAU}',
        '#define DRAPEAUX {' + ', '.join(tableau_c(x) for x in c['chiffres']) + '}',
    ]
    return '\n'.join(lignes) + '\n'


def jouer(exe: Path, saisies: list[str]) -> str:
    return lancer(exe, [], '\n'.join(saisies) + '\n\n')


def verifier(exe: Path, cfg: dict, c: dict) -> None:
    drapeaux = c['drapeaux']
    sortie = jouer(exe, c['reponses'])
    for i, d in enumerate(drapeaux):
        if d not in sortie:
            erreur(f'{exe.name} : la bonne réponse de l\'étape {i} n\'affiche pas son drapeau')
    if cfg['univers']['victoire'] not in sortie:
        erreur(f'{exe.name} : pas de message de victoire avec les six bonnes réponses')
    for i in range(NB):                                  # une mauvaise réponse à chaque étape, tour à tour
        fausses = list(c['reponses'])
        fausses[i] = ('y' if fausses[i].startswith('x') else 'x') + fausses[i][1:]
        sortie = jouer(exe, fausses)
        if cfg['univers']['echec'] not in sortie:
            erreur(f'{exe.name} : l\'étape {i} accepte une mauvaise réponse')
        for j, d in enumerate(drapeaux):
            if (d in sortie) != (j < i):
                erreur(f'{exe.name} : mauvaise réponse à l\'étape {i}, drapeau {j} affiché à tort ou manquant')
    brut = exe.read_bytes()
    for i, d in enumerate(drapeaux):
        if d.encode('ascii') in brut:
            erreur(f'{exe.name} : le drapeau de l\'étape {i} est lisible en clair dans le binaire')


COMMENT = [
    "Fenêtre Strings, puis références croisées (X) depuis un message du programme : la chaîne comparée par `strncmp` est en clair.",
    "La constante rangée dans une variable locale, comparée au résultat de `atoi`. Touche H pour la lire en décimal.",
    "`strtoul(saisie, 16)`, puis `xor` avec `{cle}`, comparé à `{masque}` : réponse = `{masque}` ^ `{cle}`.",
    "`srand({graine})` puis `rand()` : point d'arrêt après l'appel à `rand`, lire `eax` (en décimal). La graine est la valeur trouvée à l'étape 2.",
    "Table 0…255 permutée : à chaque tour `i`, échange de la case `i` et de la case d'indice `saisie[i % longueur]`. Les premières cases de la table attendue contiennent donc les codes ASCII de la phrase, tant qu'aucun échange ne les déplace. On lit le début dans la table, on confirme au débogueur.",
    "Suite de Fibonacci : {rang} tours de boucle, soit le terme de rang {rang_fib}. À calculer, ou à lire au débogueur après la boucle.",
]


def reponses_md(cfg: dict, c: dict, exes: list[Path]) -> str:
    v = [cfg[f'verrou{i}'] for i in range(NB)]
    fmt = {'cle': f'0x{c["cle2"]:08X}', 'masque': f'0x{c["masque2"]:08X}', 'graine': f'0x{c["graine3"]:08X}',
           'rang': c['rang'], 'rang_fib': c['rang'] - 1}
    o = [f'# {cfg["univers"]["titre"]} — réponses {cfg["annee"]}', '',
         '> **Document formateur, généré** par `modules/reverse1/ctf/generer.py`. Ne pas distribuer, ne pas modifier :',
         f'> changer `{cfg["_fichier"]}` et relancer le script.', '',
         '## Réponses', '',
         '| Étape | Épreuve | Réponse à saisir | Comment la trouver |', '|---|---|---|---|']
    for i in range(NB):
        o.append(f'| {i} | {v[i]["nom"]} | `{c["reponses"][i]}` | {COMMENT[i].format(**fmt)} |')
    o += ['', '## Drapeaux', '',
          'Affichés par le programme à chaque étape franchie, à déposer sur la plateforme. '
          f'Chacun est l\'empreinte SHA-256 de `sel:numéro:réponse`, avec le sel `{cfg["sel"]}`.', '',
          '| Étape | Drapeau |', '|---|---|']
    for i in range(NB):
        o.append(f'| {i} | `{c["drapeaux"][i]}` |')
    o += ['', '## Indices gradués', '']
    for i in range(NB):
        o.append(f'**Étape {i} — {v[i]["nom"]}**')
        o += [f'{n}. {texte}' for n, texte in enumerate(v[i]['indices'], 1)]
        o.append('')
    o += ['## Binaires', '', '| Fichier | Compilation | Vérifié |', '|---|---|---|']
    for exe, var in zip(exes, cfg['variante']):
        o.append(f'| `{exe.name}` | {var["description"]} `{" ".join(var["options"])}` | oui |')
    o += ['', '**Dans CTFd** : chaîner les épreuves par prérequis, dans l\'ordre ci-dessus, et masquer les '
              'épreuves verrouillées. La suivante n\'apparaît qu\'une fois la précédente résolue : les étudiants '
              'ne doivent pas pouvoir compter les étapes sur la plateforme.',
          '', 'Vérification automatique de chaque binaire : les six bonnes réponses affichent les six drapeaux ; '
              'une mauvaise réponse à l\'étape n affiche les drapeaux précédents et aucun des suivants ; aucun '
              'drapeau n\'est lisible en clair dans le fichier.', '',
          'Chaque drapeau est rangé chiffré et déchiffré avec la réponse saisie : forcer un saut au débogueur '
          'affiche un drapeau faux, que la plateforme refuse.', '']
    return '\n'.join(o)


def epreuves(cfg: dict, c: dict) -> list[list]:
    """Lignes de ctfd.csv : une épreuve par étape, SANS numéro dans son nom."""
    ctfd = cfg['ctfd']
    v = [cfg[f'verrou{i}'] for i in range(NB)]
    programme = f'{cfg["programme"]}.exe'
    lignes = []
    for i in range(NB):
        indices = ' || '.join(f'[{ctfd["cout_indice"] * n} pts] {t}' for n, t in enumerate(v[i]['indices'], 1))
        lignes.append([v[i]['nom'], ctfd['categorie'],
                       f'{programme} : le système demande « {v[i]["invite"].strip(" :")} ». Franchissez cette '
                       f'étape, il affiche une empreinte de 64 caractères : déposez-la ici.',
                       ctfd['points'][i], 'standard', 'visible', c['drapeaux'][i], indices,
                       v[i - 1]['nom'] if i else ''])
    return lignes


# ---------- Programme principal ----------

def main() -> None:
    sys.stdout.reconfigure(encoding='utf-8')
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    sys.path.insert(0, str(ICI))
    import gen_osterval

    fichier = Path(sys.argv[1]).resolve()
    cfg = tomllib.loads(fichier.read_text(encoding='utf-8'))
    cfg['_fichier'] = fichier.name

    racine = REPO / 'dist' / 'modules' / 'reverse1' / 'ctf' / cfg['dossier']
    binaires, formateur = racine / 'binaires', racine / 'formateur'
    binaires.mkdir(parents=True, exist_ok=True)
    lignes_ctfd = []

    def produire(titre, programme, source, entete, verification, document, lignes):
        secrets = formateur / programme
        secrets.mkdir(parents=True, exist_ok=True)
        (secrets / 'secrets.h').write_text(entete, encoding='ascii', newline='\n')
        print(f'{titre} ({cfg["annee"]})')
        exes = []
        for variante in cfg['variante']:
            exe = compiler(programme, source, variante, secrets, binaires)
            verification(exe)
            exes.append(exe)
            print(f'  {exe.relative_to(REPO)} : compilé et vérifié')
        sortie = formateur / f'reponses-{programme}.md'
        sortie.write_text(document(exes), encoding='utf-8', newline='\n')
        print(f'  {sortie.relative_to(REPO)}')
        lignes_ctfd.extend(lignes)

    c = preparer(cfg)
    produire(cfg['univers']['titre'], cfg['programme'], ICI / 'meridian' / 'meridian.c', secrets_h(cfg, c),
             lambda exe: verifier(exe, cfg, c), lambda exes: reponses_md(cfg, c, exes), epreuves(cfg, c))

    o = cfg['osterval']
    k = gen_osterval.preparer(cfg, OUTILS)
    produire(o['titre'], o['programme'], ICI / 'osterval' / 'osterval.c', gen_osterval.secrets_h(cfg, k, OUTILS),
             lambda exe: gen_osterval.verifier(exe, cfg, k, OUTILS),
             lambda exes: gen_osterval.reponses_md(cfg, k, exes, OUTILS), gen_osterval.epreuves(cfg, k))

    # Colonnes de l'import CSV de CTFd, et prise en charge des prérequis : À VÉRIFIER selon la version installée.
    with (formateur / 'ctfd.csv').open('w', encoding='utf-8', newline='') as f:
        w = csv.writer(f)
        w.writerow(['name', 'category', 'description', 'value', 'type', 'state', 'flags', 'hints', 'prerequis'])
        w.writerows(lignes_ctfd)
    print(f'{(formateur / "ctfd.csv").relative_to(REPO)} : {len(lignes_ctfd)} épreuves')


if __name__ == '__main__':
    main()

"""Épreuve Osterval (l'ancien KEYGENME) : calcul des constantes, vérification et documents formateur.

Appelé par generer.py, qui fournit la compilation et les fonctions communes. Section [osterval] du .toml.

Le programme attend un compte de technicien et une licence, et vérifie des contraintes l'une après l'autre ;
chacune affiche une empreinte quand elle est satisfaite (un palier). La contrainte centrale n'est écrite nulle
part : la licence démêlée doit commencer par une valeur magique ET être le SHA-1 du compte, donc le SHA-1 du
compte doit lui-même commencer par cette valeur. Le générateur choisit la valeur magique pour qu'UN SEUL compte
de la forme imposée convienne, et le vérifie : la solution est unique, les empreintes sont fixes.
"""

import hashlib
from functools import reduce

NB = 4
CHIFFRES_COMPTE = 6


def compte_de(prefixe: str, n: int) -> str:
    return f'{prefixe}-{n:0{CHIFFRES_COMPTE}d}'


def preparer(cfg: dict, outils) -> dict:
    o = cfg['osterval']
    prefixe = o['prefixe']
    if len(prefixe) != 2 or not prefixe.isascii() or not prefixe.isalpha() or not prefixe.isupper():
        outils.erreur('osterval : le préfixe du compte doit faire deux lettres majuscules')
    cles = [int(x) for x in o['cles']]
    if not cles or any(not 0 < x < 256 for x in cles):
        outils.erreur('osterval : les clés du xor sont des octets non nuls')
    cle_unique = reduce(lambda a, b: a ^ b, cles)
    if cle_unique == 0:
        outils.erreur('osterval : les clés du xor s\'annulent, la licence ne serait pas brouillée')
    decalage = int(o['decalage_somme'])

    # Tous les comptes possibles : on retient le premier, à partir de compte_depart, dont le début du SHA-1
    # (la future valeur magique) n'est partagé par aucun autre.
    total = 10 ** CHIFFRES_COMPTE
    prefixes = {}
    for n in range(total):
        debut = hashlib.sha1(compte_de(prefixe, n).encode('ascii')).digest()[:3]
        prefixes[debut] = prefixes.get(debut, 0) + 1
    n = int(o['compte_depart']) % total
    for _ in range(total):
        compte = compte_de(prefixe, n)
        condense = hashlib.sha1(compte.encode('ascii')).digest()
        if prefixes[condense[:3]] == 1:
            break
        n = (n + 1) % total
    else:
        outils.erreur('osterval : aucun compte à valeur magique unique (changer le préfixe)')

    magie = int.from_bytes(condense[:3], 'big')
    somme = sum(compte.encode('ascii'))
    controle = (somme + decalage) & 0xFFFFFFFF
    claire = condense + bytes([controle & 0xFF])
    licence = bytes(x ^ cle_unique for x in claire).hex().upper()

    # Ce que chaque contrainte vient de valider : sert de graine pour déchiffrer l'empreinte du palier.
    graines = [
        (ord(prefixe[0]) << 16) | (ord(prefixe[1]) << 8) | ord('-'),
        magie,
        int.from_bytes(condense[3:7], 'big'),
        controle ^ (condense[19] << 24),
    ]
    canon = [f'{prefixe}-', f'{magie:06X}', compte, licence]
    empreintes = [hashlib.sha256(f'{cfg["sel"]}:{o["programme"]}:{i}:{c}'.encode('utf-8')).hexdigest()
                  for i, c in enumerate(canon)]
    return {
        'compte': compte, 'licence': licence, 'magie': magie, 'cles': cles, 'cle_unique': cle_unique,
        'decalage': decalage, 'somme': somme, 'condense': condense, 'prefixe': prefixe,
        'empreintes': empreintes,
        'chiffres': [outils.chiffrer(e, g) for e, g in zip(empreintes, graines)],
    }


def secrets_h(cfg: dict, c: dict, outils) -> str:
    o = cfg['osterval']
    p = o['palier']
    lignes = [
        f'/* GENERE par generer.py pour {cfg["annee"]} : ne pas modifier, ne pas versionner, ne pas distribuer. */',
        f'#define O_USAGE {outils.chaine_c(chr(10).join(o["usage"]) + chr(10))}',
        f'#define O_REFUS {outils.chaine_c(o["refus"] + chr(10))}',
        f'#define O_VALIDE {outils.chaine_c(o["valide"] + chr(10))}',
        f'#define O_ETIQUETTE {outils.chaine_c(o["etiquette"])}',
        '#define O_MESSAGES {' + ', '.join(outils.chaine_c(x['message'] + '\n') for x in p) + '}',
        f"#define O_PREFIXE_0 '{c['prefixe'][0]}'",
        f"#define O_PREFIXE_1 '{c['prefixe'][1]}'",
        f'#define O_CLES {outils.tableau_c(c["cles"])}',
        f'#define O_MAGIE 0x{c["magie"]:06X}u',
        f'#define O_DECALAGE 0x{c["decalage"]:02X}u',
        '#define TAILLE_EMPREINTE 64',
        '#define O_EMPREINTES {' + ', '.join(outils.tableau_c(x) for x in c['chiffres']) + '}',
    ]
    return '\n'.join(lignes) + '\n'


def verifier(exe, cfg: dict, c: dict, outils) -> None:
    o = cfg['osterval']
    e = c['empreintes']

    def essai(compte, licence, attendus, quoi):
        sortie = outils.lancer(exe, [compte, licence])
        for i, emp in enumerate(e):
            if (emp in sortie) != (i < attendus):
                outils.erreur(f'{exe.name} : {quoi} : palier {i} affiché à tort ou manquant')
        if (o['valide'] in sortie) != (attendus == NB):
            outils.erreur(f'{exe.name} : {quoi} : verdict inattendu')

    x = c['cle_unique']
    claire = c['condense'] + bytes([(c['somme'] + c['decalage']) & 0xFF])

    def brouiller(octets):
        return bytes(b ^ x for b in octets).hex()

    autre = compte_de(c['prefixe'], (int(c['compte'][3:]) + 1) % 10 ** CHIFFRES_COMPTE)
    essai(c['compte'], c['licence'], 4, 'bonne licence')
    essai(c['compte'], c['licence'].lower(), 4, 'bonne licence en minuscules')
    essai('ZZ-000000', c['licence'], 0, 'compte de mauvaise forme')
    essai(c['compte'], c['licence'][:-2], 0, 'licence trop courte')
    essai(c['compte'], '00' * 21, 1, 'mauvaise valeur magique')
    essai(autre, brouiller(claire[:3] + bytes(18)), 2, 'bonne valeur magique, mauvais compte')
    essai(autre, c['licence'], 2, 'bonne licence, mauvais compte')
    essai(c['compte'], brouiller(claire[:20] + bytes([claire[20] ^ 0xFF])), 3, 'mauvaise somme de contrôle')
    if o['usage'][0] not in outils.lancer(exe, []):
        outils.erreur(f'{exe.name} : pas de message d\'usage sans argument')
    brut = exe.read_bytes()
    for texte in (*e, c['compte'], c['licence']):
        if texte.encode('ascii') in brut:
            outils.erreur(f'{exe.name} : {texte[:12]}… est lisible en clair dans le binaire')


COMMENT = [
    "Tests en série au début de `main` : le compte fait 9 caractères, commence par `{prefixe}-` et finit par six chiffres ; la licence fait 42 chiffres hexadécimaux. N'importe quel compte de cette forme et n'importe quelle licence de 42 chiffres passent ce palier.",
    "La licence est décodée en 21 octets, puis chaque octet subit {nb} `xor` successifs ({cles}) : ils se réduisent à un seul `xor` par `0x{cle:02X}`. Les trois premiers octets démêlés doivent valoir `{magie}` : la licence doit commencer par `{debut}`.",
    "La fonction aux constantes `0x67452301`, `0xEFCDAB89`… est SHA-1. Les 20 premiers octets démêlés doivent être le SHA-1 du compte. Or ils commencent par `{magie}` (palier précédent) : il faut donc un compte dont le SHA-1 commence par `{magie}`. **Cette contrainte n'est écrite nulle part.** Un seul compte convient parmi le million possible : on le cherche par force brute.",
    "Le 21e octet démêlé est la somme des codes ASCII du compte, plus `0x{decalage:02X}`, modulo 256.",
]


def reponses_md(cfg: dict, c: dict, exes: list, outils) -> str:
    o = cfg['osterval']
    p = o['palier']
    fmt = {'prefixe': c['prefixe'], 'nb': len(c['cles']), 'cles': ', '.join(f'`0x{x:02X}`' for x in c['cles']),
           'cle': c['cle_unique'], 'magie': f'{c["magie"]:06X}', 'debut': c['licence'][:6],
           'decalage': c['decalage']}
    programme = f'{o["programme"]}.exe'
    r = [f'# {o["titre"]} — réponses {cfg["annee"]}', '',
         '> **Document formateur, généré** par `modules/reverse1/ctf/generer.py`. Ne pas distribuer, ne pas modifier :',
         f'> changer `{cfg["_fichier"]}` et relancer le script.', '',
         '## La solution', '',
         f'Un seul compte convient : **`{c["compte"]}`**, avec la licence', '',
         f'`{c["licence"]}`', '',
         '```text', f'{programme} {c["compte"]} {c["licence"]}', '```', '',
         f'SHA-1 du compte : `{c["condense"].hex().upper()}` · somme des caractères : {c["somme"]} '
         f'(`0x{c["somme"]:X}`) · octet de contrôle : `0x{(c["somme"] + c["decalage"]) & 0xFF:02X}` · '
         f'`xor` unique : `0x{c["cle_unique"]:02X}`.', '',
         '## Les paliers', '',
         '| Palier | Épreuve | Contrainte et façon de la trouver | Empreinte |', '|---|---|---|---|']
    for i in range(NB):
        r.append(f'| {i + 1} | {p[i]["nom"]} | {COMMENT[i].format(**fmt)} | `{c["empreintes"][i]}` |')
    r += ['', '## Le programme de recherche', '',
          'Quelques secondes en Python. Les étudiants peuvent l\'écrire avec une IA : ce qui compte est d\'avoir '
          'trouvé la contrainte.', '',
          '```python', 'import hashlib', '',
          f'for n in range(10 ** {CHIFFRES_COMPTE}):',
          f'    compte = f"{c["prefixe"]}-{{n:0{CHIFFRES_COMPTE}d}}"',
          '    condense = hashlib.sha1(compte.encode()).digest()',
          f'    if condense[:3] == bytes.fromhex("{c["magie"]:06X}"):',
          f'        controle = (sum(compte.encode()) + 0x{c["decalage"]:02X}) & 0xFF',
          f'        licence = bytes(x ^ 0x{c["cle_unique"]:02X} for x in condense + bytes([controle]))',
          '        print(compte, licence.hex().upper())', '```', '',
          '## Indices gradués', '']
    for i in range(NB):
        r.append(f'**Palier {i + 1} — {p[i]["nom"]}**')
        r += [f'{n}. {texte}' for n, texte in enumerate(p[i]['indices'], 1)]
        r.append('')
    r += ['## Binaires', '', '| Fichier | Compilation | Vérifié |', '|---|---|---|']
    for exe, var in zip(exes, cfg['variante']):
        r.append(f'| `{exe.name}` | {var["description"]} `{" ".join(var["options"])}` | oui |')
    r += ['', 'Vérification automatique de chaque binaire : la bonne licence affiche les quatre empreintes ; '
              'sept entrées fausses (mauvaise forme, mauvaise valeur magique, mauvais compte, mauvaise somme…) '
              's\'arrêtent chacune au bon palier ; ni le compte, ni la licence, ni les empreintes ne sont lisibles '
              'dans le fichier. Le générateur a aussi vérifié, sur le million de comptes possibles, que la valeur '
              'magique ne désigne que celui-ci.', '',
          '**Dans CTFd** : chaîner les épreuves par prérequis et masquer celles qui sont verrouillées, pour ne pas '
          'annoncer le nombre de paliers.', '']
    return '\n'.join(r)


def epreuves(cfg: dict, c: dict) -> list[list]:
    """Lignes de ctfd.csv : une par palier, sans numéro dans le nom."""
    o = cfg['osterval']
    p = o['palier']
    programme = f'{o["programme"]}.exe'
    lignes = []
    for i in range(NB):
        indices = ' || '.join(f'[{o["cout_indice"] * n} pts] {t}' for n, t in enumerate(p[i]['indices'], 1))
        lignes.append([p[i]['nom'], o['categorie'],
                       f'{programme} : obtenez le message « {p[i]["message"]} ». L\'empreinte de 64 caractères '
                       f'qui le suit est à déposer ici.',
                       o['points'][i], 'standard', 'visible', c['empreintes'][i], indices,
                       p[i - 1]['nom'] if i else ''])
    return lignes

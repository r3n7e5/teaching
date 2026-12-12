"""Génère les deux animations du module Assembleur x86.

  1. Un appel de fonction pas à pas : inc(10), la pile, la frame, le passage de l'argument.
  2. Le cycle du processeur : lire, décoder, exécuter, sur un programme de quatre instructions.

Deux sorties, à partir des mêmes schémas (un SVG par étape) :
  - le deck Marp  modules/asm_x86/slides/02-animations.md   (une diapo par étape, ENTIÈREMENT GÉNÉRÉ) ;
  - la page       dist/modules/asm_x86/slides/animations-interactives.html   (autonome, boutons et clavier,
    à projeter ou à donner aux étudiants).

    python modules/asm_x86/slides/outils/animations.py
    python scripts/_build/slides.py modules/asm_x86/slides/02-animations.md --html

Modifier ce script puis le relancer, plutôt que d'éditer le deck ou les SVG à la main.

Les octets du programme de l'animation 2 sont de vrais encodages x86 32 bits, vérifiés avec GNU as
(as --32, puis objdump -d -M intel) : b8 05 00 00 00 / 83 c0 03 / 83 f8 08 / 74 03 / 31 c0 / 90 / c3.
Les adresses (pile en 0x0FF4, code en 0x1000) sont fictives et raccourcies pour tenir à l'écran.
"""

import base64
import copy
import html
import textwrap
from pathlib import Path

ICI = Path(__file__).resolve().parent
REPO = ICI.parents[3]
DECK = ICI.parent / '02-animations.md'
PAGE = REPO / 'dist' / 'modules' / 'asm_x86' / 'slides' / 'animations-interactives.html'
FONTS = REPO / 'scripts' / '_build' / 'fonts'

NUIT, MOYEN, PALE, AMBRE, AMBRE_F, AMBRE_P, GRIS, ECRU, FILET, ROUGE = (
    '#0c3542', '#3d5f68', '#e7eef0', '#f2a93b', '#b0700e', '#fdf1dd', '#5f6f75', '#f3f5f2', '#d6dfe1', '#c0392b')
TITRE = "font-family:Jost,sans-serif;font-weight:600"
TEXTE = "font-family:InterVar,sans-serif"
CODE = "font-family:'JetBrains Mono',monospace;font-variant-ligatures:none"
L, H = 1120, 500


# ---------- Briques SVG ----------

def t(x, y, s, style, taille, fill=NUIT, ancre=None, gras=False, italique=False, extra=''):
    st = f'{style};font-size:{taille}px' + (';font-weight:700' if gras else '') + (';font-style:italic' if italique else '')
    a = f' text-anchor="{ancre}"' if ancre else ''
    return f'<text x="{x:g}" y="{y:g}"{a} style="{st}" fill="{fill}"{extra}>{html.escape(str(s), quote=False)}</text>'


def r(x, y, w, h, fill='none', stroke=None, ep=1.5, tirets=None, rx=0):
    s = f' stroke="{stroke}" stroke-width="{ep:g}"' if stroke else ''
    d = f' stroke-dasharray="{tirets}"' if tirets else ''
    a = f' rx="{rx:g}"' if rx else ''
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}"{a} fill="{fill}"{s}{d}/>'


def fleche(pts, couleur, ep=4):
    """Ligne brisée (segments horizontaux ou verticaux) terminée par une pointe."""
    (x1, y1), (x2, y2) = pts[-2], pts[-1]
    if x2 != x1:
        d = 1 if x2 > x1 else -1
        tete = f'{x2},{y2} {x2 - 14 * d},{y2 - 8} {x2 - 14 * d},{y2 + 8}'
        fin = (x2 - 12 * d, y2)
    else:
        d = 1 if y2 > y1 else -1
        tete = f'{x2},{y2} {x2 - 8},{y2 - 14 * d} {x2 + 8},{y2 - 14 * d}'
        fin = (x2, y2 - 12 * d)
    ligne = ' '.join(f'{x:g},{y:g}' for x, y in pts[:-1] + [fin])
    return (f'<polyline points="{ligne}" fill="none" stroke="{couleur}" stroke-width="{ep:g}" stroke-linejoin="round"/>'
            f'<polygon points="{tete}" fill="{couleur}"/>')


def paragraphe(x, y, texte, largeur, taille=18, interligne=27, fill=NUIT):
    return [t(x, y + i * interligne, ligne, TEXTE, taille, fill)
            for i, ligne in enumerate(textwrap.wrap(texte, largeur))]


def svg(corps):
    return '\n'.join([f'<svg viewBox="0 0 {L} {H}" width="{L}" height="{H}" xmlns="http://www.w3.org/2000/svg">']
                     + corps + ['</svg>'])


def hx(v):
    return f'0x{v:04X}'


# ---------- Animation 1 : un appel de fonction ----------

LISTING = [  # (texte, est une étiquette)
    ('main:', True), ('push ebp', False), ('mov  ebp, esp', False), ('push 10', False), ('call inc', False),
    ('add  esp, 4', False), ('xor  eax, eax', False), ('pop  ebp', False), ('retn', False),
    ('inc:', True), ('push ebp', False), ('mov  ebp, esp', False), ('push ecx', False),
    ('mov  eax, [ebp+8]', False), ('add  eax, 1', False), ('mov  [ebp-4], eax', False),
    ('mov  eax, [ebp-4]', False), ('mov  esp, ebp', False), ('pop  ebp', False), ('retn', False),
]
ADRESSES = [0x0FE0, 0x0FE4, 0x0FE8, 0x0FEC, 0x0FF0, 0x0FF4, 0x0FF8]   # adresses basses en haut, comme dans un débogueur
EBP_MAIN, EBP_INC = 0x0FF4, 0x0FE8
# Couleurs d'une case selon ce qu'elle contient : fond, texte.
GENRES = {'main': (PALE, NUIT), 'arg': (AMBRE_P, NUIT), 'ret': (MOYEN, ECRU), 'ebp': (NUIT, ECRU), 'var': (AMBRE, NUIT)}


def etapes_pile():
    e = {
        'fait': None, 'suivant': 3, 'titre': "Avant l'appel", 'eax': '?', 'ebp': EBP_MAIN, 'esp': EBP_MAIN,
        'change': set(), 'surligne': set(),
        'mem': {0x0FF8: ('…', 'adresse de retour de main', 'main'), 0x0FF4: ('…', 'ebp sauvegardé par main', 'main')},
        'texte': "Nous sommes dans main, juste après son prologue : esp et ebp désignent la même case, la base de "
                 "la frame de main. La pile est dessinée comme dans un débogueur, adresses basses en haut : elle monte quand on empile. "
                 "Prochaine instruction : push 10.",
        'note': "Rappeler le C : int inc(int arg) { int var; var = arg + 1; return var; } appelé par inc(10). "
                "Convention de lecture : la ligne ambre vient d'être exécutée, « eip » désigne la suivante. "
                "Faire prédire chaque étape à la salle avant d'avancer.",
    }
    res = [copy.deepcopy(e)]

    def pas(fait, suivant, texte, note='', **maj):
        e.update(fait=fait, suivant=suivant, titre=LISTING[fait][0].replace('  ', ' '), texte=texte, note=note,
                 change=set(), surligne=set())
        for cle, val in maj.items():
            if cle == 'mem':
                e['mem'].update(val)
                e['surligne'] |= set(val)
            elif cle == 'lu':
                e['surligne'] |= set(val)
            else:
                if e[cle] != val:
                    e['change'].add(cle)
                e[cle] = val
        res.append(copy.deepcopy(e))

    pas(3, 4, "L'argument est empilé : esp diminue de 4, puis la valeur 10 est écrite au nouveau sommet. "
              "C'est l'appelant qui prépare les arguments, avant d'appeler.",
        esp=0x0FF0, mem={0x0FF0: ('10', "l'argument", 'arg')})
    pas(4, 10, "call fait deux choses : il empile l'adresse de retour, celle de l'instruction qui suit le call "
               "(add esp, 4), puis il place dans eip l'adresse de inc. On change de fonction.",
        "L'adresse de retour est une donnée comme une autre, posée sur la pile : l'écraser, c'est choisir où "
        "le programme reprendra. Tout le principe du débordement de tampon.",
        esp=0x0FEC, mem={0x0FEC: ('→ add esp, 4', 'adresse de retour', 'ret')})
    pas(10, 11, "Prologue, première moitié : inc sauvegarde le ebp de main sur la pile, pour pouvoir le lui "
                "rendre à la fin.",
        esp=0x0FE8, mem={0x0FE8: (hx(EBP_MAIN), 'ebp de main', 'ebp')})
    pas(11, 12, "Prologue, seconde moitié : ebp prend la valeur de esp. Il ne bougera plus jusqu'à la fin de "
                "inc : c'est le repère fixe de sa frame. Plus bas sur le schéma, [ebp+8] est l'argument ; plus haut "
                "viendront les variables locales.",
        "LE moment clé : faire lire les décalages sur le schéma. [ebp] = ancien ebp, [ebp+4] = adresse de "
        "retour, [ebp+8] = premier argument.",
        ebp=EBP_INC)
    pas(12, 13, "Réserve 4 octets pour la variable locale var. La valeur de ecx n'a aucune importance : "
                "push ecx est une façon courte d'écrire sub esp, 4. La variable n'est pas initialisée.",
        esp=0x0FE4, mem={0x0FE4: ('?', 'var, non initialisée', 'var')})
    pas(13, 14, "Lecture de l'argument : la case [ebp+8] contient 10, copié dans eax. On lit un argument "
                "par un décalage positif par rapport à ebp.",
        eax='10', lu=[0x0FF0])
    pas(14, 15, "Le calcul arg + 1 se fait dans le registre : eax vaut maintenant 11. La pile ne change pas.",
        eax='11')
    pas(15, 16, "Le résultat est rangé dans la variable locale : var = arg + 1. On atteint une variable "
                "locale par un décalage négatif par rapport à ebp.",
        mem={0x0FE4: ('11', 'var', 'var')})
    pas(16, 17, "return var : la valeur de retour doit être dans eax. Il contenait déjà 11 : sans optimisation, "
                "le compilateur traduit ligne à ligne, d'où cet aller-retour inutile.",
        lu=[0x0FE4])
    pas(17, 18, "Épilogue, première moitié : esp revient sur ebp, la variable locale est libérée. Le 11 reste "
                "en mémoire, mais il n'appartient plus à personne : le prochain push l'écrasera.",
        "D'où les variables locales non initialisées qui contiennent « n'importe quoi » : les restes d'un "
        "appel précédent.",
        esp=0x0FE8)
    pas(18, 19, "Épilogue, seconde moitié : pop ebp dépile l'ancien ebp. main retrouve le repère de sa frame, "
                "celle de inc n'existe plus.",
        ebp=EBP_MAIN, esp=0x0FEC, lu=[0x0FE8])
    pas(19, 5, "retn dépile l'adresse de retour dans eip : l'exécution reprend dans main, juste après le call. "
               "Il reste l'argument sur la pile.",
        esp=0x0FF0, lu=[0x0FEC])
    pas(5, 6, "Convention cdecl : c'est l'appelant qui retire l'argument, en ajoutant 4 à esp. La pile est "
              "revenue exactement à son état de départ, et le résultat de inc(10) est dans eax : 11.",
        "Question finale : que change stdcall ? → c'est inc qui nettoierait, avec retn 4, et main n'aurait pas "
        "de add esp, 4. Ensuite xor eax, eax écrase le 11 : main n'utilise pas le résultat et renvoie 0.",
        esp=0x0FF4)
    return res


def pile_svg(e):
    o = [r(0, 0, 290, H, NUIT)]
    # Listing : la ligne ambre vient d'être exécutée, « eip » désigne la suivante.
    for i, (texte, etiquette) in enumerate(LISTING):
        y = 24 + i * 23
        couleur = AMBRE if etiquette else ECRU
        if i == e['fait']:
            o.append(r(6, y - 17, 278, 23, AMBRE))
            couleur = NUIT
        o.append(t(14 if etiquette else 62, y, texte, CODE, 16, couleur, gras=(i == e['fait'])))
        if i == e['suivant']:
            o.append(t(8, y, 'eip▸', CODE, 15, AMBRE, gras=True))
    o += [r(14, 477, 12, 12, AMBRE), t(32, 488, 'exécutée', TEXTE, 12, ECRU),
          t(104, 488, 'eip▸', CODE, 12, AMBRE, gras=True), t(140, 488, 'la suivante', TEXTE, 12, ECRU)]

    # Pile
    cx, cw, ch, y0 = 428, 220, 54, 30
    dans_inc = e['ebp'] == EBP_INC
    o.append(t(cx + cw / 2, 18, 'adresses basses', TEXTE, 14, GRIS, 'middle'))
    o.append(t(cx + cw / 2, y0 + len(ADRESSES) * ch + 22, 'adresses hautes', TEXTE, 14, GRIS, 'middle'))
    for k, adr in enumerate(ADRESSES):
        y = y0 + k * ch
        cy = y + ch / 2
        case = e['mem'].get(adr)
        vivante = adr >= e['esp']
        if case and vivante:
            fond, encre = GENRES[case[2]]
            o.append(r(cx, y, cw, ch, fond, NUIT))
        else:
            fond, encre = '#fff', '#9aa8ad'
            o.append(r(cx, y, cw, ch, fond, GRIS, 1.5, '6 5'))
        if case:
            o.append(t(cx + cw / 2, cy - 1, case[0], CODE, 17, encre, 'middle', gras=vivante, italique=not vivante))
            o.append(t(cx + cw / 2, cy + 17, case[1] if vivante else 'reste en mémoire', TEXTE, 12.5, encre, 'middle'))
        relatif = adr - EBP_INC
        if dans_inc and -4 <= relatif <= 8:
            nom = '[ebp]' if relatif == 0 else f'[ebp{relatif:+d}]'
            o.append(t(cx - 10, cy - 3, hx(adr), CODE, 13, GRIS, 'end'))
            o.append(t(cx - 10, cy + 15, nom, CODE, 14, AMBRE_F, 'end', gras=True))
        else:
            o.append(t(cx - 10, cy + 5, hx(adr), CODE, 13, GRIS, 'end'))
        pointeurs = [(n, c) for n, c in (('ebp', NUIT), ('esp', AMBRE_F)) if e[n] == adr]
        for j, (nom, couleur) in enumerate(pointeurs):
            yy = cy + 6 if len(pointeurs) == 1 else cy - 6 + j * 21
            gras = nom in e['change']
            o.append(t(cx + cw + 10, yy, f'← {nom}', CODE, 18 if gras else 17, couleur, gras=True))
    for adr in e['surligne']:
        o.append(r(cx - 3, y0 + ADRESSES.index(adr) * ch - 3, cw + 6, ch + 6, 'none', ROUGE, 4))
    if dans_inc:   # accolade : la frame de inc, du sommet (en haut) à l'adresse de retour
        haut = y0 + ADRESSES.index(e['esp']) * ch + 4
        bas = y0 + (ADRESSES.index(0x0FEC) + 1) * ch - 4
        o.append(f'<polyline points="326,{haut} 316,{haut} 316,{bas} 326,{bas}" fill="none" stroke="{AMBRE_F}" stroke-width="3"/>')
        m = (haut + bas) / 2
        o.append(t(308, m, 'frame de inc', TITRE, 15, AMBRE_F, 'middle', extra=f' transform="rotate(-90 308 {m:g})"'))

    # Registres et explication
    x0, lw = 775, 345
    o.append(t(x0, 34, e['titre'], CODE, 22, NUIT, gras=True))
    for i, nom in enumerate(('eax', 'ebp', 'esp')):
        y = 56 + i * 42
        change = nom in e['change']
        val = e[nom] if nom == 'eax' else hx(e[nom])
        o.append(r(x0, y, lw, 36, AMBRE_P if change else PALE, AMBRE_F if change else None, 2.5))
        o.append(t(x0 + 14, y + 24, nom, CODE, 17, NUIT, gras=True))
        o.append(t(x0 + lw - 14, y + 24, val, CODE, 17, AMBRE_F if change else NUIT, 'end', gras=change))
    o += paragraphe(x0, 214, e['texte'], 37)
    return svg(o)


# ---------- Animation 2 : le cycle du processeur ----------

PROGRAMME = [  # adresse, octets, instruction
    (0x1000, 'B8 05 00 00 00', 'mov eax, 5'), (0x1005, '83 C0 03', 'add eax, 3'), (0x1008, '83 F8 08', 'cmp eax, 8'),
    (0x100B, '74 03', 'je 0x1010'), (0x100D, '31 C0', 'xor eax, eax'), (0x100F, '90', 'nop'), (0x1010, 'C3', 'ret'),
]
PHASES = ['Lire', 'Décoder', 'Exécuter']


def etapes_cpu():
    e = {
        'phase': 0, 'titre': 'Au départ', 'eip': 0x1000, 'ir': '', 'dec': '', 'dec2': '', 'ual': '', 'eax': '?',
        'zf': '?', 'courante': None, 'decodees': set(), 'sautees': set(), 'change': set(), 'fleches': set(),
        'texte': "Le programme est en mémoire : une suite d'octets, rien d'autre. Le registre eip contient "
                 "l'adresse de la prochaine instruction. Le processeur répète sans fin le même cycle : lire, "
                 "décoder, exécuter.",
        'note': "Modèle volontairement simplifié : un vrai processeur x86 traite plusieurs instructions à la fois "
                "(pipeline, exécution dans le désordre), les découpe en micro-opérations et garde les octets en "
                "cache. Mais vu de l'extérieur, tout se passe comme ici : c'est le modèle à avoir en tête pour "
                "lire de l'assembleur. Colonne de gauche : la mémoire ne contient pas « mov eax, 5 », elle contient "
                "B8 05 00 00 00 ; la traduction n'apparaît qu'une fois l'instruction décodée.",
    }
    res = [copy.deepcopy(e)]

    def pas(phase, titre, texte, note='', **maj):
        e.update(phase=phase, titre=titre, texte=texte, note=note, change=set(), fleches=set())
        for cle, val in maj.items():
            if cle in ('decodees', 'sautees'):
                e[cle] |= set(val)
            elif cle == 'fleches':
                e[cle] = set(val)
            else:
                if e[cle] != val and cle != 'courante':
                    e['change'].add(cle)
                e[cle] = val
        res.append(copy.deepcopy(e))

    flux = ' '.join(o for _, octets, _ in PROGRAMME for o in octets.split())
    debut = {}
    rang = 0
    for adr, octets, _ in PROGRAMME:
        debut[adr] = rang
        rang += len(octets.split())

    def bloc(adr):
        """Ce que le processeur lit d'un coup à partir de adr : il ne connaît pas encore la longueur."""
        o = flux.split()[debut[adr]:debut[adr] + 6]
        return ' '.join(o) + ' …'

    def instruction(adr, suiv, octets, asm, dec2, decoder, executer, note='', **execution):
        n = len(octets.split())
        pas(1, f'Lire à {hx(adr)}',
            f"eip vaut {hx(adr)} : le processeur lit un bloc d'octets à partir de cette adresse. Il ne sait pas "
            f"encore où s'arrête l'instruction : il lit plus que nécessaire (16 octets d'un coup sur un vrai "
            f"processeur, 6 ici).",
            courante=adr, ir=bloc(adr), dec='', dec2='', ual='', fleches={'bus'})
        pas(2, f'Décoder : {n} octet' + ('s' if n > 1 else ''), decoder + f" L'instruction fait donc {n} octets : "
            f"eip avance de {n} et désigne déjà la suivante ({hx(suiv)}).",
            dec=asm, dec2=dec2, ir=octets, eip=suiv, decodees={adr}, fleches={'dec'})
        pas(3, f'Exécuter {asm}', executer, note, **execution)

    instruction(
        0x1000, 0x1005, 'B8 05 00 00 00', 'mov eax, 5', 'B8 : + 4 octets de constante',
        "Le premier octet, B8, annonce : « copier dans eax une constante de 32 bits ». La constante occupe les "
        "4 octets suivants, 05 00 00 00, qui valent 5 en little-endian.",
        "La valeur 5 est copiée dans eax. Un mov ne touche pas aux drapeaux. Le cycle est terminé : le "
        "processeur recommence, à l'adresse contenue dans eip.",
        "Point clé : la longueur d'une instruction x86 n'est écrite nulle part. Le processeur la découvre en "
        "décodant, octet après octet : le premier octet (l'opcode) dit ce qui suit. Les octets lus en trop "
        "(83 …) ne sont pas perdus : ils serviront à l'instruction suivante.",
        ual='copie de 5', eax='5', fleches={'ual', 'eax'})
    instruction(
        0x1005, 0x1008, '83 C0 03', 'add eax, 3', '83 + C0 : + 1 octet de constante',
        "83 annonce : « opération entre un registre et une constante de 8 bits », sans dire laquelle. Il faut "
        "lire l'octet suivant, C0, pour savoir que c'est une addition sur eax. Reste la constante, sur 1 octet : 03.",
        "L'unité de calcul additionne 5 et 3. Le résultat, 8, remplace eax, et les drapeaux sont mis à jour : "
        "le résultat n'est pas nul, donc ZF vaut 0.",
        "C0 est l'octet « ModR/M » : il précise l'opération (ici add) et l'opérande (ici eax). Pour d'autres "
        "valeurs, il annonce encore des octets supplémentaires (un déplacement pour un accès mémoire). C'est "
        "pour cela que la longueur ne se connaît qu'au fil du décodage.",
        ual='5 + 3 = 8', eax='8', zf='0', fleches={'ual', 'eax', 'zf'})
    instruction(
        0x1008, 0x100B, '83 F8 08', 'cmp eax, 8', '83 + F8 : + 1 octet de constante',
        "Encore 83 : même forme que l'instruction précédente. Cette fois, l'octet F8 indique une comparaison avec "
        "eax. La constante, sur 1 octet, vaut 08.",
        "cmp est une soustraction dont on jette le résultat : eax ne change pas. Seuls les drapeaux comptent : "
        "8 − 8 = 0, le résultat est nul, donc ZF passe à 1. Les deux valeurs étaient égales.",
        ual='8 − 8 = 0', zf='1', fleches={'ual', 'zf'})
    instruction(
        0x100B, 0x100D, '74 03', 'je 0x1010', '74 : + 1 octet de distance',
        "74 annonce le saut conditionnel je (« sauter si ZF vaut 1 »), suivi de la distance du saut sur 1 octet : "
        "03, comptée depuis l'instruction suivante, soit 0x100D + 3 = 0x1010.",
        "ZF vaut 1 : le saut est pris. Sauter, c'est simplement écrire dans eip, qui passe à 0x1010. Les "
        "octets 31 C0 et 90 ont peut-être été lus dans le bloc, mais ne seront jamais décodés : le processeur "
        "ne saura même pas que c'était xor eax, eax.",
        "Conclusion : un if, c'est un cmp qui positionne ZF et un saut qui choisit la valeur de eip. Si eax "
        "avait valu autre chose que 8, ZF serait resté à 0, eip à 0x100D, et xor eax, eax aurait été exécuté. "
        "Prendre le contrôle de eip, c'est prendre le contrôle du programme.",
        ual='0x100D + 3', eip=0x1010, sautees={0x100D, 0x100F}, fleches={'ual', 'saut'})
    return res


def boite(o, x, y, w, h, etiquette, valeur, actif, taille=20, sous=''):
    o.append(r(x, y, w, h, AMBRE_P if actif else PALE, AMBRE_F if actif else NUIT, 3 if actif else 1.5))
    o.append(t(x + 10, y + 19, etiquette, TEXTE, 13, GRIS))
    o.append(t(x + w / 2, y + (h + 34) / 2 - (9 if sous else 0), valeur, CODE, taille, AMBRE_F if actif else NUIT,
               'middle', gras=True))
    if sous:
        o.append(t(x + w / 2, y + h - 12, sous, TEXTE, 13, NUIT, 'middle'))


def cpu_svg(e):
    o = [t(0, 20, 'Mémoire', TITRE, 20)]
    for i, (adr, octets, asm) in enumerate(PROGRAMME):
        y = 32 + i * 46
        courante = adr == e['courante']
        sautee = adr in e['sautees']
        fond = AMBRE_P if courante else (PALE if adr in e['decodees'] else '#fff')
        o.append(r(0, y, 300, 42, fond, AMBRE_F if courante else FILET, 3 if courante else 1.5))
        o.append(t(10, y + 19, hx(adr), CODE, 13, GRIS))
        o.append(t(74, y + 19, octets, CODE, 16, '#9aa8ad' if sautee else NUIT, gras=True))
        if adr in e['decodees']:
            o.append(t(74, y + 36, asm, CODE, 13, AMBRE_F if courante else MOYEN))
        elif sautee:
            o.append(t(74, y + 36, 'jamais lu', TEXTE, 12.5, '#9aa8ad', italique=True))
        if adr == e['eip']:
            o.append(t(292, y + 19, '◂ eip', CODE, 14, AMBRE_F, 'end', gras=True))

    # Bus
    bus = 'bus' in e['fleches']
    c = AMBRE_F if bus else FILET
    o += [fleche([(400, 96), (304, 96)], c), t(352, 84, 'adresse', TEXTE, 13, AMBRE_F if bus else GRIS, 'middle'),
          fleche([(304, 186), (400, 186)], c), t(352, 174, 'octets', TEXTE, 13, AMBRE_F if bus else GRIS, 'middle')]

    # Processeur
    o += [r(400, 0, 720, 356, '#fff', NUIT, 2), t(416, 27, 'Processeur', TITRE, 20)]
    for i, nom in enumerate(PHASES):
        x = 760 + i * 116
        actif = e['phase'] == i + 1
        o.append(r(x, 9, 108, 28, AMBRE if actif else PALE, rx=14))
        o.append(t(x + 54, 28, f'{i + 1} · {nom}', TITRE, 15, NUIT if actif else GRIS, 'middle'))
    f = e['fleches']
    o.append(fleche([(520, 222), (520, 244)], AMBRE_F if 'dec' in f else FILET))
    o.append(fleche([(620, 290), (668, 290)], AMBRE_F if 'ual' in f else FILET))
    o.append(fleche([(870, 200), (908, 200)], AMBRE_F if 'eax' in f else FILET))
    o.append(fleche([(870, 290), (908, 290)], AMBRE_F if 'zf' in f else FILET))
    o.append(fleche([(770, 170), (770, 96), (622, 96)], AMBRE_F if 'saut' in f else FILET))
    ch = e['change']
    boite(o, 420, 60, 200, 72, 'eip : prochaine instruction', hx(e['eip']), 'eip' in ch, 22)
    boite(o, 420, 150, 200, 72, 'octets lus', e['ir'] or '—', 'ir' in ch, 14 if '…' in e['ir'] else 17)
    boite(o, 420, 244, 200, 92, 'décodeur', e['dec'] or '—', 'dec' in ch, 18, e['dec2'])
    boite(o, 670, 170, 200, 166, 'unité de calcul', e['ual'] or '—', 'ual' in ch, 17)
    boite(o, 910, 164, 190, 72, 'eax', e['eax'], 'eax' in ch, 22)
    boite(o, 910, 254, 190, 72, 'drapeau ZF', e['zf'], 'zf' in ch, 22)

    # Explication
    o.append(t(0, 392, e['titre'], CODE, 20, NUIT, gras=True))
    o += paragraphe(0, 422, e['texte'], 112, 19, 27)
    return svg(o)


# ---------- Sortie 1 : le deck Marp ----------

ENTETE = '''---
marp: true
theme: eliden
paginate: true
title: "Assembleur x86 : animations"
version: "1.0"
lang: fr-FR
---

<style>
/* Cours de C et d'assembleur : pas de ligatures. Titres classiques : l'invite « $ » du thème devient « ; ». */
code, pre, pre code { font-variant-ligatures: none; }
h2::before { content: "; "; }
</style>

<!--
FICHIER GÉNÉRÉ par outils/animations.py : modifier le script puis le relancer, ne pas éditer ce fichier.
-->

<!-- _class: titre -->
<!-- _paginate: skip -->

### Assembleur x86

# Animations : la pile et le processeur

**Renan DARCEL**

<!--
Deck à projeter à la demande, en complément de 01-lire-assembleur-x86 : une diapo par étape, flèches du clavier pour avancer et reculer.
Animation 1 (appel de fonction) : au chapitre 5 du cours (second créneau), à la place des diapos « Un appel complet » et « Dans la fonction inc ». ⏱ 10 min.
Animation 2 (cycle du processeur) : au chapitre 1, après « Des octets et des instructions ». ⏱ 5 à 7 min. Elle répond aussi à la question : comment le processeur connaît-il la longueur d'une instruction ?
Les mêmes animations existent en page autonome, à donner aux étudiants : dist/modules/asm_x86/slides/animations-interactives.html.
-->
'''

PROGRAMME_C = '''
---

## Le programme

<div class="colonnes">
<div>

```c
int inc(int arg)
{
    int var;

    var = arg + 1;
    return var;
}

int main()
{
    inc(10);
    return 0;
}
```

</div>
<div>

On suit **un seul appel**, instruction par instruction :

- comment `10` arrive jusqu'à `inc` ;
- comment `inc` retrouve son argument et loge sa variable ;
- comment le programme sait **où revenir**.

Trois registres à surveiller : **`esp`**, **`ebp`** et **`eax`**.

</div>
</div>

<!--
Programme compilé sans optimisation (Visual Studio /Od), convention cdecl : c'est l'exemple du cours.
Avant de dérouler, demander : où est rangé 10 ? où est rangée var ? où est la valeur de retour ?
-->
'''


def chapitre(numero, titre, note):
    return f'\n---\n\n<!-- _class: chapitre -->\n\n### {numero}\n\n# {titre}\n\n<!--\n{note}\n-->\n'


def diapos(titre, etapes, rendu):
    res = []
    for i, e in enumerate(etapes):
        rang = 'départ' if i == 0 else f'étape {i} / {len(etapes) - 1}'
        note = f'\n\n<!--\n{e["note"]}\n-->' if e.get('note') else ''
        res.append(f'\n---\n\n## {titre} : {rang}\n\n{rendu(e)}{note}\n')
    return ''.join(res)


def deck(pile, cpu):
    return (ENTETE
            + chapitre('01', 'Un appel de fonction, pas à pas',
                       'Objectif : voir la pile se construire et se défaire pendant un appel. Faire prédire chaque étape.')
            + PROGRAMME_C
            + diapos('inc(10)', pile, pile_svg)
            + chapitre('02', 'Le cycle du processeur',
                       'Objectif : comprendre que le processeur ne fait que lire des octets à l\'adresse eip, les décoder et les exécuter.')
            + diapos('Le processeur', cpu, cpu_svg))


# ---------- Sortie 2 : la page interactive autonome ----------

def police(nom, fichier, graisses):
    donnees = base64.b64encode((FONTS / fichier).read_bytes()).decode('ascii')
    return (f'@font-face {{ font-family: "{nom}"; font-weight: {graisses}; '
            f'src: url("data:font/woff2;base64,{donnees}") format("woff2"); }}')


def page(pile, cpu):
    animations = [
        ('pile', "L'appel de fonction", "inc(10) : la pile, la frame, l'argument et le retour", pile, pile_svg),
        ('cpu', 'Le cycle du processeur', 'lire, décoder, exécuter', cpu, cpu_svg),
    ]
    polices = '\n'.join([police('Jost', 'jost-latin.woff2', '100 900'), police('InterVar', 'inter-latin.woff2', '100 900'),
                         police('JetBrains Mono', 'jetbrains-mono-latin.woff2', '100 800')])
    onglets = ''.join(f'<button class="onglet" data-anim="{cle}">{html.escape(nom)}</button>'
                      for cle, nom, *_ in animations)
    scenes = ''
    for cle, nom, sous, etapes, rendu in animations:
        vues = ''.join(
            f'<div class="etape" data-n="{i}">'
            + rendu(e).replace(f'width="{L}" height="{H}" ', '', 1) + '</div>'
            for i, e in enumerate(etapes))
        scenes += f'<section class="scene" id="{cle}" data-sous="{html.escape(sous)}">{vues}</section>'
    return f'''<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Assembleur x86 : animations</title>
<style>
{polices}
* {{ box-sizing: border-box; }}
html, body {{ height: 100%; margin: 0; }}
body {{ display: flex; flex-direction: column; background: {ECRU}; color: {NUIT}; font: 16px/1.4 InterVar, "Segoe UI", system-ui, sans-serif; }}
header {{ display: flex; align-items: center; gap: 24px; padding: 10px 24px; background: {NUIT}; color: {ECRU}; flex-wrap: wrap; }}
header h1 {{ margin: 0; font: 600 20px Jost, sans-serif; letter-spacing: .02em; }}
header h1 span {{ color: {AMBRE}; }}
nav {{ display: flex; gap: 8px; margin-left: auto; }}
button {{ font: 600 15px Jost, sans-serif; cursor: pointer; border: 0; }}
.onglet {{ padding: 8px 16px; background: transparent; color: {ECRU}; border: 2px solid {MOYEN}; }}
.onglet.actif {{ background: {AMBRE}; border-color: {AMBRE}; color: {NUIT}; }}
main {{ flex: 1; min-height: 0; display: flex; align-items: center; justify-content: center; padding: 16px 24px; }}
.scene {{ display: none; width: 100%; height: 100%; }}
.scene.actif {{ display: block; }}
.etape {{ display: none; width: 100%; height: 100%; }}
.etape.actif {{ display: block; }}
.etape svg {{ display: block; width: 100%; height: 100%; background: #fff; padding: 14px; border: 1px solid {FILET}; }}
footer {{ display: flex; align-items: center; gap: 12px; padding: 10px 24px; background: #fff; border-top: 1px solid {FILET}; flex-wrap: wrap; }}
footer button {{ padding: 9px 18px; background: {NUIT}; color: {ECRU}; }}
footer button.principal {{ background: {AMBRE}; color: {NUIT}; }}
footer button:disabled {{ background: {FILET}; color: {GRIS}; cursor: default; }}
#rang {{ min-width: 120px; font: 600 15px "JetBrains Mono", monospace; }}
#sous {{ color: {GRIS}; }}
#points {{ display: flex; gap: 5px; flex: 1; min-width: 160px; }}
#points i {{ flex: 1; max-width: 34px; height: 8px; background: {FILET}; cursor: pointer; }}
#points i.vu {{ background: {MOYEN}; }}
#points i.ici {{ background: {AMBRE}; }}
.aide {{ color: {GRIS}; font-size: 13px; }}
kbd {{ padding: 1px 6px; border: 1px solid {FILET}; border-bottom-width: 2px; background: {ECRU}; font: 12px "JetBrains Mono", monospace; }}
</style>
</head>
<body>
<header>
  <h1>Assembleur x86 <span>;</span> animations</h1>
  <span id="sous"></span>
  <nav>{onglets}</nav>
</header>
<main>{scenes}</main>
<footer>
  <button id="debut" title="Revenir au début">Début</button>
  <button id="prec">Précédent</button>
  <button id="suiv" class="principal">Suivant</button>
  <button id="auto">Lecture</button>
  <span id="rang"></span>
  <div id="points"></div>
  <span class="aide"><kbd>←</kbd> <kbd>→</kbd> étape · <kbd>Espace</kbd> lecture · <kbd>1</kbd> <kbd>2</kbd> animation · v1.0 · © 2026-2027 ELIDEN — Renan DARCEL, tous droits réservés</span>
</footer>
<script>
(function () {{
  var scenes = Array.prototype.slice.call(document.querySelectorAll('.scene'));
  var onglets = Array.prototype.slice.call(document.querySelectorAll('.onglet'));
  var rangs = {{}}, courante = scenes[0].id, minuterie = null;
  scenes.forEach(function (s) {{ rangs[s.id] = 0; }});
  function scene() {{ return document.getElementById(courante); }}
  function etapes() {{ return scene().querySelectorAll('.etape'); }}
  function afficher() {{
    var es = etapes(), n = rangs[courante], points = document.getElementById('points');
    scenes.forEach(function (s) {{ s.classList.toggle('actif', s.id === courante); }});
    onglets.forEach(function (o) {{ o.classList.toggle('actif', o.dataset.anim === courante); }});
    Array.prototype.forEach.call(es, function (e, i) {{ e.classList.toggle('actif', i === n); }});
    document.getElementById('rang').textContent = n === 0 ? 'départ' : 'étape ' + n + ' / ' + (es.length - 1);
    document.getElementById('sous').textContent = scene().dataset.sous;
    document.getElementById('prec').disabled = document.getElementById('debut').disabled = n === 0;
    document.getElementById('suiv').disabled = n === es.length - 1;
    points.innerHTML = '';
    Array.prototype.forEach.call(es, function (e, i) {{
      var p = document.createElement('i');
      p.className = i === n ? 'ici' : (i < n ? 'vu' : '');
      p.title = i === 0 ? 'départ' : 'étape ' + i;
      p.onclick = function () {{ arreter(); aller(i); }};
      points.appendChild(p);
    }});
  }}
  function aller(n) {{
    rangs[courante] = Math.max(0, Math.min(etapes().length - 1, n));
    afficher();
  }}
  function arreter() {{
    clearInterval(minuterie); minuterie = null;
    document.getElementById('auto').textContent = 'Lecture';
  }}
  function lecture() {{
    if (minuterie) {{ arreter(); return; }}
    if (rangs[courante] === etapes().length - 1) aller(0);
    document.getElementById('auto').textContent = 'Pause';
    minuterie = setInterval(function () {{
      if (rangs[courante] >= etapes().length - 1) arreter(); else aller(rangs[courante] + 1);
    }}, 4000);
  }}
  function choisir(id) {{ arreter(); courante = id; afficher(); }}
  onglets.forEach(function (o) {{ o.onclick = function () {{ choisir(o.dataset.anim); }}; }});
  document.getElementById('debut').onclick = function () {{ arreter(); aller(0); }};
  document.getElementById('prec').onclick = function () {{ arreter(); aller(rangs[courante] - 1); }};
  document.getElementById('suiv').onclick = function () {{ arreter(); aller(rangs[courante] + 1); }};
  document.getElementById('auto').onclick = lecture;
  document.addEventListener('keydown', function (ev) {{
    if (ev.key === 'ArrowRight' || ev.key === 'PageDown') {{ arreter(); aller(rangs[courante] + 1); }}
    else if (ev.key === 'ArrowLeft' || ev.key === 'PageUp') {{ arreter(); aller(rangs[courante] - 1); }}
    else if (ev.key === 'Home') {{ arreter(); aller(0); }}
    else if (ev.key === 'End') {{ arreter(); aller(etapes().length - 1); }}
    else if (ev.key === ' ') {{ ev.preventDefault(); lecture(); }}
    else if (ev.key >= '1' && ev.key <= String(scenes.length)) {{ choisir(scenes[+ev.key - 1].id); }}
  }});
  // Lien direct vers une étape : animations-interactives.html#cpu-5
  var m = /^#(\\w+)-(\\d+)$/.exec(location.hash);
  if (m && rangs.hasOwnProperty(m[1])) {{ courante = m[1]; aller(+m[2]); }} else {{ afficher(); }}
}})();
</script>
</body>
</html>
'''


def main():
    pile, cpu = etapes_pile(), etapes_cpu()
    DECK.write_text(deck(pile, cpu), encoding='utf-8', newline='\n')
    PAGE.parent.mkdir(parents=True, exist_ok=True)
    PAGE.write_text(page(pile, cpu), encoding='utf-8', newline='\n')
    print(f'Animation 1 : {len(pile)} vues, animation 2 : {len(cpu)} vues')
    print(f'  deck : {DECK.relative_to(REPO)}')
    print(f'  page : {PAGE.relative_to(REPO)}')


if __name__ == '__main__':
    main()

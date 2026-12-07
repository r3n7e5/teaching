"""Génère scripts/_build/reference.docx : le modèle de styles utilisé par build.py --docx.

    python scripts/_build/reference-docx.py

Part du modèle par défaut de Pandoc et y applique la charte ELIDEN (couleurs de style.css). Les polices sont
celles d'Office (Calibri, Consolas) et non Jost / Inter / JetBrains Mono : un .docx est ouvert sur le poste de
l'étudiant, où les polices de la charte ne sont pas installées, et un code affiché dans une police de
remplacement à chasse variable perdrait son alignement.

Styles ajoutés, utilisés par le filtre docx.lua :
  Reponse            zone de réponse à remplir (cadre) ; ::: {.reponse lignes=N}
  Encadre …          encadrés objectifs, prerequis, info, astuce, attention, solution
  Encadre Titre      (caractère) le titre d'un encadré
  Points             (caractère) pastille de barème ou de durée
  Mention            mention de droits sous le titre
Le style de tableau « Table » est bordé partout : tout tableau peut être rempli à l'écran.

Relancer ce script après toute modification, puis régénérer scripts/_build/exemple/exemple-tp.md --docx.
"""

import subprocess
import sys
from pathlib import Path

from docx import Document
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

BUILD = Path(__file__).resolve().parent
SORTIE = BUILD / 'reference.docx'

NUIT, MOYEN, PALE, AMBRE, AMBRE_F, AMBRE_P, ROUGE, ROUGE_P, VERT, VERT_P, ENCRE, GRIS, FILET, ECRU = (
    '0C3542', '3D5F68', 'E7EEF0', 'F2A93B', 'B0700E', 'FDF1DD', 'C0392B', 'FBE9E7', '2E7D4F', 'E6F2EA',
    '14232A', '5F6F75', '9AA8AD', 'F3F5F2')
TEXTE, CODE = 'Calibri', 'Consolas'

# Ordre imposé par le schéma OOXML : éléments qui doivent suivre pBdr / shd dans w:pPr.
APRES_SHD = ('w:tabs', 'w:suppressAutoHyphens', 'w:kinsoku', 'w:wordWrap', 'w:overflowPunct', 'w:topLinePunct',
             'w:autoSpaceDE', 'w:autoSpaceDN', 'w:bidi', 'w:adjustRightInd', 'w:snapToGrid', 'w:spacing', 'w:ind',
             'w:contextualSpacing', 'w:mirrorIndents', 'w:suppressOverlap', 'w:jc', 'w:textDirection',
             'w:textAlignment', 'w:textboxTightWrap', 'w:outlineLvl', 'w:divId', 'w:cnfStyle', 'w:rPr',
             'w:sectPr', 'w:pPrChange')


def el(nom, **attrs):
    e = OxmlElement(nom)
    for k, v in attrs.items():
        e.set(qn('w:' + k), str(v))
    return e


def police(style, nom=TEXTE, taille=None, couleur=None, gras=None, italique=None):
    f = style.font
    f.name = nom
    rpr = style.element.get_or_add_rPr()
    fonts = rpr.find(qn('w:rFonts'))
    for attr in list(fonts.attrib):          # le modèle Pandoc pointe sur les polices du thème : on les retire
        del fonts.attrib[attr]
    for cible in ('ascii', 'hAnsi', 'cs', 'eastAsia'):
        fonts.set(qn('w:' + cible), nom)
    if taille:
        f.size = Pt(taille)
    if couleur:
        f.color.rgb = RGBColor.from_string(couleur)
    if gras is not None:
        f.bold = gras
    if italique is not None:
        f.italic = italique


def bordures(style, **cotes):
    """bordures(style, left=(couleur, épaisseur en 1/8 pt, écart en pt), …)"""
    ppr = style.element.get_or_add_pPr()
    for ancien in ppr.findall(qn('w:pBdr')):
        ppr.remove(ancien)
    bdr = el('w:pBdr')
    for cote in ('top', 'left', 'bottom', 'right'):          # ordre imposé
        if cote in cotes:
            couleur, ep, ecart = cotes[cote]
            bdr.append(el('w:' + cote, val='single', sz=ep, space=ecart, color=couleur))
    ppr.insert_element_before(bdr, 'w:shd', *APRES_SHD)


def fond(style, couleur):
    ppr = style.element.get_or_add_pPr()
    for ancien in ppr.findall(qn('w:shd')):
        ppr.remove(ancien)
    ppr.insert_element_before(el('w:shd', val='clear', color='auto', fill=couleur), *APRES_SHD)


def espaces(style, avant=0, apres=0, interligne=None, gauche=None, droite=None):
    pf = style.paragraph_format
    pf.space_before, pf.space_after = Pt(avant), Pt(apres)
    if interligne:
        pf.line_spacing = interligne
    if gauche is not None:
        pf.left_indent = Cm(gauche)
    if droite is not None:
        pf.right_indent = Cm(droite)


def style(doc, nom, genre=WD_STYLE_TYPE.PARAGRAPH, base='Normal'):
    try:
        s = doc.styles[nom]
    except KeyError:
        s = doc.styles.add_style(nom, genre)
        s.base_style = doc.styles[base] if base else None
    s.hidden = False
    s.quick_style = True
    return s


def tableau(doc):
    """Style « Table » : bordures partout, ligne d'en-tête bleu nuit, cases hautes (on les remplit à l'écran)."""
    st = doc.styles['Table'].element
    for nom in ('w:tblPr', 'w:tblStylePr', 'w:trPr', 'w:tcPr'):
        for ancien in st.findall(qn(nom)):
            st.remove(ancien)
    tblpr = el('w:tblPr')
    tblpr.append(el('w:tblInd', w=0, type='dxa'))
    b = el('w:tblBorders')
    for cote in ('top', 'left', 'bottom', 'right', 'insideH', 'insideV'):
        b.append(el('w:' + cote, val='single', sz=4, space=0, color=FILET))
    tblpr.append(b)
    marges = el('w:tblCellMar')
    for cote, w in (('top', 70), ('left', 100), ('bottom', 70), ('right', 100)):
        marges.append(el('w:' + cote, w=w, type='dxa'))
    tblpr.append(marges)
    st.append(tblpr)
    lignes = el('w:trPr')                      # une ligne ne se coupe pas entre deux pages
    lignes.append(el('w:cantSplit'))
    st.append(lignes)
    entete = el('w:tblStylePr', type='firstRow')
    rpr = el('w:rPr')
    rpr.append(el('w:b'))
    rpr.append(el('w:color', val='FFFFFF'))
    entete.append(rpr)
    tcpr = el('w:tcPr')
    tcpr.append(el('w:shd', val='clear', color='auto', fill=NUIT))
    entete.append(tcpr)
    st.append(entete)


def main():
    brut = subprocess.run(['pandoc', '-o', str(SORTIE), '--print-default-data-file', 'reference.docx'])
    if brut.returncode != 0 or not SORTIE.is_file():
        sys.exit('[ERREUR] pandoc n\'a pas fourni son modèle par défaut.')
    doc = Document(str(SORTIE))

    for s in doc.sections:
        s.page_width, s.page_height = Cm(21), Cm(29.7)          # A4 (le modèle Pandoc ne fixe pas le format)
        s.left_margin = s.right_margin = Cm(2)
        s.top_margin, s.bottom_margin = Cm(2.2), Cm(2)

    # Texte courant
    for nom in ('Normal', 'Body Text', 'First Paragraph', 'Compact', 'Block Text'):
        s = style(doc, nom)
        # Pas de couleur ici : un style de paragraphe l'emporte sur le style de tableau, et le texte des
        # lignes d'en-tête (blanc sur bleu nuit) deviendrait illisible.
        police(s, TEXTE, 11)
    espaces(doc.styles['Body Text'], 6, 6, 1.1)
    espaces(doc.styles['First Paragraph'], 6, 6, 1.1)
    espaces(doc.styles['Compact'], 0, 2, 1.05)

    # Titre du document
    s = style(doc, 'Title')
    police(s, TEXTE, 24, NUIT, gras=True)
    s.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
    espaces(s, 0, 2)
    s = style(doc, 'Subtitle')
    police(s, TEXTE, 11, AMBRE_F, gras=True)
    s.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
    espaces(s, 0, 10)
    bordures(s, bottom=(AMBRE, 18, 6))
    for nom in ('Author', 'Date'):
        s = style(doc, nom)
        police(s, TEXTE, 10, GRIS)
        s.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT

    # Titres
    s = style(doc, 'Heading 1')
    police(s, TEXTE, 16, NUIT, gras=True)
    espaces(s, 20, 6)
    bordures(s, bottom=(AMBRE, 12, 3))
    s.paragraph_format.keep_with_next = True
    s = style(doc, 'Heading 2')
    police(s, TEXTE, 13, NUIT, gras=True)
    espaces(s, 14, 4)
    s.paragraph_format.keep_with_next = True
    s = style(doc, 'Heading 3')
    police(s, TEXTE, 11.5, MOYEN, gras=True)
    espaces(s, 10, 3)
    s.paragraph_format.keep_with_next = True

    # Code
    s = style(doc, 'Source Code')
    police(s, CODE, 9.5)
    fond(s, ECRU)
    bordures(s, left=(NUIT, 18, 6))
    espaces(s, 0, 0, 1.0, gauche=0.25)
    s = style(doc, 'Verbatim Char', WD_STYLE_TYPE.CHARACTER, base=None)
    police(s, CODE, None, None)

    # Zone de réponse : un cadre dans lequel l'étudiant tape
    s = style(doc, 'Reponse')
    police(s, TEXTE, 11, '1D4E89')
    fond(s, 'FBFCFB')
    bordures(s, top=(FILET, 6, 3), left=(FILET, 6, 5), bottom=(FILET, 6, 3), right=(FILET, 6, 5))
    espaces(s, 0, 0, 1.25, gauche=0.2, droite=0.2)

    # Encadrés
    for nom, couleur, pale in (('Encadre Objectifs', AMBRE, PALE), ('Encadre Prerequis', MOYEN, ECRU),
                               ('Encadre Info', NUIT, PALE), ('Encadre Astuce', AMBRE_F, AMBRE_P),
                               ('Encadre Attention', ROUGE, ROUGE_P), ('Encadre Corrige', VERT, VERT_P)):
        s = style(doc, nom)
        police(s, TEXTE, 10.5)
        fond(s, pale)
        bordures(s, left=(couleur, 36, 8))
        espaces(s, 0, 0, 1.15, gauche=0.35, droite=0.2)
    s = style(doc, 'Encadre Titre', WD_STYLE_TYPE.CHARACTER, base=None)
    police(s, TEXTE, 8.5, NUIT, gras=True)
    s = style(doc, 'Points', WD_STYLE_TYPE.CHARACTER, base=None)
    police(s, TEXTE, 10, AMBRE_F, gras=True)
    s = style(doc, 'Mention')
    police(s, TEXTE, 8.5, GRIS, italique=True)
    espaces(s, 0, 8)

    # Pied de page (le texte est posé par build.py)
    for nom in ('Footer', 'Header'):
        s = style(doc, nom)
        police(s, TEXTE, 8.5, GRIS)

    tableau(doc)
    doc.save(str(SORTIE))
    print(f'Modèle écrit : {SORTIE.relative_to(BUILD.parent.parent)}')


if __name__ == '__main__':
    main()

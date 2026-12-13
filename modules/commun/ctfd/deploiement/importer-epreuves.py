"""Importe dans CTFd les épreuves produites par le générateur du CTF de reverse (ctfd.csv).

    python importer-epreuves.py https://ctfd.exemple.fr  dist/modules/reverse1/ctf/2026/formateur/ctfd.csv
    python importer-epreuves.py https://ctfd.exemple.fr  ctfd.csv --remplacer      # supprime puis recrée
    python importer-epreuves.py https://ctfd.exemple.fr  ctfd.csv --categorie Meridian   # une épreuve seulement
    python importer-epreuves.py https://ctfd.exemple.fr  ctfd.csv --certificat-interne

Le jeton d'administration est lu dans la variable d'environnement CTFD_JETON (jamais en argument : il
resterait dans l'historique du terminal). Le créer dans CTFd : Paramètres du compte admin › Access Tokens.

Pour chaque ligne du CSV (colonnes : name, category, description, value, type, state, flags, hints, prerequis) :
  - crée l'épreuve, son drapeau (insensible à la casse) et ses indices payants ;
  - la chaîne à l'épreuve précédente (colonne prerequis) et la MASQUE tant que celle-ci n'est pas résolue :
    les étudiants ne peuvent pas compter les étapes sur la plateforme.

Bibliothèque standard seulement : rien à installer. Rejouable : une épreuve qui existe déjà (même nom, même
catégorie) est laissée telle quelle, sauf avec --remplacer.
"""

import argparse
import csv
import json
import os
import re
import ssl
import sys
import urllib.error
import urllib.request


class Ctfd:
    def __init__(self, url: str, jeton: str, verifier: bool):
        self.url = url.rstrip('/')
        self.jeton = jeton
        self.contexte = None if verifier else ssl._create_unverified_context()

    def appel(self, methode: str, chemin: str, donnees=None):
        corps = None if donnees is None else json.dumps(donnees).encode('utf-8')
        requete = urllib.request.Request(
            self.url + '/api/v1' + chemin, data=corps, method=methode,
            headers={'Authorization': f'Token {self.jeton}', 'Content-Type': 'application/json'})
        try:
            with urllib.request.urlopen(requete, context=self.contexte, timeout=30) as r:
                reponse = json.loads(r.read() or b'{}')
        except urllib.error.HTTPError as e:
            sys.exit(f'[ERREUR] {methode} {chemin} : HTTP {e.code} {e.read()[:300]!r}')
        except urllib.error.URLError as e:
            sys.exit(f'[ERREUR] CTFd injoignable ({self.url}) : {e.reason}')
        if not reponse.get('success', True):
            sys.exit(f'[ERREUR] {methode} {chemin} : {reponse}')
        return reponse.get('data')


def indices(champ: str) -> list[tuple[int, str]]:
    """« [10 pts] texte || [20 pts] texte » -> [(10, texte), (20, texte)]"""
    res = []
    for morceau in filter(None, (m.strip() for m in champ.split('||'))):
        m = re.match(r'\[(\d+) pts\]\s*(.*)', morceau, re.S)
        res.append((int(m[1]), m[2]) if m else (0, morceau))
    return res


def main() -> None:
    sys.stdout.reconfigure(encoding='utf-8')
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('url', help='adresse de la plateforme, ex. https://ctfd.exemple.fr')
    p.add_argument('csv', help='ctfd.csv produit par modules/reverse1/ctf/generer.py')
    p.add_argument('--categorie', help='n\'importer que cette catégorie (ex. Meridian), pour ouvrir les TP un à un')
    p.add_argument('--remplacer', action='store_true', help='supprimer et recréer les épreuves qui existent déjà')
    p.add_argument('--certificat-interne', action='store_true',
                   help='accepter le certificat de la propre autorité de Caddy (mode ctfd_tls: interne)')
    args = p.parse_args()

    jeton = os.environ.get('CTFD_JETON')
    if not jeton:
        sys.exit('[ERREUR] Définir CTFD_JETON (jeton d\'administration créé dans CTFd).')
    ctfd = Ctfd(args.url, jeton, verifier=not args.certificat_interne)

    with open(args.csv, encoding='utf-8', newline='') as f:
        lignes = list(csv.DictReader(f))
    if args.categorie:
        lignes = [l for l in lignes if l['category'] == args.categorie]
        if not lignes:
            sys.exit(f'[ERREUR] Aucune épreuve de catégorie « {args.categorie} » dans {args.csv}.')
    existantes = {(c['name'], c['category']): c['id'] for c in ctfd.appel('GET', '/challenges?view=admin')}

    ids = {}       # (catégorie, nom) -> id, pour les prérequis
    for ligne in lignes:
        cle = (ligne['name'], ligne['category'])
        if cle in existantes:
            if not args.remplacer:
                print(f'  déjà présente, laissée : {ligne["category"]} / {ligne["name"]}')
                ids[(ligne['category'], ligne['name'])] = existantes[cle]
                continue
            ctfd.appel('DELETE', f'/challenges/{existantes[cle]}')
        epreuve = ctfd.appel('POST', '/challenges', {
            'name': ligne['name'], 'category': ligne['category'], 'description': ligne['description'],
            'value': int(ligne['value']), 'type': ligne['type'] or 'standard', 'state': ligne['state'] or 'visible'})
        ids[(ligne['category'], ligne['name'])] = epreuve['id']
        ctfd.appel('POST', '/flags', {'challenge': epreuve['id'], 'content': ligne['flags'].strip(),
                                      'type': 'static', 'data': 'case_insensitive'})
        for cout, texte in indices(ligne['hints']):
            ctfd.appel('POST', '/hints', {'challenge': epreuve['id'], 'content': texte, 'cost': cout})
        print(f'  créée : {ligne["category"]} / {ligne["name"]} ({ligne["value"]} pts, '
              f'{len(indices(ligne["hints"]))} indices)')

    # Chaînage : chaque épreuve exige la précédente, et reste invisible tant qu'elle n'est pas débloquée.
    for ligne in lignes:
        if ligne.get('prerequis'):
            ici = ids[(ligne['category'], ligne['name'])]
            avant = ids[(ligne['category'], ligne['prerequis'])]
            ctfd.appel('PATCH', f'/challenges/{ici}',
                       {'requirements': {'prerequisites': [avant], 'anonymize': False}})   # False : masquée, pas « ??? »
    print(f'{len(lignes)} épreuves traitées.')


if __name__ == '__main__':
    main()

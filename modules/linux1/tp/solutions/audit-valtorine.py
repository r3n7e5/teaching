#!/usr/bin/env python3
"""audit-valtorine — audit de sécurité d'un serveur Ubuntu (corrigé formateur du TP de Noël, Linux 1).

    sudo audit-valtorine                     # mode ponctuel : constats à l'écran
    sudo audit-valtorine --rapport           # mode quotidien : rapport, nouveautés, journal système
    sudo audit-valtorine --json              # sortie JSON
    sudo audit-valtorine --config FICHIER    # autre fichier de configuration

Code de sortie : 0 rien à signaler · 1 au moins une alerte · 2 au moins un critique · 3 erreur de l'outil.
Bibliothèque standard uniquement (Python ≥ 3.10). Ne modifie rien sur la machine, sauf en --rapport
(écriture dans le répertoire des rapports).
"""

import argparse
import datetime
import glob
import gzip
import json
import os
import re
import shlex
import stat
import subprocess
import sys
import syslog
from dataclasses import dataclass, asdict
from pathlib import Path

CONFIG = '/etc/audit-valtorine/autorise.conf'
RAPPORTS = Path('/var/lib/audit-valtorine')
GARDER = 30
NIVEAUX = {'CRITIQUE': 2, 'ALERTE': 1, 'INFO': 0}
TEMPORAIRES = ('/tmp/', '/var/tmp/', '/dev/shm/', '/run/', '/proc/', '/sys/')


@dataclass(frozen=True)
class Constat:
    niveau: str
    categorie: str
    message: str

    def ligne(self) -> str:
        return f'[{self.niveau}]'.ljust(11) + f'{self.categorie:<9}: {self.message}'


constats: list[Constat] = []


def signaler(niveau: str, categorie: str, message: str) -> None:
    constats.append(Constat(niveau, categorie, message))


# --------------------------------------------------------------------------------- outils

def lancer(*commande: str) -> str:
    """Sortie d'une commande ; chaîne vide si elle est absente ou échoue."""
    try:
        return subprocess.run(commande, capture_output=True, text=True, timeout=120).stdout
    except (OSError, subprocess.TimeoutExpired):
        return ''


def lire(chemin: str | Path) -> list[str]:
    try:
        ouvrir = gzip.open if str(chemin).endswith('.gz') else open
        with ouvrir(chemin, 'rt', encoding='utf-8', errors='replace') as f:
            return f.read().splitlines()
    except OSError:
        return []


def utiles(lignes: list[str]) -> list[str]:
    """Lignes sans commentaire ni vide."""
    return [l.strip() for l in lignes if l.strip() and not l.lstrip().startswith('#')]


def modifiable_par_autrui(chemin: str) -> str | None:
    """Raison pour laquelle un autre que root peut modifier le fichier (ou un répertoire parent), sinon None."""
    p = Path(chemin)
    for cible in [p, *p.parents]:
        try:
            st = cible.stat()
        except OSError:
            continue
        if st.st_uid != 0:
            return f'{cible} appartient à l\'UID {st.st_uid}'
        if st.st_mode & stat.S_IWOTH and not (cible.is_dir() and st.st_mode & stat.S_ISVTX):
            return f'{cible} est modifiable par tous'
    return None


def lire_config(chemin: str) -> dict[str, set[str]]:
    """Format : une clé par ligne, « cle = valeur1 valeur2 », commentaires en #."""
    conf: dict[str, set[str]] = {'ports': set(), 'cles': set(), 'unites': set(), 'suid': set()}
    for ligne in utiles(lire(chemin)):
        if '=' in ligne:
            cle, valeurs = ligne.split('=', 1)
            conf.setdefault(cle.strip(), set()).update(valeurs.split())
    return conf


# ------------------------------------------------------------------------------- contrôles

def controle_comptes() -> None:
    for ligne in lire('/etc/passwd'):
        champs = ligne.split(':')
        if len(champs) >= 7 and champs[2] == '0' and champs[0] != 'root':
            signaler('CRITIQUE', 'comptes', f'« {champs[0]} » a l\'UID 0 : c\'est un second root')
    shadow = {c[0]: c[1] for c in (l.split(':') for l in lire('/etc/shadow')) if len(c) > 1}
    if not shadow:
        signaler('INFO', 'comptes', '/etc/shadow illisible : lancer l\'outil en root')
    for nom, mdp in shadow.items():
        if mdp == '':
            signaler('CRITIQUE', 'comptes', f'« {nom} » n\'a aucun mot de passe')
    for ligne in lire('/etc/passwd'):
        champs = ligne.split(':')
        if len(champs) != 7:
            continue
        nom, uid, shell = champs[0], champs[2], champs[6]
        if uid.isdigit() and 1000 <= int(uid) < 65534 and not shell.endswith(('nologin', 'false')):
            if not shadow.get(nom, '!').startswith(('!', '*')):
                signaler('INFO', 'comptes', f'compte humain actif : {nom} (UID {uid}, {shell})')


def fichiers_sudoers() -> list[str]:
    fichiers = ['/etc/sudoers']
    for f in sorted(glob.glob('/etc/sudoers.d/*')):
        nom = os.path.basename(f)
        if '.' in nom or nom.endswith('~'):
            signaler('INFO', 'sudo', f'{f} ignoré par sudo (point ou ~ dans le nom)')
        else:
            fichiers.append(f)
    return fichiers


def controle_sudo() -> None:
    for f in fichiers_sudoers():
        try:
            st = os.stat(f)
            if st.st_uid != 0 or st.st_mode & (stat.S_IWGRP | stat.S_IWOTH):
                signaler('CRITIQUE', 'sudo', f'{f} modifiable par un autre que root ({stat.filemode(st.st_mode)})')
        except OSError:
            continue
        for ligne in utiles(lire(f)):
            if 'NOPASSWD' in ligne:
                signaler('CRITIQUE', 'sudo', f'{f} : « {ligne} »')


def commandes_root() -> list[tuple[str, str]]:
    """(programme, origine) lancés par root : cron système et unités systemd locales."""
    trouve = []
    for f in ['/etc/crontab', *sorted(glob.glob('/etc/cron.d/*'))]:
        for ligne in utiles(lire(f)):
            mots = ligne.split()
            if len(mots) > 6 and mots[5] == 'root' and not re.match(r'^\w+=', ligne):
                trouve.append((mots[6], f))
    for ligne in utiles(lancer('crontab', '-l', '-u', 'root').splitlines()):
        mots = ligne.split()
        if len(mots) > 5:
            trouve.append((mots[5], 'crontab de root'))
    for dossier in ('/etc/cron.hourly', '/etc/cron.daily', '/etc/cron.weekly', '/etc/cron.monthly'):
        trouve += [(f, dossier) for f in sorted(glob.glob(f'{dossier}/*'))]
    for unite in sorted(glob.glob('/etc/systemd/system/*.service')):
        texte = lire(unite)
        if any(l.strip().startswith('User=') and l.split('=', 1)[1].strip() not in ('', 'root') for l in texte):
            continue
        for l in texte:
            if l.strip().startswith('ExecStart'):
                commande = l.split('=', 1)[1].lstrip('-@:+!')
                try:
                    mots = shlex.split(commande)
                except ValueError:
                    continue
                trouve += [(m, unite) for m in mots if m.startswith('/')][:2]   # programme et script éventuel
    return trouve


def controle_fichiers(conf: dict[str, set[str]]) -> None:
    for programme, origine in commandes_root():
        if os.path.exists(programme):
            raison = modifiable_par_autrui(programme)
            if raison:
                signaler('CRITIQUE', 'fichiers', f'{programme} lancé par root ({origine}) : {raison}')
    sortie = lancer('find', '/', '-xdev', '-type', 'f', '-perm', '-o+w')
    for f in sortie.splitlines():
        if not f.startswith(TEMPORAIRES):
            signaler('ALERTE', 'fichiers', f'{f} modifiable par tous')
    for f in lancer('find', '/', '-xdev', '-type', 'f', '-perm', '/6000', '-perm', '/111').splitlines():   # exécutables seulement
        if f in conf['suid']:
            continue
        if not lancer('dpkg', '-S', f).strip():
            signaler('ALERTE', 'fichiers', f'{f} est SUID/SGID et n\'appartient à aucun paquet')


def controle_ssh(conf: dict[str, set[str]]) -> None:
    config = dict(l.split(' ', 1) for l in lancer('sshd', '-T').splitlines() if ' ' in l)
    if not config:
        signaler('INFO', 'ssh', 'sshd -T indisponible : configuration SSH non vérifiée')
    if config.get('passwordauthentication') == 'yes':
        signaler('ALERTE', 'ssh', 'authentification par mot de passe active')
    if config.get('kbdinteractiveauthentication') == 'yes':
        signaler('ALERTE', 'ssh', 'authentification « clavier interactif » active')
    if config.get('permitrootlogin', 'no') not in ('no', 'prohibit-password', 'without-password'):
        signaler('ALERTE', 'ssh', f'connexion de root autorisée ({config["permitrootlogin"]})')
    maisons = ['/root'] + [l.split(':')[5] for l in lire('/etc/passwd') if len(l.split(':')) > 5]
    for maison in sorted(set(maisons)):
        fichier = Path(maison) / '.ssh' / 'authorized_keys'
        if not fichier.is_file():
            continue
        for ligne in lancer('ssh-keygen', '-lf', str(fichier)).splitlines():
            mots = ligne.split()
            if len(mots) >= 2 and mots[1] not in conf['cles']:
                commentaire = ' '.join(mots[2:-1]) or '(sans commentaire)'
                signaler('CRITIQUE', 'ssh', f'clé non autorisée dans {fichier} : {mots[1]} {commentaire}')


def controle_services(conf: dict[str, set[str]]) -> None:
    for proto, option in (('tcp', '-tlnpH'), ('udp', '-ulnpH')):
        for ligne in lancer('ss', option).splitlines():
            mots = ligne.split()
            if len(mots) < 5:
                continue
            adresse, port = mots[3].rsplit(':', 1)
            if adresse.startswith(('127.', '[::1]', '%lo')) or f'{port}/{proto}' in conf['ports']:
                continue
            processus = re.findall(r'"([^"]+)"', ligne)
            signaler('ALERTE', 'services', f'port {port}/{proto} ouvert sur {adresse} '
                                           f'({", ".join(sorted(set(processus))) or "processus inconnu"})')
    for unite in sorted(glob.glob('/etc/systemd/system/*.service') + glob.glob('/etc/systemd/system/*.timer')):
        if os.path.isfile(unite) and not os.path.islink(unite) and os.path.basename(unite) not in conf['unites']:
            etat = lancer('systemctl', 'is-enabled', os.path.basename(unite)).strip() or 'inconnu'
            signaler('ALERTE', 'services', f'unité installée à la main : {unite} ({etat})')


def controle_journaux(seuil: int = 10) -> None:
    lignes = lancer('journalctl', '-u', 'ssh', '-u', 'sshd', '--no-pager', '-o', 'cat').splitlines()
    for f in sorted(set(glob.glob('/var/log/**/auth.log*', recursive=True))):
        lignes += lire(f)
    echecs: dict[str, int] = {}
    for l in lignes:
        m = re.search(r'Failed (?:password|publickey) for .* from (\S+)', l)
        if m:
            echecs[m.group(1)] = echecs.get(m.group(1), 0) + 1
    for ip, n in sorted(echecs.items(), key=lambda x: -x[1]):
        if n > seuil:
            signaler('ALERTE', 'journaux', f'{ip} : {n} échecs de connexion SSH')
    vues = set()
    for l in lignes:
        m = re.search(r'Accepted \S+ for (\S+) from (\S+)', l)
        if m and echecs.get(m.group(2), 0) > seuil and m.groups() not in vues:   # une faute de frappe n'est pas une attaque
            vues.add(m.groups())
            signaler('CRITIQUE', 'journaux', f'connexion réussie de « {m.group(1)} » depuis {m.group(2)}, '
                                             f'après {echecs[m.group(2)]} échec(s) : {l.strip()[:60]}…')


def controle_systeme() -> None:
    maj = [l for l in lancer('apt', 'list', '--upgradable').splitlines() if '-security' in l]
    if maj:
        signaler('INFO', 'système', f'{len(maj)} mise(s) à jour de sécurité en attente')
    if os.path.exists('/var/run/reboot-required'):
        signaler('ALERTE', 'système', 'redémarrage nécessaire (noyau ou bibliothèque mis à jour)')


# ---------------------------------------------------------------------------- rapport

def ecrire_rapport(texte: list[str]) -> list[Constat]:
    RAPPORTS.mkdir(mode=0o700, parents=True, exist_ok=True)
    jour = datetime.date.today().isoformat()
    precedents = sorted(RAPPORTS.glob('rapport-*.txt'))         # le plus récent, celui du jour compris
    anciens = set(lire(precedents[-1])) if precedents else set()
    (RAPPORTS / f'rapport-{jour}.txt').write_text('\n'.join(texte) + '\n', encoding='utf-8')
    nouveaux = [c for c in constats if c.ligne() not in anciens]
    (RAPPORTS / f'nouveautes-{jour}.txt').write_text(''.join(c.ligne() + '\n' for c in nouveaux), encoding='utf-8')
    syslog.openlog('audit-valtorine', facility=syslog.LOG_AUTH)
    for c in nouveaux:
        if c.niveau != 'INFO':
            syslog.syslog(syslog.LOG_CRIT if c.niveau == 'CRITIQUE' else syslog.LOG_WARNING, c.ligne())
    syslog.syslog(syslog.LOG_INFO, f'{len(constats)} constat(s), dont {len(nouveaux)} nouveau(x)')
    for prefixe in ('rapport-', 'nouveautes-'):
        for vieux in sorted(RAPPORTS.glob(f'{prefixe}*.txt'))[:-GARDER]:
            vieux.unlink()
    return nouveaux


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--rapport', action='store_true', help=f'écrire le rapport du jour dans {RAPPORTS}')
    parser.add_argument('--json', action='store_true', help='sortie JSON')
    parser.add_argument('--config', default=CONFIG, help=f'listes autorisées (défaut : {CONFIG})')
    args = parser.parse_args()
    if os.geteuid() != 0:
        print('audit-valtorine : à lancer en root (sudo).', file=sys.stderr)
        return 3
    conf = lire_config(args.config)
    if not os.path.exists(args.config):
        signaler('INFO', 'config', f'{args.config} absent : aucun port, clé ni unité autorisés')

    for controle in (controle_comptes, controle_sudo, lambda: controle_fichiers(conf), lambda: controle_ssh(conf),
                     lambda: controle_services(conf), controle_journaux, controle_systeme):
        try:
            controle()
        except Exception as e:                       # un contrôle cassé ne doit pas masquer les autres
            signaler('ALERTE', 'outil', f'contrôle en échec : {type(e).__name__} : {e}')

    constats.sort(key=lambda c: (-NIVEAUX[c.niveau], c.categorie, c.message))
    compte = {n: sum(c.niveau == n for c in constats) for n in NIVEAUX}
    texte = [c.ligne() for c in constats]
    texte.append(f'-- {compte["CRITIQUE"]} critique(s), {compte["ALERTE"]} alerte(s), {compte["INFO"]} info(s)')
    if args.rapport:
        nouveaux = ecrire_rapport(texte)
        texte.append(f'-- {len(nouveaux)} nouveauté(s) depuis le rapport précédent')
    print(json.dumps([asdict(c) for c in constats], ensure_ascii=False, indent=2) if args.json else '\n'.join(texte))
    return 2 if compte['CRITIQUE'] else 1 if compte['ALERTE'] else 0


if __name__ == '__main__':
    try:
        sys.exit(main())
    except Exception as e:
        print(f'audit-valtorine : erreur : {e}', file=sys.stderr)
        sys.exit(3)

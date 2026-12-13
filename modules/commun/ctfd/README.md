# Idée : suivre la progression avec CTFd

> Document formateur : contient les réponses des TP. Ne pas distribuer. Idée notée le 30/11/2026, après le jour 1 de Linux 1.
> Commune à tous les modules (Linux 1, Linux 2, reverse) : principe et choix d'outil ici, puis une section de drapeaux par module.
> Rangée dans un sous-dossier de `commun/` exprès : `archive.py` n'embarque que les `.md` à la racine de `commun/`.

## Pourquoi

Constat du jour 1 de Linux 1 (16 étudiants) :

- étudiants très passifs : 1 seul a appelé le formateur pour valider un jalon, 3 sur 16 participent à la correction ;
- écarts de rythme : certains n'ont pas fini la phase 1 en 3 h et prennent du retard sur le groupe ;
- le formateur passe déjà voir chacun 1 à 2 fois par créneau, mais sans vue d'ensemble en temps réel.

Objectif : **voir en direct où en est chacun** et donner un rythme, sans revenir à la validation automatique des jalons (facile à contourner, écartée).

## Le principe

[CTFd](https://ctfd.io/) (plateforme de CTF open source, auto-hébergée avec Docker). Chaque question du TP à réponse exacte devient un **drapeau** à saisir ; le formateur voit qui a trouvé quoi, et quand. Format naturel pour des étudiants en cyber.

- **Suivi, pas notation** : les réponses sont identiques pour tous et peuvent circuler. Les jalons de configuration restent vérifiés en vrai, au tour de table.
- **Classement masqué** (ou par équipes) pour éviter la compétition qui décourage ceux qui traînent.
- **Indices payants** : reprennent les indices gradués de l'annexe des TP ; le formateur voit qui en a eu besoin.
- Si un jour on veut noter : drapeaux propres à chaque étudiant (dérivés du `machine-id` de sa VM, par exemple), à concevoir.

## CTFd ou le Moodle de l'école

| | CTFd auto-hébergé | Moodle de l'école |
|---|---|---|
| Contenu | reste chez le formateur (prestataire : propriété du contenu) | stocké chez l'école : vérifier la clause de propriété intellectuelle du contrat ; n'y mettre que le minimum |
| Données étudiants | le formateur en est responsable (RGPD) : pseudo ou prénom, pas d'e-mail, tout effacer après la session | gérées par l'école, comptes existants |
| Mise en place | un serveur ou un VPS, Docker | rien à installer, outil à découvrir |

Choix retenu pour l'instant : **CTFd**.

## Types de drapeaux

- **Valeur observée** : n'existe que si la manipulation est faite (adresse vue dans `tcpdump`, IP de l'attaquant…). Les meilleurs indicateurs de progression.
- **QCM** : questions de compréhension ; réponses A, B, C dans l'énoncé, la lettre comme drapeau (à vérifier selon la version de CTFd).
- **Réponse courte** : commande ou valeur à connaître, plusieurs variantes acceptées.

# Linux 1

## TP1 — Premier jour chez Valtorine (esquisse)

| Phase | Question | Drapeau | Type |
|---|---|---|---|
| 1.1 | Version d'Ubuntu de `srv` | `26.04` | valeur observée |
| 1.1 | Port en écoute anormal | `4444` | valeur observée |
| E1 | Compte qui peut devenir root sans mot de passe | `support` | valeur observée |
| E1 | Fichier qui lui donne ce droit | `/etc/sudoers.d/99-support` | valeur observée |
| E2 | Script lancé par root et modifiable par tous | `/usr/local/bin/sauvegarde.sh` | valeur observée |
| E2 | Heure de son exécution | `02:30` (variantes : `2h30`) | valeur observée |
| E3 | Mot de passe du compte du prestataire | `Presta2024!` | valeur observée |
| E4 | Adresse IP qui a le plus échoué | `198.51.100.23` | valeur observée |
| E4 | Nombre d'échecs | `312` | valeur observée |
| E4 | Compte utilisé pour entrer, et quand | `support`, `2026-10-19 03:12:44` (variantes) | valeur observée |
| E5 | Serveur vers lequel `/etc/shadow` est envoyé | `203.0.113.50` | valeur observée |
| E5 | Unité qui expose le système de fichiers | `presta-debug.service` | valeur observée |
| 2.5 | Commentaire de la clé du prestataire | `presta@infogerance-express` | valeur observée |
| 2.5 | Nombre de fichiers `authorized_keys` qui la contiennent | `2` | valeur observée |
| 1.5 | Ce que change `sudo-rs` | lettre | QCM |
| 1.6 | Pourquoi `su - controle` échoue et pas `sudo -u controle` | lettre | QCM |
| 2.1 | Contre quoi la clé SSH protège, et contre quoi pas | lettres | QCM |

## TP2 — Réseau et filtrage

| # | Phase | Question | Drapeau | Type | Points |
|---|---|---|---|---|---|
| 1 | 1.1 | Sur `gw`, adresse de la carte NAT | `10.0.2.15` | valeur observée | 25 |
| 2 | 1.1 | Passerelle par défaut de `gw` | `10.0.2.2` | valeur observée | 25 |
| 3 | 1.2 | Interface de `gw` sur le réseau interne `lan` | `enp0s9` | valeur observée | 50 |
| 4 | 1.3 | Routage sans NAT, `client` fait `ping 1.1.1.1` : adresse source vue par `tcpdump` sur `enp0s3` de `gw` | `10.42.10.30` | valeur observée | 100 |
| 5 | 1.3 | Pourquoi la réponse ne revient jamais ? A. pare-feu de `gw` · B. personne au-delà de `gw` ne route vers `10.42.10.0/24` · C. pas de route par défaut sur `client` | `B` | QCM | 50 |
| 6 | 2.2 | Avec `masquerade`, adresse source vue sur `enp0s3` | `10.0.2.15` | valeur observée | 100 |
| 7 | 2.3 | Pourquoi `ct state established,related` en premier | lettre | QCM | 50 |
| 8 | 2.3 | Entre `masquerade` et `snat`, lequel prend l'adresse de l'interface au passage ? | `masquerade` | réponse courte | 50 |
| 9 | 2.3 | Pourquoi `iptables -L` ne montre pas vos règles | lettre | QCM | 50 |
| 10 | 2.3 | Commande qui affiche tout le jeu de règles | `nft list ruleset` (avec ou sans `sudo`) | réponse courte | 25 |
| 11 | 3.2 | Adresse de l'interface LAN de pfSense juste après l'installation, avant l'option 2 | `192.168.1.1` | valeur observée | 25 |
| 12 | 3.4 | Pourquoi `client` ne sort plus, sans aucune règle écrite ? | lettre | QCM | 75 |
| 13 | 3.4 | Ports ouverts par la règle « anti-lockout » de l'interface ADMIN | `80,443` (variantes) | valeur observée | 75 |
| 14 | 3.4 | Adresse vers laquelle le NAT sortant traduit le LAN | adresse WAN de pfSense (`10.0.2.x`, Réseau NAT) : drapeau par expression régulière | valeur observée | 75 |
| 15 | 4.3 | Résultat de `dig +short www.debian.org @8.8.8.8` depuis `client`, politique appliquée | `timed out` (variantes : délai dépassé) | valeur observée | 100 |
| 16 | 4.3 | Deux postes du LAN se parlent-ils à travers pfSense ? | `non` | réponse courte | 75 |
| 17 | 4.4 | Ordre d'évaluation des règles d'une interface pfSense | lettre | QCM | 50 |
| 18 | 4.5 | Ce que `config.xml` contient de sensible (plusieurs réponses) | lettres | QCM | 75 |

Indicateurs de progression les plus fiables : **4, 6 et 15** (routage sans NAT, NAT, politique pfSense appliquée). Les drapeaux de la phase 2 (7 à 10) sont à renuméroter selon la nouvelle phase 2 (reprise du pare-feu du prestataire) ; on peut y ajouter un drapeau par défaut trouvé (ex. « famille de table qui laisse passer IPv6 » : `ip`).

# Reverse

Le format s'y prête encore mieux : en rétro-ingénierie, beaucoup de réponses sont naturellement des valeurs exactes (adresse d'une fonction, clé ou mot de passe retrouvé dans un binaire, valeur d'une constante, chaîne déchiffrée). Drapeaux à écrire à partir des TP du module.

# Linux 2

À écrire avec la refonte du module.

# Mise en place

## À vérifier avant de se lancer

- Version de CTFd : format d'import (CSV ou JSON), questions à choix, indices payants, masquage du classement.
- pfSense CE installé par les étudiants : adresse LAN par défaut (`192.168.1.1`) et ports de la règle anti-lockout.
- Hébergement : serveur ou VPS, nom de domaine, HTTPS ; comptes étudiants (pseudo), effacement des données en fin de session.

## Prochaines étapes

1. Installer CTFd : playbook Ansible et script d'import dans [`deploiement/`](deploiement/README.md). L'import est testé sur CTFd 3.8.9 ; le déploiement complet reste à faire une fois sur le serveur retenu.
2. Écrire les fichiers d'import du TP1 et du TP2 : énoncés complets, variantes acceptées, indices payants.
3. Essayer en séance sur une phase, puis étendre aux TP3 et TP4 si l'effet sur la participation est visible.

# Reverse

Le module `reverse1` est construit comme un mini CTF : les épreuves, leurs réponses et leurs indices payants sont **générés** chaque année. Voir [`modules/reverse1/ctf/README.md`](../../reverse1/ctf/README.md) ; le fichier à importer est `dist/modules/reverse1/ctf/<année>/formateur/ctfd.csv` (colonnes à vérifier sur la version de CTFd installée).

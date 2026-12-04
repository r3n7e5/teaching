---
marp: true
theme: eliden
paginate: true
title: "Linux — Administration avancée : introduction"
lang: fr-FR
---

<!-- _class: titre -->
<!-- _paginate: skip -->

### Introduction

# Linux — Administration avancée

**Renan DARCEL**

---

<!-- formateur -->

## whoami

<div class="cartes trois">
<div>

**D'où je viens**

Ancien élève de l'ESIEA : j'étais assis à votre place.

</div>
<div>

**Ce que j'ai fait**

La sécurité au ministère des Armées, comme ingénieur puis manager. Puis entrepreneur, dans l'édition de logiciels.

</div>
<div>

**Pourquoi je suis là**

Formateur depuis plus de dix ans, en MS-SSI puis en Bachelor Cybersécurité : transmettre ce que le terrain apprend.

</div>
</div>

<div class="question">Et vous : qui a déjà administré un serveur ?</div>

<!--
⏱ 0:00 → 0:05
Diapo retirée de la version étudiant.
Anecdote : base de données de production en service managé chez un hébergeur français. L'application consomme trop de ressources : l'hébergeur coupe le service du jour au lendemain, sans préavis. Et les sauvegardes étaient chez lui, derrière le service coupé : impossible de les récupérer. Le comble.
Deux leçons :
1. On n'est jamais assez préparé quand ça casse.
2. Une sauvegarde chez le même fournisseur que la production n'est pas une sauvegarde : au moins une copie ailleurs (règle 3-2-1).
(Éventuellement : un service managé ne transfère pas la responsabilité — conditions, quotas, surveiller sa consommation.)
À main levée : qui a déjà administré un serveur ? installé un Linux ? utilisé pfSense ?
-->

---

## cat sommaire.txt

1. Le métier d'administrateur
2. Les fondamentaux
3. La mission
4. Les règles du jeu
5. Mise en route

---

<!-- _class: chapitre -->

### 01

# Le métier d'administrateur

<!--
⏱ 0:05 → 0:25 (dont 5 min sur « l'erreur de l'IA »)
-->

---

## find / -name linux

- **Serveurs et cloud** : la grande majorité des serveurs web
- **Supercalculateurs** : 100 % du TOP500
- **IA** : les modèles sont entraînés et servis sur des serveurs Linux
- **Conteneurs** : Docker, Kubernetes
- **Embarqué et mobile** : box, routeurs, Android
- **Sur votre poste** : WSL, Chromebook, Steam Deck
- **Cybersécurité** : distributions offensives, sondes, SIEM

> La question n'est pas de savoir si vous administrerez du Linux, mais quand.

<!--
Le TOP500 est à 100 % Linux depuis novembre 2017. Ne citer d'autres chiffres qu'après vérification.
Si une question vient sur l'histoire : 1969 Unix aux Bell Labs (Thompson, Ritchie) · 1973 Unix réécrit en C · 1983 GNU (Stallman) · 1991 le noyau Linux (Torvalds) · 2026 noyau 7.x.
Anecdotes possibles : l'hélicoptère Ingenuity, sur Mars, tournait sous Linux ; les plateformes de trading ; les automates industriels récents.
Famille Unix : Linux et les BSD partagent l'héritage d'Unix. FreeBSD est la base de pfSense et OPNsense (TP2) : les réflexes se transposent. L'idée n'est pas de rester sur Linux à tout prix, mais de choisir le bon système pour le besoin.
Enchaînement : Linux est partout → il bouge vite (veille) → ces métiers l'utilisent (apropos admin).
-->

---

## tail -f veille.log

La veille fait partie du métier : une faille annoncée le matin peut être exploitée le soir.

| Actualité (automne 2026) | Ce que ça change pour l'admin |
|---|---|
| **Linux 7.3** : cycle record, beaucoup de contributions assistées par IA | probable prochaine version LTS du noyau |
| **Ubuntu 26.04 LTS** : `sudo` et les commandes de base réécrits en Rust | plus de sécurité mémoire ; des comportements changent, à vérifier |
| **Faille TCP du noyau** (CVE-2026-98432) : exploit root à distance signalé | mettre à jour le noyau… **et redémarrer** |
| **Faille APT** (CVE-2026-109518) : un paquet remplacé après sa vérification | dépôts en **HTTPS**, mises à jour appliquées |

<!--
À METTRE À JOUR avant chaque promo.
Vérifié fin novembre 2026 :
- Linux 7.3 sorti le 18 octobre 2026 (LWN, articles 1101143 et 1100241) ; LWN l'annonce comme prochaine LTS.
- Ubuntu 26.04 LTS (23 avril 2026) : sudo-rs par défaut (ancien sudo renommé sudo.ws) ; rust-coreutils sauf cp, df, mv, rm, true (notes de version Ubuntu).
- CVE-2026-98432 : use-after-free dans les options IPv4 des connexions TCP, depuis le noyau 4.4 ; CVSS 9.8 mais Red Hat l'évalue plus bas (course à gagner) ; Anthropic a signalé un exploit root à distance contre les écouteurs Multipath TCP, non publié ; corrigé en 7.3 et dans les branches maintenues (Red Hat, Akamai, Sophos).
- CVE-2026-109518 : APT, HTTP seulement, avec Acquire::Retries non nul ; Ubuntu la classe haute (7.7), pas critique ; HTTPS protège (trackers Debian et Ubuntu).
Question à la salle : « Lesquelles de ces actualités concernent vos futures VM ? » (Ubuntu, APT, noyau : toutes.)
-->

---

## apropos admin

Des métiers différents, un socle commun : **Linux**.

| Métier | Ce qu'il fait avec Linux |
|---|---|
| **Administrateur systèmes et réseaux** | installe, sécurise et maintient les serveurs |
| **DevOps / SRE** | automatise les déploiements, garantit la disponibilité |
| **Ingénieur cloud** | construit l'infrastructure, presque toujours sous Linux |
| **Analyste SOC** | lit les journaux, détecte et qualifie les attaques |
| **Pentesteur** | attaque des systèmes… souvent Linux, depuis un poste Linux |

<!--
Message : quel que soit le métier cyber visé, savoir administrer un Linux est un prérequis. On défend mieux ce qu'on sait administrer, et on attaque mieux ce qu'on comprend.
-->

---

## crontab -l

Le quotidien d'un administrateur :

<div class="cartes trois">
<div>

**Le run**

- mises à jour de sécurité
- comptes et accès
- sauvegardes
- supervision

</div>
<div>

**Le build**

- nouveaux serveurs et services
- migrations
- automatisation
- documentation

</div>
<div>

**L'imprévu**

- pannes et incidents
- alertes de sécurité
- demandes urgentes
- astreintes

</div>
</div>

**Les compétences** : système, réseau, scripting, sécurité, automatisation… et rigueur, méthode, sang-froid, communication.

<!--
Compétences humaines à illustrer : rigueur (on documente ce qu'on change), méthode (on diagnostique avant de corriger), sang-froid (la panne arrive à 3 h du matin), communication (expliquer un incident à un non-technicien), curiosité (la veille).
« Run » : maintenir en condition opérationnelle (MCO) et de sécurité (MCS). La plus grosse part du temps, et la moins visible.
« Build » : les projets.
« L'imprévu » : ce qui fait la réputation d'un admin, le diagnostic sous pression.
-->

---

## man admin

Administrer en production, c'est **garantir**, chaque jour :

<div class="cartes">
<div>

**Disponibilité**

Le service tourne, et repart seul quand il tombe.

</div>
<div>

**Sécurité**

Seuls les bons accès, au strict nécessaire.

</div>
<div>

**Traçabilité**

On sait qui a fait quoi, et quand.

</div>
<div>

**Restauration**

On sait revenir en arrière, et on l'a testé.

</div>
</div>

<!--
Rappel de l'anecdote du début, en une phrase, sur la carte « Restauration » : des sauvegardes coupées en même temps que la production, ce n'est pas une sauvegarde.
-->

---

## diff admin-2016 admin-2026

<div class="colonnes">
<div>

**Hier**

- Connaître les commandes par cœur
- Chercher dans la doc et les forums
- Écrire ses scripts à la main

</div>
<div>

**Aujourd'hui**

- L'IA propose commandes, scripts et playbooks
- L'admin **comprend**, **vérifie**, **diagnostique**
- Et c'est toujours lui qui **en répond**

</div>
</div>

<div class="astuce">

Une commande que vous ne savez pas expliquer n'a rien à faire sur un serveur de production.

</div>

---

## cat ia-admin.txt

L'IA, un collègue très rapide… qui se trompe avec aplomb.

<div class="colonnes">
<div>

**Elle aide à**

- expliquer un message d'erreur ou un journal
- proposer une commande, un script, une configuration
- rédiger une documentation
- relire un fichier de configuration

</div>
<div>

**Elle peut aussi**

- inventer une option qui n'existe pas
- proposer une commande dangereuse qui « marche »
- faire fuiter vos données, si vous lui collez secrets et journaux
- agir sans contrôle, si on lui donne la main sur un serveur

</div>
</div>

<div class="astuce">

**À vous** : vérifier, tester hors production, décider, et répondre de ce qui tourne.

</div>

---

## cat reponse-ia.txt

<div class="chat">
<div class="q">

Mon site affiche « 403 Forbidden » et nginx dit « Permission denied » sur `/var/www/site`. Comment je corrige ?

</div>
<div class="r">

Le serveur web n'a pas les droits sur vos fichiers. Lancez simplement :
`sudo chmod -R 777 /var/www`
Le problème sera résolu.

</div>
</div>

<div class="question">Ça marche. Qu'est-ce qui ne va pas ?</div>

<!--
Laisser la salle trouver :
- 777 : tout utilisateur du serveur peut modifier le site (défiguration, dépôt d'un webshell) et l'exécuter ;
- -R sur tout /var/www, pas seulement le site concerné ;
- la vraie cause n'est pas cherchée : propriétaire des fichiers, droit x manquant sur un répertoire parent (namei -l /var/www/site/index.html) ;
- la bonne réponse : comprendre, puis donner le minimum (lecture pour www-data).
Conclusion : la commande « marche », et c'est précisément le problème.
-->

---

<!-- _class: chapitre -->

### 02

# Les fondamentaux

<!--
⏱ 0:25 → 1:00 — 11 diapos
-->

---

## uname -a

<div class="colonnes d-1-2">
<div>

- Le **noyau** est le seul à parler au matériel
- Les programmes lui demandent tout par des **appels système** : ouvrir un fichier, créer un processus, envoyer un paquet
- **root** : l'utilisateur à qui le noyau ne refuse (presque) rien
- Une faille du noyau compromet **toute la machine** : d'où la veille

</div>
<div class="pile">
<div>Vous : shell, commandes</div>
<div>Espace utilisateur : services, programmes, bibliothèques</div>
<div>Noyau Linux : processus, mémoire, fichiers, réseau, pilotes</div>
<div>Matériel : processeur, mémoire, disques, cartes réseau</div>
</div>
</div>

<!--
Faire le lien avec la diapo de veille : la faille TCP est dans le noyau, donc tout ce qui tourne au-dessus est exposé.
L'admin travaille dans l'espace utilisateur, mais règle le comportement du noyau (sysctl, nftables au TP2).
Pourquoi « (presque) » : le noyau peut refuser des actions à root.
- Modules de sécurité (AppArmor, actif par défaut sous Ubuntu ; SELinux) : une politique peut interdire à un processus root des fichiers ou des actions.
- Capacités (capabilities) : le pouvoir de root est découpé en une quarantaine de droits (ports < 1024, charger un module, changer l'heure…) qu'on peut retirer à un processus. C'est ce que fait CapabilityBoundingSet= dans le durcissement systemd du TP1, phase 3.
- Conteneurs : root dans un conteneur n'est pas root sur l'hôte (espaces de noms, user namespaces).
- Verrouillage du noyau (lockdown) : avec Secure Boot, même root ne charge pas de module non signé et ne lit pas directement la mémoire du noyau.
- seccomp : on peut interdire certains appels système à un processus, root compris.
-->

---

<!-- _class: frise -->

## systemd-analyze

- **UEFI** le micrologiciel initialise le matériel et lance le chargeur de démarrage
- **GRUB** choisit le noyau et le charge en mémoire
- **Noyau** détecte le matériel et monte le système de fichiers racine
- **PID 1** systemd démarre les services en parallèle, dans l'ordre de leurs dépendances
- **Login** la console ou SSH : à vous

Une panne au démarrage ? On sait à quelle étape regarder : `systemd-analyze`, `journalctl -b`.

<!--
Préparer le TP1 (phase 3 : systemd, le PID 1) et les exercices de panne du jour 4 (mode rescue, mot de passe root perdu : on intervient au niveau de GRUB).
-->

---

## ls /

Tout est fichier : la configuration, les journaux, les processus, les périphériques.

| Répertoire | Ce qu'on y trouve |
|---|---|
| `/etc` | la configuration du système et des services |
| `/var/log` · `/var/lib` | les journaux · les données des services |
| `/home` · `/root` | les dossiers des utilisateurs · celui de root |
| `/usr` · `/opt` · `/usr/local` | les programmes : ceux du système · ceux ajoutés à la main |
| `/proc` · `/sys` · `/dev` | le noyau, les processus et les périphériques, vus comme des fichiers |
| `/tmp` | l'espace temporaire, ouvert à tous |

<div class="question">Où un intrus cacherait-il ses traces ?</div>

<!--
Réponses attendues : /etc (sudoers.d, cron.d, systemd/system), /opt, /var/log, les dossiers personnels (~/.ssh/authorized_keys), /tmp.
C'est exactement le terrain de l'enquête du TP1 : ne pas en dire plus.
-->

---

## id

<div class="colonnes">
<div>

- Chaque compte a un **UID**, chaque groupe un **GID**
- **root = UID 0** : le noyau ne lui refuse (presque) rien
- `/etc/passwd` : les comptes
- `/etc/shadow` : les empreintes des mots de passe, lisibles par root seul
- `/etc/group` : les groupes et leurs membres
- **sudo** : agir en root, selon `/etc/sudoers` et `/etc/sudoers.d/`

</div>
<div class="log">

```text
$ id alice
uid=1001(alice) gid=1001(alice)
groups=1001(alice),27(sudo)

$ getent passwd alice
alice:x:1001:1001:Alice:/home/alice:/bin/bash
```

</div>
</div>

<!--
« (presque) » : voir les exemples dans les notes de la diapo uname -a (AppArmor, capacités, conteneurs, lockdown, seccomp).
Question à la salle : « Qui peut devenir root sur une machine ? Comment le savoir ? »
Ne pas répondre complètement : c'est la question E1 de l'enquête. Indice à laisser : « le groupe sudo n'est pas la seule porte ».
-->

---

## ls -l /srv/projet

<div class="log">

```text
-rw-r-----  1 alice  admins   4096 nov. 28 10:12 rapport.txt
-rwxr-xr-x  1 root   root      812 nov. 28 09:40 sauvegarde.sh
-rwxrwxrwx  1 root   root      812 nov. 28 09:41 nettoyage.sh
-rwsr-xr-x  1 root   root    55680 nov. 28 09:45 outil
drwxrwxrwt  2 root   root     4096 nov. 28 09:50 depot
```

</div>

1er caractère : `-` fichier, `d` répertoire, `l` lien · puis **r** = 4 · **w** = 2 · **x** = 1, pour le propriétaire, le groupe, les autres

<div class="question">Qui peut faire quoi ? Lequel de ces fichiers vous inquiète ?</div>

<!--
Faire lire ligne par ligne :
- rapport.txt : alice lit et écrit, le groupe admins lit, les autres rien (640) ;
- sauvegarde.sh : tout le monde lit et exécute, seul root modifie (755) ;
- nettoyage.sh : 777, n'importe qui peut le modifier ; s'il est lancé par root (cron), c'est une escalade de privilèges → c'est la question E2 de l'enquête ;
- outil : le « s » = SUID, il s'exécute avec les droits de root, quel que soit l'utilisateur (find / -perm -4000) ;
- depot : le « t » = sticky bit, tout le monde y écrit, mais chacun ne supprime que ses propres fichiers (comme /tmp).
Rappel : sur un répertoire, w = créer et supprimer n'importe quel fichier.
-->

---

## stat -c '%A %a %n' /srv/projet/*

| Droits | Octal | Nom | Qui peut quoi |
|---|---|---|---|
| `-rw-r-----` | 640 | `rapport.txt` | alice lit et écrit, le groupe admins lit, les autres rien |
| `-rwxr-xr-x` | 755 | `sauvegarde.sh` | tous lisent et exécutent, seul root modifie |
| `-rwxrwxrwx` | 777 | `nettoyage.sh` | **danger** : n'importe qui le modifie ; lancé par root, c'est une escalade de privilèges |
| `-rwsr-xr-x` | 4755 | `outil` | **SUID** : s'exécute avec les droits de root, quel que soit l'utilisateur |
| `drwxrwxrwt` | 1777 | `depot/` | répertoire avec **sticky bit** : tout le monde y écrit, chacun ne supprime que ses fichiers (comme `/tmp`) |

Pour les trouver : `find / -perm -o+w -type f` (modifiables par tous) · `find / -perm -4000` (SUID)

<!--
Correction de l'exercice précédent. Le 4e chiffre de l'octal porte les droits spéciaux : 4 = SUID, 2 = SGID, 1 = sticky bit.
Ne pas trop insister sur nettoyage.sh : la question E2 de l'enquête porte sur ce cas, sur un vrai serveur.
-->

---

## ps -ef

<div class="colonnes">
<div>

- Un programme qui tourne = un **processus** : un PID, un propriétaire, un parent
- **PID 1** = systemd, l'ancêtre de tous les processus
- **Signaux** : `kill -TERM` (15, par défaut) demande l'arrêt, `kill -KILL` (9) l'impose
- Un **service** = un processus lancé et surveillé par systemd
- Qui écoute sur le réseau ? `ss -tlnp`

</div>
<div class="log">

```text
$ systemctl status ssh
● ssh.service - OpenBSD Secure Shell server
     Active: active (running)
   Main PID: 812 (sshd)

$ systemctl start | stop | restart | enable ssh
```

</div>
</div>

<!--
Lien TP1 : phase 3 (écrire son propre service, le tuer, le voir redémarrer) et question E5 de l'enquête (qui écoute sur le port 4444 ?).
-->

---

## apt policy

<div class="colonnes">
<div>

- Une **distribution** = le noyau Linux + des outils + un gestionnaire de paquets + des choix
- Les paquets viennent de **dépôts signés** : `apt` vérifie la signature avant d'installer
- `apt update` : les listes · `apt upgrade` : les mises à jour · `apt install` : un paquet

</div>
<div>

| Besoin | Système |
|---|---|
| Serveur | Debian, Ubuntu LTS |
| Support éditeur | RHEL, Rocky Linux |
| Conteneurs | Alpine |
| Tests d'intrusion | Kali |
| Pare-feu | pfSense, OPNsense (FreeBSD) |

</div>
</div>

<!--
On choisit le système selon le besoin, pas par habitude. Linux et les BSD partagent l'héritage d'Unix : les réflexes se transposent (pfSense au TP2).
Lien avec la veille : la faille APT montre que même un dépôt signé se protège aussi par HTTPS.
-->

---

## lsblk

<div class="colonnes">
<div>

- **Disque** → **partitions** → (LVM : volumes logiques) → **système de fichiers** (ext4, xfs) → **monté** dans l'arborescence
- `/etc/fstab` : ce qui est monté au démarrage
- `df -h` : la place libre · `du -sh` : qui la consomme
- **Disque plein** = journaux perdus, services en panne

</div>
<div class="log">

```text
$ lsblk
NAME                    SIZE TYPE MOUNTPOINT
sda                      20G disk
├─sda1                    1G part /boot/efi
├─sda2                    2G part /boot
└─sda3                   17G part
  └─ubuntu--vg-ubuntu--lv 10G lvm  /
```

</div>
</div>

<!--
Le détail (LVM, agrandissement à chaud, sauvegarde) est dans le TP bonus ; le disque plein revient dans les exercices de panne du jour 4.
-->

---

## ip -br address

<div class="colonnes">
<div>

- Une **interface** porte une **adresse IP** et un **masque** : `/24` = même réseau local
- Même réseau : on se parle **directement** ; sinon, par la **passerelle** (route par défaut)
- **DNS** : un nom → une adresse
- **Port** : le service visé sur la machine (22 SSH, 53 DNS, 80/443 web)
- **NAT** : plusieurs machines derrière une seule adresse

</div>
<div class="log">

```text
$ ip -br address
lo       UNKNOWN  127.0.0.1/8
enp0s8   UP       192.168.56.20/24

$ ip route
default via 10.0.2.2 dev enp0s3
192.168.56.0/24 dev enp0s8
```

</div>
</div>

<!--
Premier passage : le rappel complet se fait au tableau au début du TP2 (comment votre PC accède au site de l'école, et quels protocoles entrent en jeu). Répéter pour que ça rentre.
-->

---

## journalctl

<div class="colonnes">
<div>

- Deux systèmes cohabitent : **journald** (`journalctl`) et **rsyslog** (`/var/log/*.log`)
- `/var/log/auth.log` : les connexions et les `sudo`
- Le **premier réflexe** en cas de panne
- La **première cible** d'un intrus, qui veut effacer ses traces

</div>
<div class="log">

```text
journalctl -u ssh          # un service
journalctl -b              # depuis le démarrage
journalctl -p err          # les erreurs
journalctl -f              # en direct
journalctl --since "1 hour ago"
```

</div>
</div>

<!--
Lien TP4 : centraliser les journaux, parce qu'un intrus root efface d'abord les traces locales.
-->

---

## man bash

```bash
grep 'Failed password' auth.log | awk '{print $(NF-3)}' | sort | uniq -c | sort -rn | head -3
```

<div class="colonnes">
<div>

- `|` relie la sortie d'une commande à l'entrée de la suivante
- `>` écrase · `>>` ajoute

</div>
<div>

- `2>` redirige les erreurs (`2>/dev/null` : les jeter)
- `<` lit un fichier

</div>
</div>

<div class="question">Que fait cette ligne ? Gardez-la en tête : elle va resservir.</div>

<!--
Recueillir les hypothèses, ne pas donner la réponse : c'est la question E4 de l'enquête (TP1). Juste valider le principe : chaque commande transforme le flux de la précédente.
-->

---

## cat correction.txt

| Commande | Ce qu'elle fait | Ce qui en sort |
|---|---|---|
| `grep 'Failed password' auth.log` | garde les échecs de connexion | les lignes d'échec |
| `awk '{print $(NF-3)}'` | prend le 4e champ en partant de la fin : l'adresse IP | une adresse par ligne |
| `sort` | trie : les adresses identiques se suivent | la liste triée |
| `uniq -c` | compte les lignes identiques qui se suivent | `48 203.0.113.9` |
| `sort -rn` | trie par nombre, du plus grand au plus petit | le classement |
| `head -3` | garde les 3 premières lignes | le podium |

**Résultat** : les 3 adresses qui ont le plus échoué à se connecter. Chaque commande fait une seule chose, le pipeline les assemble.

<!--
Correction de l'exercice précédent, avec des chiffres fictifs : ne pas donner ceux de l'enquête (question E4).
Pourquoi $(NF-3) et pas $11 : la position de l'IP change selon que le compte existe (« for root ») ou non (« for invalid user admin ») ; compter depuis la fin est stable.
Pourquoi sort avant uniq : uniq ne compte que les lignes identiques consécutives.
-->

---

<!-- _class: chapitre -->

### 03

# La mission

<!--
⏱ 1:00 → 1:12
-->

---

## cat mission.txt

Vous êtes le **nouvel administrateur de Valtorine**, une PME de 40 salariés qui distribue du matériel outdoor.

- L'ancien prestataire vous laisse deux serveurs installés à la hâte
- Un compte partagé, `valtorine`, dont tout le monde connaît le mot de passe
- Le contrat s'est **mal terminé**…

**Votre mission** : reprendre la main, cloisonner le réseau, ouvrir proprement ce qui doit l'être, et tout tracer.

---

## cat topologie-depart.txt

<svg viewBox="0 0 1120 430" width="1120" height="420" xmlns="http://www.w3.org/2000/svg">
<rect x="430" y="0" width="260" height="48" rx="24" fill="#fff" stroke="#5f6f75" stroke-width="2" stroke-dasharray="6 5"/>
<text x="560" y="31" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:22px" fill="#5f6f75">Internet (WAN)</text>
<line x1="560" y1="48" x2="560" y2="100" stroke="#0c3542" stroke-width="3"/>
<text x="578" y="80" style="font-family:InterVar,sans-serif;font-size:15px" fill="#c0392b">aucun pare-feu</text>
<rect x="120" y="100" width="880" height="220" fill="#fbe9e7" stroke="#c0392b" stroke-width="2"/>
<text x="560" y="132" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:24px" fill="#0c3542">Un seul réseau</text>
<text x="560" y="156" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-size:17px" fill="#5f6f75">192.168.56.0/24</text>
<rect x="180" y="175" width="300" height="64" fill="#fff" stroke="#0c3542" stroke-width="1.5"/><text x="330" y="201" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-size:19px;font-weight:600" fill="#0c3542">srv  .20</text><text x="330" y="224" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:16px" fill="#5f6f75">serveur de la PME : tout y tourne</text>
<rect x="640" y="175" width="300" height="64" fill="#fff" stroke="#0c3542" stroke-width="1.5"/><text x="790" y="201" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-size:19px;font-weight:600" fill="#0c3542">gw  .10</text><text x="790" y="224" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:16px" fill="#5f6f75">second serveur, sans rôle défini</text>
<text x="560" y="280" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:18px" fill="#c0392b">⚠ tout le monde voit tout   ⚠ aucun filtrage</text>
<text x="560" y="306" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:18px" fill="#c0392b">⚠ SSH par mot de passe   ⚠ compte partagé « valtorine »   ⚠ traces du prestataire ?</text>
<line x1="330" y1="320" x2="330" y2="360" stroke="#c0392b" stroke-width="3" stroke-dasharray="7 5"/>
<line x1="790" y1="320" x2="790" y2="360" stroke="#c0392b" stroke-width="3" stroke-dasharray="7 5"/>
<rect x="120" y="360" width="880" height="54" fill="#f3f5f2" stroke="#5f6f75" stroke-width="2" stroke-dasharray="3 4"/>
<text x="560" y="393" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:19px" fill="#0c3542"><tspan style="font-family:Jost,sans-serif;font-weight:600">Votre poste</tspan> · SSH directement vers chaque serveur, par mot de passe</text>
</svg>

<!--
Le point de départ, c'est l'état du TP1 : deux serveurs posés sur un même réseau, sans filtrage, accessibles en SSH par mot de passe avec un compte partagé.
Faire comparer avec la diapo suivante (la cible) : « qu'est-ce qui va changer ? » → des zones, un pare-feu, un bastion, des clés, des journaux centralisés.
-->

---

## cat topologie-cible.txt

<svg viewBox="0 0 1120 500" width="1120" height="470" xmlns="http://www.w3.org/2000/svg">
<rect x="430" y="0" width="260" height="48" rx="24" fill="#fff" stroke="#5f6f75" stroke-width="2" stroke-dasharray="6 5"/>
<text x="560" y="31" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:22px" fill="#5f6f75">Internet (WAN)</text>
<line x1="560" y1="48" x2="560" y2="90" stroke="#0c3542" stroke-width="3"/>
<text x="578" y="76" style="font-family:InterVar,sans-serif;font-size:15px" fill="#b0700e">site publié · VPN WireGuard</text>
<rect x="440" y="90" width="240" height="64" fill="#0c3542"/>
<text x="560" y="119" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:24px" fill="#f2a93b">pfSense</text>
<text x="560" y="142" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:16px" fill="#f3f5f2">pare-feu entre toutes les zones</text>
<polyline points="560,154 560,190" fill="none" stroke="#0c3542" stroke-width="3"/>
<polyline points="190,230 190,190 930,190 930,230" fill="none" stroke="#0c3542" stroke-width="3"/>
<line x1="560" y1="190" x2="560" y2="230" stroke="#0c3542" stroke-width="3"/>
<rect x="20" y="230" width="340" height="180" fill="#e7eef0" stroke="#0c3542" stroke-width="2"/><text x="190" y="258" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:24px" fill="#0c3542">LAN</text><text x="190" y="282" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-size:17px" fill="#5f6f75">10.42.10.0/24</text>
<rect x="390" y="230" width="340" height="180" fill="#fdf1dd" stroke="#b0700e" stroke-width="2"/><text x="560" y="258" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:24px" fill="#0c3542">DMZ</text><text x="560" y="282" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-size:17px" fill="#5f6f75">10.42.20.0/24</text>
<rect x="760" y="230" width="340" height="180" fill="#e5f3ec" stroke="#2e7d5b" stroke-width="2"/><text x="930" y="258" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:24px" fill="#0c3542">SERVEURS</text><text x="930" y="282" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-size:17px" fill="#5f6f75">10.42.30.0/24</text>
<rect x="40" y="305" width="300" height="64" fill="#fff" stroke="#0c3542" stroke-width="1.5"/><text x="190" y="329" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-size:19px;font-weight:600" fill="#0c3542">client</text><text x="190" y="351" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:16px" fill="#5f6f75">poste d'un salarié</text>
<rect x="410" y="296" width="300" height="52" fill="#fff" stroke="#0c3542" stroke-width="1.5"/><text x="560" y="320" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-size:19px;font-weight:600" fill="#0c3542">web</text><text x="560" y="342" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:16px" fill="#5f6f75">site vitrine publié · proxy web</text>
<rect x="410" y="354" width="300" height="48" fill="#fff" stroke="#0c3542" stroke-width="1.5"/><text x="560" y="378" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-size:19px;font-weight:600" fill="#0c3542">gw</text><text x="560" y="400" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:16px" fill="#5f6f75">bastion SSH (ne route pas)</text>
<rect x="780" y="305" width="300" height="64" fill="#fff" stroke="#0c3542" stroke-width="1.5"/><text x="930" y="329" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-size:19px;font-weight:600" fill="#0c3542">srv</text><text x="930" y="351" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:16px" fill="#5f6f75">journaux · sauvegardes · page d’état</text>
<line x1="560" y1="402" x2="560" y2="440" stroke="#f2a93b" stroke-width="3" stroke-dasharray="7 5"/>
<rect x="20" y="440" width="1080" height="54" fill="#f3f5f2" stroke="#5f6f75" stroke-width="2" stroke-dasharray="3 4"/>
<text x="560" y="473" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:19px" fill="#0c3542"><tspan style="font-family:Jost,sans-serif;font-weight:600">Administration</tspan> · réseau host-only 192.168.56.0/24 · votre poste ─ SSH ─▶ gw ─▶ les zones, à travers pfSense</text>
</svg>

<!--
Topologie finale. Trois zones derrière pfSense : on ne met pas le site public (DMZ) sur la même machine que les journaux et les sauvegardes (SERVEURS) : un site compromis ne doit pas donner accès aux traces ni aux copies de secours.
Le bastion gw est en DMZ, avec les autres points d'entrée, et garde une patte dans l'administration ; il ne route pas : pour atteindre srv (SERVEURS) ou client (LAN), ses connexions traversent pfSense, filtrées et journalisées. Dans la DMZ, web peut le joindre directement : le filtrage nftables local de gw n'accepte SSH que depuis l'administration et le VPN (défense en couches).
Idéal en entreprise : une zone d'administration dédiée derrière pfSense (5e carte réseau, configurable seulement avec VBoxManage) : en bonus ou l'an prochain.
Elle se construit au fil des TP : TP1 deux serveurs sur un seul réseau ; TP2 LAN, nftables, puis pfSense à la place de la passerelle ; TP3 zones DMZ et SERVEURS, site publié, proxy, VPN ; TP4 journaux centralisés.
-->

---

## VBoxManage list runningvms

Cinq VM au total, **jamais plus de quatre allumées** en même temps (≈ 1 Go chacune) :

| TP | VM allumées |
|---|---|
| **TP1** Premier jour chez Valtorine | `gw` · `srv` |
| **TP2** phases 1-2 : passerelle nftables | `gw` · `client` |
| **TP2** phases 3-4 : pfSense | `pfsense` · `client` |
| **TP3** pfSense en entreprise | `pfsense` · `gw` · `web` · `client` |
| **TP4** Observer et tracer | `pfsense` · `gw` · `srv` · `web` |

<!--
À CONFIRMER à la réécriture des TP : répartition exacte des VM par phase (en particulier l'arrivée de web, au TP2 ou au TP3).
-->
---

## xxd -l 10 /dev/methodo

Les responsabilités de l'admin, et où vous les travaillez :

| Responsabilité | TP |
|---|---|
| Comptes et privilèges | TP1 |
| Services et automatisation | TP1 |
| Accès distants (SSH, bastion, VPN) | TP1 · TP3 |
| Réseau et filtrage | TP2 · TP3 |
| Journaux, détection, traçabilité | TP4 |
| Sauvegarde et restauration | TP bonus |

---

## ls tp/

| TP | Thème | Jalons |
|---|---|---|
| **TP1** Premier jour chez Valtorine | Enquête, comptes, SSH et bastion, systemd | J1 · J2 · J3 |
| **TP2** Réseau et filtrage | Routage, nftables, puis pfSense à la place de la passerelle | J4 · J5 |
| **TP3** pfSense en entreprise | Site publié en DMZ, proxy, VPN WireGuard | J6 |
| **TP4** Observer et tracer | Journaux centralisés, fail2ban, auditd | J7 · J8 |
| *Bonus* | Stockage (LVM) et sauvegarde (restic) | — |

---

<!-- _class: frise -->

## cal

- **Jour 1** Introduction · TP1
- **Jour 2** TP2 : de la passerelle Linux à pfSense
- **Noël** Pause · TP à la maison
- **Jour 3** TP3 · TP4
- **Jour 4** En salle informatique : révision, puis **épreuve**

<!--
À DÉFINIR : contenu du TP à la maison pendant la coupure de Noël.
-->

---

<!-- _class: chapitre -->

### 04

# Les règles du jeu

<!--
⏱ 1:12 → 1:22
-->

---

## cat cadre.txt

- **Vos VM sont votre production** : vous les installez, les configurez, les sauvegardez
- **Chaque TP** : un tronc commun, et une partie « pour aller plus loin »
- **Jalons** : des étapes vérifiables de votre infrastructure, à valider avec le formateur
- **Bloqué ?** Demandez de l'aide tôt, n'attendez pas la fin de la séance
- **Conseil : tenez un journal de bord** : vos commandes, vos réponses, ce que l'IA vous a proposé. C'est aussi votre meilleure fiche de révision

<!--
À DÉFINIR : modalités de validation des jalons (le formateur n'a pas accès aux réseaux de TP des étudiants).
-->

---

## grep -i ia cadre.txt

L'IA est **autorisée en TP**, avec quatre règles :

1. **Essayer d'abord par vous-même** : chercher, lire le `man`, vous tromper. L'IA ensuite
2. **Comprendre avant d'exécuter** : rien en root que vous ne savez expliquer
3. **Ne jamais donner la main à un agent** sur vos VM
4. **Ne rien confier de sensible** : ni mot de passe, ni clé, ni configuration, ni log réel

<div class="astuce">

On a le temps d'apprendre et de comprendre : ce n'est **pas une course**.

</div>

<!--
À dire à l'oral : « Celui qui me dit qu'il a tout fait en une heure n'avait pas besoin de cette formation. »
Insister sur la règle 3 (l'agent) : c'est la plus importante, et la diapo suivante la martèle.
Faire le lien avec le chmod 777 du chapitre 1 : la règle 2 l'aurait évité.
-->

---

## cat prompt.txt

Commencez chaque conversation par :

<div class="log">

```text
Je suis étudiant en Bachelor cybersécurité et j'apprends l'administration
système Linux. Ne me donne pas la réponse : guide-moi vers la solution,
avec des questions et des indices.
```

</div>

<div class="cartes trois">
<div>

**Je bloque sur…**

ce que vous voulez faire, ce que vous avez essayé, le message d'erreur exact

</div>
<div>

**Explique-moi…**

une commande, une option, un concept, une sortie que vous ne comprenez pas

</div>
<div>

**Recherche…**

la documentation officielle, la page `man`, les bonnes pratiques sur un sujet

</div>
</div>

<!--
Astuce : la plupart des outils permettent d'enregistrer ce début de prompt dans les instructions personnalisées (ou un « projet ») : il s'applique alors à toutes les conversations.
Rappel règle 4 : décrire l'erreur, oui ; coller une configuration ou un journal réel, non.
Démonstration possible en direct : la même question avec et sans ce début de prompt.
-->

---

<!-- _class: sombre -->

<div class="punch">

Une IA peut faire tout le TP à votre place.

**Elle ne passera pas l'épreuve pour vous.**

Le jour J : vous, un terminal, et ce que vous avez vraiment compris.

</div>

---

<!-- _class: chapitre -->

### 05

# Mise en route

<!--
⏱ 1:22 → 2:00 — VirtualBox (2 diapos), puis lancement. Suppose les VM téléchargées avant le jour 1. Ne pas rogner : un problème de VM découvert au C2, c'est l'enquête qui saute.
-->

---

## VBoxManage list hostonlyifs

| Mode | Dans le module | Ce que VirtualBox ajoute en coulisse | Internet |
|---|---|---|---|
| **NAT** | accès Internet, puis WAN de pfSense | un routeur NAT, un serveur DHCP (`10.0.2.15`), une passerelle (`10.0.2.2`), un relais DNS (`10.0.2.3`) ; chaque VM a son propre NAT, isolé | oui |
| **Host-only** | administration depuis votre poste (`192.168.56.0/24`) | une carte réseau sur votre poste (`.1`), un commutateur, un serveur DHCP | non |
| **Réseau interne** | `lan`, `dmz`, `serveurs` | **un commutateur, rien d'autre** : ni DHCP, ni passerelle | **non** : c'est votre passerelle (`gw`, puis pfSense) qui le fournit |

**Jamais d'accès par pont** : vos VM seraient visibles de tout le réseau de l'école.

---

## Réflexes VirtualBox

- **Snapshot** avant toute modification réseau ou de pare-feu
- **Console VirtualBox** : votre accès de secours quand SSH est coupé
- Réseau interne : le **nom** doit être identique sur toutes les VM (`lan` ≠ `Lan`)
- Une carte décochée « câble branché » est une carte débranchée
- `ip -br link` : retrouver quelle interface correspond à quelle carte
- **Tout le détail** : le mémo VirtualBox, à garder ouvert pendant les TP

<!--
Distribuer le mémo VirtualBox (modules/commun/memo-virtualbox.md → PDF) et le cadre pédagogique.
-->

---

## ./mise-en-route.sh

1. Importez `gw` et `srv` : *Fichier › Importer un appareil virtuel* (`client` arrive au TP2)
2. Vérifiez le réseau host-only `192.168.56.0/24`, et 1 Go de mémoire par VM
3. Démarrez `gw` et `srv`
4. Connectez-vous depuis votre poste :

```bash
ssh valtorine@192.168.56.10       # gw
ssh valtorine@192.168.56.20       # srv
```

5. Prenez un **snapshot « départ »** de chaque VM

---

<!-- _class: sombre -->
<!-- _paginate: skip -->

<div class="punch">

Le prestataire est parti.

Mais il a laissé **des traces**.

</div>

**Prochain créneau** : l'enquête.

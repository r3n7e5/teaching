---
title: "TP de Noël — Le gardien de Valtorine"
sous-titre: "Travaux pratiques · à la maison"
version: "1.0"
numerotation: false
---

::: objectifs
- Transformer une enquête manuelle en contrôles automatiques et reproductibles.
- Détecter des erreurs de configuration et des traces de compromission, sans connaître la trace à l'avance.
- Exécuter ces contrôles chaque jour avec systemd, et ne signaler que ce qui change.
- Faire tourner un outil qui a besoin de root en limitant ce qu'il peut faire.
:::

::: prerequis
Le TP1 terminé, phase 4 comprise (script de contrôle et timer). Vos VM dans l'état de fin du TP2, exportées avant les vacances. Un langage au choix : **bash** ou **Python 3** (bibliothèque standard uniquement : pas de `pip install` sur un serveur de production).
:::

# Contexte

Le directeur de Valtorine a lu votre rapport sur le prestataire. Sa question : « Comment être sûr que ça ne se reproduira pas ? Et si ça se reproduit, comment le savoir le lendemain plutôt que trois semaines après ? »

Votre mission : écrire **`audit-valtorine`**, un outil qui inspecte un serveur, signale ce qui est dangereux, et tourne tout seul chaque matin sur `srv`.

::: info
**Règles du jeu** : l'IA est permise, comme en TP. Mais chaque contrôle de votre outil, vous devez savoir **l'expliquer et l'écrire à la main** : à l'épreuve, sans IA, on vous demandera d'en écrire. Un contrôle que vous ne comprenez pas, retirez-le.
:::

# Partie 1 — Le mode ponctuel [3h]{.points}

## 1.1 Le cahier des charges

`sudo audit-valtorine` inspecte la machine et affiche une ligne par constat, avec un **niveau** et une **catégorie** :

```text
[CRITIQUE] sudo     : /etc/sudoers.d/99-support : « support ALL=(ALL) NOPASSWD: ALL »
[ALERTE]   fichiers : /usr/local/bin/sauvegarde.sh modifiable par tous, lancé par root (/etc/cron.d/sauvegarde)
[INFO]     système  : 12 mises à jour de sécurité en attente
-- 2 critique(s), 1 alerte(s), 1 info(s)
```

- **CRITIQUE** : à traiter immédiatement (accès root possible, compromission probable).
- **ALERTE** : erreur de configuration dangereuse.
- **INFO** : à connaître, pas forcément anormal.

Le **code de sortie** résume : `0` rien à signaler, `1` au moins une alerte, `2` au moins un critique, `3` erreur de l'outil. Un autre programme (le timer de la partie 2, une supervision) s'en servira.

❓ Pourquoi un code de sortie, alors que tout est déjà affiché à l'écran ?

## 1.2 Les contrôles

Écrivez **au moins 12 contrôles**, avec au moins un dans chaque catégorie. Ce qui est en gras est le minimum.

| Catégorie | Ce qu'il faut détecter |
|-------------|----------------------------------------------------------------|
| `comptes` | **un compte autre que root avec l'UID 0** · **un compte sans mot de passe** · les comptes humains (UID ≥ 1000) non verrouillés |
| `sudo` | **une règle `NOPASSWD`** dans `/etc/sudoers` ou `/etc/sudoers.d/` · un fichier de `sudoers.d` qui n'appartient pas à root ou est modifiable par d'autres |
| `fichiers` | **un fichier modifiable par tous** hors des répertoires temporaires · **un script lancé par root (cron, unité systemd) que d'autres que root peuvent modifier** · un binaire SUID qui n'appartient à aucun paquet |
| `ssh` | **l'authentification par mot de passe active** · la connexion de root autorisée · **une clé dans un `authorized_keys` qui n'est pas dans votre liste de clés autorisées** |
| `services` | **un port en écoute qui n'est pas dans votre liste de ports autorisés** · une unité ou un timer systemd installé à la main (dans `/etc/systemd/system/`) et absent de votre liste |
| `journaux` | **une adresse IP avec plus de 10 échecs de connexion SSH** · **une connexion réussie depuis une adresse qui avait échoué de nombreuses fois** (une faute de frappe suivie d'une connexion n'est pas une attaque) |
| `système` | les mises à jour de sécurité en attente · un redémarrage nécessaire |

**Aucun nom en dur** venant du TP1 : pas de `grep presta`, pas de `test -f /etc/sudoers.d/99-support`. Votre outil doit trouver une trace qu'il n'a jamais vue.

Les listes « autorisées » (ports, clés, unités locales) sont dans un **fichier de configuration**, `/etc/audit-valtorine/autorise.conf`, pas dans le code : on ne modifie pas un programme pour autoriser un nouveau service.

❓ Pour les clés SSH, que mettez-vous dans la liste autorisée : la clé entière, son commentaire, ou son **empreinte** (`ssh-keygen -lf`) ? Lequel des trois un attaquant peut-il falsifier ?

## 1.3 Tester sur des anomalies que vous créez

Un outil d'audit qui n'a jamais rien trouvé n'est pas testé. Sur `srv` :

1. Prenez un **snapshot**.
2. Créez **au moins 6 anomalies**, dans 4 catégories différentes : un compte `test` avec l'UID 0, un `chmod o+w` sur un script de `/etc/cron.daily/`, une clé SSH ajoutée chez `alice`, `python3 -m http.server 9999` lancé en arrière-plan, une règle `NOPASSWD` dans un nouveau fichier de `sudoers.d`, une ligne `PasswordAuthentication yes` dans `sshd_config.d/`…
3. Lancez votre outil : il doit toutes les trouver. Notez dans votre journal celles qu'il a manquées, et pourquoi.
4. Restaurez le snapshot, relancez : il ne doit plus rien signaler de critique.

Faites tester votre outil par un camarade : il crée des anomalies **sans vous dire lesquelles**.

❓ Votre outil a-t-il donné de **fausses alertes** (un constat qui n'est pas un problème) ? Comment les avez-vous éliminées sans cacher de vraies anomalies ?

::: encadre
**Étape 1 · Le mode ponctuel**

- `sudo audit-valtorine` affiche des constats classés par niveau et catégorie, et un résumé ;
- le code de sortie suit la règle 0 / 1 / 2 / 3 ;
- au moins 12 contrôles, au moins un par catégorie, sans nom en dur du TP1 ;
- les listes autorisées sont dans `/etc/audit-valtorine/autorise.conf` ;
- vos anomalies de test sont toutes détectées, et la liste est dans votre journal.
:::

# Partie 2 — Le gardien quotidien [2h]{.points}

## 2.1 Installer l'outil comme un vrai programme

- Le programme dans `/usr/local/sbin/audit-valtorine` (propriétaire root, `0755`) ;
- la configuration dans `/etc/audit-valtorine/` ;
- les rapports dans `/var/lib/audit-valtorine/`.

❓ Pourquoi `/usr/local/sbin` et pas `/home/alice/audit.sh` ? Que se passerait-il si le programme lancé chaque jour par root était modifiable par `alice` ? (Vous l'avez vu au TP1.)

## 2.2 Un rapport par jour, et seulement les nouveautés

Ajoutez une option `--rapport` :

1. le rapport complet est écrit dans `/var/lib/audit-valtorine/rapport-AAAA-MM-JJ.txt` ;
2. il est comparé au rapport précédent : les constats **nouveaux** sont écrits dans `nouveautes-AAAA-MM-JJ.txt` ;
3. chaque nouveauté critique ou alerte est envoyée au **journal système**, avec l'étiquette `audit-valtorine` (`logger -t audit-valtorine -p auth.warning …`, ou le module `syslog` en Python) ;
4. seuls les 30 derniers rapports sont gardés.

```bash
journalctl -t audit-valtorine --since today
```

❓ Pourquoi ne signaler que les nouveautés ? Que fait un administrateur qui reçoit chaque matin le même rapport de 40 lignes ?

## 2.3 Le service et le timer

Écrivez `audit-valtorine.service` (de type `oneshot`, qui lance `audit-valtorine --rapport`) et `audit-valtorine.timer`, qui le déclenche **chaque jour à 6 h**, et au démarrage si la machine était éteinte à 6 h.

```bash
sudo systemctl start audit-valtorine.service      # un passage tout de suite
systemctl list-timers audit-valtorine.timer       # le prochain passage
journalctl -u audit-valtorine.service -n 20
```

❓ Le service se termine avec le code `2` quand il trouve un critique : `systemctl status` l'affiche alors en échec (`failed`). Est-ce un problème ou un avantage ? (Indice : `SuccessExitStatus=`.)

## 2.4 Un gardien qui ne devient pas une cible

Votre outil lit `/etc/shadow` et `sudoers.d` : il tourne en root, chaque jour. S'il avait une faille, ce serait un cadeau pour un attaquant. Durcissez le service :

- il ne peut écrire **que** dans `/var/lib/audit-valtorine/` (`ProtectSystem=strict`, `ReadWritePaths=`) ;
- il ne voit pas les `/tmp` des autres (`PrivateTmp=`), ne peut pas gagner de privilèges (`NoNewPrivileges=`), n'a pas besoin du réseau (`PrivateNetwork=`… attention, vérifiez ce que ça casse).

```bash
systemd-analyze security audit-valtorine.service
```

Notez le score avant et après votre durcissement. Relancez le service : fonctionne-t-il encore ? Quel contrôle a cassé, et pourquoi ?

❓ Pourquoi `ProtectHome=yes` empêcherait-il un de vos contrôles de fonctionner ? Quelle option plus fine permet de garder ce contrôle ?

::: encadre
**Étape 2 · Le gardien quotidien**

- l'outil est installé dans `/usr/local/sbin`, sa configuration dans `/etc/audit-valtorine/` ;
- le timer est actif, et un rapport du jour existe dans `/var/lib/audit-valtorine/` ;
- après avoir créé une anomalie et relancé le service, la nouveauté apparaît dans `journalctl -t audit-valtorine` ;
- le service est durci, et vous connaissez son score `systemd-analyze security`.
:::

# Ce que vous rapportez en janvier

- `srv`, avec l'outil installé et le timer actif ;
- votre code, la configuration et les deux unités systemd, dans `/root/audit-valtorine/` sur `srv` **et** sur votre poste ;
- dans votre journal : la liste de vos contrôles (une ligne chacun : quoi, comment, pourquoi c'est dangereux), vos anomalies de test, vos réponses aux questions.

::: astuce
**Pour aller plus loin**

- Une option `--json` : un format que d'autres programmes peuvent lire.
- Faites tourner votre outil sur `gw` aussi. Comment récupérer les deux rapports au même endroit ? (Le TP4 y répondra avec un serveur de journaux central.)
- Installez **Lynis** (`sudo apt install lynis`, puis `sudo lynis audit system`), l'outil d'audit de référence sous Linux. Que trouve-t-il que vous ne trouvez pas ? Et l'inverse ?
- Intégrité : comment savoir si un fichier d'un paquet a été modifié ? (`dpkg --verify`, ou `debsums`.) Et comment savoir si **votre outil** lui-même a été modifié ?
:::

# Annexe — Indices {.saut-page}

N'ouvrez un indice qu'après 10 minutes de recherche, et toujours dans l'ordre.

## Comptes

1. `/etc/passwd` : 3e champ = UID. `/etc/shadow` : 2e champ = mot de passe chiffré (vide = aucun mot de passe ; commence par `!` = verrouillé).
2. `awk -F:` découpe sur les `:`. En Python : `line.split(':')`.
3. `awk -F: '$3 == 0 && $1 != "root"' /etc/passwd` ; `sudo awk -F: '$2 == ""' /etc/shadow`.

## Scripts lancés par root

1. Deux sources : les fichiers de cron (`/etc/crontab`, `/etc/cron.d/`, `crontab -l -u root`) et les lignes `ExecStart=` des unités de `/etc/systemd/system/`.
2. Pour chaque commande trouvée, prenez le premier mot (le programme) et testez ses droits.
3. Bash : `find "$f" -perm -o+w` ou `stat -c '%a %U'`. Python : `os.stat(f).st_mode & 0o002` (modifiable par les autres) et `st_uid != 0`.

## Clés SSH et ports

1. `ssh-keygen -lf fichier` donne l'empreinte de chaque clé d'un `authorized_keys`, une par ligne.
2. `ss -tlnH` et `ss -ulnH` : ports en écoute, sans en-tête. La 4e colonne contient `adresse:port`.
3. Comparez chaque port à la liste de `autorise.conf` (`grep -qx`, ou un `set` en Python).

## Journaux SSH

1. Les échecs sont dans `journalctl -u ssh` et dans les fichiers `auth.log*` de `/var/log` (même dans les sous-répertoires, même compressés en `.gz` : `zgrep`).
2. Comptez par adresse IP comme à l'étape E4 du TP1.
3. Une connexion réussie suspecte : une ligne `Accepted` dont l'adresse figure dans la liste des adresses qui ont échoué.

## Unités installées à la main

1. Les unités fournies par les paquets sont dans `/usr/lib/systemd/system/`. Celles de `/etc/systemd/system/` ont été ajoutées par un humain (ou sont des liens d'activation).
2. `find /etc/systemd/system -maxdepth 1 -type f -name '*.service' -o -type f -name '*.timer'`.
3. `dpkg -S <fichier>` répond « no path found » si aucun paquet ne fournit le fichier.

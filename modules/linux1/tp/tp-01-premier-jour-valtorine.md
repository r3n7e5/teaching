---
title: "TP 1 — Premier jour chez Valtorine"
sous-titre: "Travaux pratiques"
version: "1.1"
numerotation: false
---

::: objectifs
- Dresser la fiche d'identité d'un serveur avec les commandes fondamentales.
- Enquêter sur un serveur, et neutraliser ce qui le met en danger.
- Mettre les comptes et les privilèges au niveau du moindre privilège.
- N'accéder aux serveurs que par clé SSH, en passant par un bastion.
- Piloter les services avec systemd, et automatiser un contrôle d'état et les mises à jour de sécurité.
:::

::: prerequis
Les fondamentaux vus en introduction (architecture, arborescence, utilisateurs, droits, processus, réseau, journaux). Les VM `gw` et `srv` (Ubuntu Server 26.04 LTS) importées dans VirtualBox.
:::

# Contexte

**Valtorine** est une PME de 40 salariés qui distribue du matériel outdoor. Jusqu'ici, son informatique était confiée à un prestataire, **InfoGérance Express**. Le contrat s'est mal terminé, et vous êtes recruté comme **administrateur système** pour reprendre la main.

Le prestataire vous laisse deux serveurs Ubuntu installés à la hâte. Tout le monde s'y connecte avec le même compte, `valtorine`, dont le mot de passe circule par messagerie. Les connexions SSH se font par mot de passe, et rien n'est automatisé. Et le prestataire a peut-être laissé plus que de la négligence sur `srv`.

Votre mission dans ce TP : **faire l'état des lieux, enquêter, puis reprendre la main** proprement.

| Machine | Rôle | Adresse (réseau host-only) |
|---|---|---|
| votre poste | poste d'administration | `192.168.56.1` |
| `gw` | second serveur, futur bastion SSH | `192.168.56.10` |
| `srv` | serveur principal de Valtorine | `192.168.56.20` |

Chaque VM a deux cartes : NAT (accès Internet) et host-only (`192.168.56.0/24`). Compte de départ : `valtorine`, mot de passe communiqué en séance.

::: attention
**Gardez toujours une session ouverte** quand vous modifiez la configuration SSH ou sudo : c'est elle qui vous sauvera si vous vous enfermez dehors. En dernier recours, la console VirtualBox reste accessible.
:::

::: info
**Conseil** : tenez un **journal de bord** (commandes passées, réponses aux questions ❓, ce que l'IA vous a proposé). C'est aussi votre meilleure fiche de révision.

**IA** : essayez d'abord par vous-même, comprenez avant d'exécuter, ne donnez jamais la main à un agent sur vos VM, ne confiez rien de sensible. Commencez vos conversations par le début de prompt vu en introduction (« … ne me donne pas la réponse : guide-moi vers la solution »).
:::

# Phase 1 — État des lieux et enquête [2h – 2h30]{.points}

## 1.1 La fiche d'identité du serveur

Avant de modifier quoi que ce soit, on regarde. Connectez-vous en `valtorine` sur `srv` et remplissez dans votre journal la **fiche d'identité** du serveur :

| Rubrique | Commandes utiles | À relever |
|---|---|---|
| Système | `cat /etc/os-release`, `uname -r`, `hostnamectl` | distribution, version, noyau, nom |
| Stockage | `lsblk`, `df -h` | disques, partitions, place libre |
| Réseau | `ip -br address`, `ip route`, `resolvectl status` | adresses, passerelle, DNS |
| Services | `systemctl list-units --type=service --state=running`, `systemctl list-timers` | ce qui tourne, ce qui est planifié |
| Ports | `sudo ss -tlnp` | ce qui écoute sur le réseau, et pour quel programme |
| Comptes | `getent passwd`, `last -n 10` | qui peut se connecter, qui s'est connecté |

❓ Quelle version d'Ubuntu et quel noyau ? Combien de place libre sur `/` ?

❓ Quels services écoutent sur le réseau ? L'un d'eux vous semble-t-il anormal ? Notez-le : vous le traiterez en phase 3.

❓ Qui s'est connecté récemment, et avec quel compte ? Qu'est-ce que ça vous apprend sur le compte `valtorine` ?

## 1.2 Enquête : ce que le prestataire a laissé

Pour chaque trace trouvée, notez dans votre journal :

| Trace | Commande(s) qui l'ont révélée | Risque | Action prévue |
|---|---|---|---|
| … | … | … | … |

❓ **E1** · En dehors des comptes prévus, qui peut devenir root sur `srv`, et à quelles conditions ?

❓ **E2** · Existe-t-il un fichier exécuté par root que n'importe quel utilisateur peut modifier ? Par quoi est-il lancé, et quand ?

❓ **E3** · Le prestataire a laissé des notes personnelles quelque part sous `/opt`. Que révèlent-elles ? Combien de pistes en tirez-vous ?

❓ **E4** · `/var/log/presta/auth.log.1` est un ancien journal d'authentification. Quelle adresse IP a le plus échoué à se connecter, et combien de fois ? A-t-elle fini par réussir, avec quel compte, et quand ? Qu'en concluez-vous ?

::: info
**Boîte à outils** : `getent`, `id`, `ls -la`, `cat`, `less`, `find`, `grep`, `awk`, `sort`, `uniq`, `head`, `sudo`. Et `man` pour chacune.

Bloqué depuis 10 minutes sur une question ? Ouvrez l'indice suivant dans l'**annexe**, en fin de document, et notez-le dans votre journal.
:::

## 1.3 Neutraliser les deux traces les plus dangereuses

::: attention
En entreprise, on **conserve les preuves** avant de corriger : créez `/root/preuves` et copiez-y (`cp -a`) tout fichier que vous allez modifier ou retirer.
:::

- Le compte trouvé en **E1** : retirez son droit sudo, verrouillez-le et faites-le expirer, **sans le supprimer**.
- Le fichier trouvé en **E2** : qu'il ne soit plus modifiable que par root. Relisez-le : contient-il autre chose qu'une sauvegarde ?

❓ Expliquez comment un simple utilisateur aurait pu devenir root grâce au fichier de **E2**.

❓ Pourquoi verrouiller et expirer le compte plutôt que le supprimer tout de suite ?

Les autres pistes seront traitées en phases 2 et 3.

## 1.4 Comptes nominatifs et groupe d'administration

Un compte partagé ne permet pas de savoir *qui* a fait quoi. Vous serez `alice`, et votre collègue d'astreinte `bob`. Sur `srv` **et** sur `gw` :

- créez le groupe `admins` ;
- créez les comptes `alice` et `bob`, membres de `admins`.

## 1.5 Les droits sudo dans `sudoers.d`

Donnez au groupe `admins` les droits d'administration **dans un fichier dédié**, sans toucher à `/etc/sudoers` :

```bash
sudo visudo -f /etc/sudoers.d/10-admins
```

Vérifiez avec `sudo -l -U alice`, puis connectez-vous en `alice` et lancez `sudo -i`.

❓ Pourquoi un fichier dans `sudoers.d` plutôt qu'une modification de `/etc/sudoers` ? Que se passe-t-il si sa syntaxe est fausse, et comment `visudo` vous protège-t-il ?

❓ Sous Ubuntu 26.04, `sudo` est en fait `sudo-rs`, une réécriture en Rust. Vérifiez-le (`sudo --version`). Qu'est-ce que ça change pour vous ?

## 1.6 Un compte de service

Le contrôle automatique que vous écrirez en phase 4 ne doit pas tourner en root. Créez sur `srv` un compte système `controle` :

- sans shell de connexion (`/usr/sbin/nologin`) ;
- avec pour répertoire personnel `/var/lib/controle`, créé à la création du compte.

Essayez `su - controle`, puis `sudo -u controle whoami`.

❓ Pourquoi la première commande échoue-t-elle et pas la seconde ?

::: encadre
**Jalon J1 · État des lieux et comptes** — à valider avec le formateur

- la fiche d'identité de `srv` est remplie dans votre journal ;
- le compte du prestataire n'a plus de droit sudo, il est verrouillé et expiré ;
- le script trouvé en E2 n'est modifiable que par root ;
- `alice` et `bob` existent sur `gw` et `srv`, membres de `admins`, avec leurs droits dans `/etc/sudoers.d/` ;
- `controle` existe, sans shell de connexion ;
- le mot de passe de `root` est verrouillé.
:::

::: astuce
**Pour aller plus loin** : créez `carol`, développeuse, qui doit lire les journaux système **sans sudo** (quel groupe ?). Créez un répertoire partagé `/srv/projet` où `alice` et `carol` écrivent, et où les fichiers restent au groupe du projet (ACL avec `setfacl`, bit `setgid`). Retrouvez l'historique des commandes du compte du prestataire : que cherchait-il ?
:::

# Phase 2 — Accès SSH [1h30]{.points}

## 2.1 Des clés plutôt que des mots de passe

Sur **votre poste**, générez une paire de clés pour `alice` :

```bash
ssh-keygen -t ed25519 -C "alice@pme"
```

Installez la clé publique dans le compte `alice` de `gw` **et** de `srv` :

```bash
# Linux / macOS
ssh-copy-id -i ~/.ssh/id_ed25519.pub alice@192.168.56.10
```

```powershell
# Windows (PowerShell) : ssh-copy-id n'existe pas
Get-Content $env:USERPROFILE\.ssh\id_ed25519.pub | ssh alice@192.168.56.10 "umask 077; mkdir -p ~/.ssh; cat >> ~/.ssh/authorized_keys"
```

Vérifiez que `ssh alice@192.168.56.10` ne demande plus de mot de passe (seulement la phrase de passe de la clé).

❓ À l'étape E4, l'attaquant a fini par entrer. Contre quelle attaque l'authentification par clé vous protège-t-elle ? Et contre quoi ne vous protège-t-elle **pas** ?

## 2.2 Durcir le serveur SSH

Sur `gw` et `srv`, créez `/etc/ssh/sshd_config.d/10-durcissement.conf` qui :

- interdit la connexion de `root` ;
- interdit l'authentification par mot de passe et par clavier interactif.

Avant d'appliquer, **testez** la configuration, puis vérifiez la configuration réellement appliquée :

```bash
sudo sshd -t
sudo sshd -T | grep -Ei 'permitrootlogin|passwordauthentication|kbdinteractive'
sudo systemctl reload ssh
```

Depuis votre poste, prouvez que le mot de passe est refusé :

```bash
ssh -o PubkeyAuthentication=no alice@192.168.56.10
```

❓ Pourquoi le fichier commence-t-il par `10-` ? Les fichiers de `sshd_config.d/` sont lus par ordre alphabétique, et pour chaque option **la première valeur lue l'emporte**. L'installateur d'Ubuntu dépose souvent un fichier `50-cloud-init.conf` contenant `PasswordAuthentication yes`. Créez ce fichier, prédisez quelle valeur sera appliquée, vérifiez avec `sudo sshd -T`, puis supprimez-le.

❓ Quelle est la différence entre `reload` et `restart` ? Pourquoi `reload` ici ?

## 2.3 Passer par un bastion

En entreprise, les serveurs ne sont pas joignables directement : on passe par un **bastion**. Configurez `srv` pour qu'il n'accepte les connexions SSH **que depuis `gw`** (directive `AllowUsers` avec un motif `utilisateur@hôte`, dans un fichier de `sshd_config.d/`).

Puis, sur votre poste, écrivez `~/.ssh/config` (sous Windows : `%USERPROFILE%\.ssh\config`) pour que ces deux commandes suffisent :

```bash
ssh gw
ssh srv     # passe automatiquement par gw (ProxyJump)
```

Vérifiez qu'une connexion directe à `192.168.56.20` est refusée.

❓ Pourquoi `ProxyJump` est-il plus sûr que de copier sa clé privée sur `gw` ou d'activer `ForwardAgent` ?

## 2.4 Joindre un service local par tunnel

Sur `srv`, lancez un petit serveur web qui n'écoute **qu'en local** :

```bash
python3 -m http.server 8080 --bind 127.0.0.1
```

Depuis votre poste, ouvrez un tunnel et affichez la page dans votre navigateur à l'adresse `http://localhost:8080` :

```bash
ssh -N -L 8080:127.0.0.1:8080 srv
```

❓ Le service n'est pas exposé sur le réseau : qui peut l'atteindre, et par quel chemin ?

## 2.5 Retirer les clés du prestataire

Les notes l'annonçaient : le prestataire a déposé sa clé SSH sur `srv`. Retrouvez **tous** les fichiers `authorized_keys` qui la contiennent (une seule commande `find` suffit), conservez-les dans `/root/preuves`, puis retirez la clé.

❓ Pourquoi fermer le compte `valtorine` (étape suivante) ne suffit-il pas à couper cet accès ?

## 2.6 Fermer le compte partagé

::: attention
Avant de continuer, vérifiez qu'**`alice` se connecte par clé et obtient `sudo`** sur les deux machines.
:::

Sur `gw` et `srv`, retirez `valtorine` du groupe `sudo`, puis verrouillez le compte et faites-le expirer. Vérifiez qu'il ne peut plus se connecter.

::: encadre
**Jalon J2 · Accès SSH** — à valider avec le formateur

- authentification par mot de passe refusée sur `gw` et `srv` ;
- connexion de `root` interdite ;
- `srv` n'accepte SSH que depuis `gw` ;
- plus aucune clé du prestataire sur `srv` ;
- `valtorine` ne peut plus se connecter.
:::

::: astuce
**Pour aller plus loin** : remplacez les clés déposées une à une par des **certificats SSH** signés par une autorité (`ssh-keygen -s`, `TrustedUserCAKeys`). Comment révoque-t-on l'accès d'un administrateur qui quitte l'entreprise, dans chacun des deux modèles ?
:::

# Phase 3 — systemd [1h30]{.points}

## 3.1 Explorer

Sur `srv` :

```bash
systemctl list-units --type=service --state=running
systemctl status ssh
systemctl cat ssh
journalctl -u ssh --since "1 hour ago"
systemctl --failed
systemctl list-timers --all
sudo ss -tlnp
```

❓ Où se trouve le fichier d'unité de `ssh` ? Où mettre ses propres unités, et pourquoi pas au même endroit ?

❓ Retrouvez dans le journal de `ssh` votre tentative de connexion par mot de passe refusée en 2.2.

❓ **E5** · Les notes du prestataire parlaient d'une « synchro » et d'un port de debug. Quelles unités systemd en sont responsables ? Que font-elles exactement ?

## 3.2 Assainir

Depuis votre poste, ouvrez `http://192.168.56.20:4444/etc/` dans votre navigateur.

❓ Que pourrait récupérer n'importe qui sur le réseau ? Le bastion de la phase 2 protégeait-il ce port ? Que manque-t-il encore à l'infrastructure ?

Neutralisez les deux unités du prestataire :

- conservez leurs fichiers (unités et script) dans `/root/preuves` ;
- arrêtez-les et désactivez-les, puis retirez leurs fichiers de `/etc/systemd/system/` ;
- vérifiez qu'il n'y a plus rien sur le port 4444 ni dans la liste des timers.

❓ Le timer a pu envoyer `/etc/shadow` à l'extérieur pendant des semaines. Que faut-il faire maintenant, au-delà de couper le timer ?

## 3.3 Écrire sa propre unité

La PME veut une **page d'état** de `srv`, servie en local (vous la consulterez par tunnel). Préparez son contenu :

```bash
sudo -u controle mkdir -p /var/lib/controle/www
echo "En construction" | sudo -u controle tee /var/lib/controle/www/index.html
```

Écrivez `/etc/systemd/system/pme-status.service`, qui :

- lance `/usr/bin/python3 -m http.server 8080 --bind 127.0.0.1 --directory /var/lib/controle/www` ;
- tourne sous le compte `controle`, **jamais en root** ;
- redémarre automatiquement en cas d'échec ;
- démarre avec le système.

Activez-la, vérifiez avec `curl -s http://127.0.0.1:8080` puis par le tunnel de la phase 2.

❓ Comparez avec le service du prestataire : sous quel compte tournait-il, sur quelle adresse écoutait-il, que servait-il ?

## 3.4 Résilience

Tuez brutalement le processus et observez :

```bash
sudo systemctl kill --signal=KILL pme-status
systemctl status pme-status
journalctl -u pme-status -n 20
```

❓ Le service est-il revenu ? Quelle directive en est responsable ? Que se passerait-il si le processus plantait en boucle ?

## 3.5 Réduire la surface d'attaque

systemd sait enfermer un service. Mesurez son exposition :

```bash
systemd-analyze security pme-status
```

Ajoutez des options de durcissement (par exemple `NoNewPrivileges`, `ProtectSystem`, `ProtectHome`, `PrivateTmp`, `PrivateDevices`) jusqu'à **faire baisser le score d'au moins 3 points**, sans casser le service.

❓ Pour chaque option ajoutée : que protège-t-elle, et contre quel scénario d'attaque ?

::: astuce
**Pour aller plus loin** : limitez les ressources du service (`MemoryMax`, `CPUQuota`) et vérifiez l'effet avec `systemd-cgtop`. Passez le service en activation par socket (`pme-status.socket`).
:::

# Phase 4 — Automatiser [1h30]{.points}

## 4.1 Le script de contrôle

Écrivez `/usr/local/bin/controle.sh`, qui produit la page d'état servie par `pme-status`. Il doit indiquer :

- l'occupation de chaque système de fichiers, avec une **alerte au-delà de 80 %** ;
- les services en échec ;
- le nombre de paquets à mettre à jour ;
- les connexions SSH acceptées et refusées dans la dernière heure.

Point de départ :

```bash
#!/usr/bin/env bash
# controle.sh — rapport d'état du serveur, publié par pme-status
set -euo pipefail

SORTIE=/var/lib/controle/www/index.html
SEUIL_DISQUE=80
alertes=0

verifier_disques()      { :; }  # À compléter
verifier_services()     { :; }  # À compléter
verifier_mises_a_jour() { :; }  # À compléter
verifier_ssh()          { :; }  # À compléter

{
    echo "<h1>État de $(hostname) — $(date '+%d/%m/%Y %H:%M')</h1><pre>"
    verifier_disques
    verifier_services
    verifier_mises_a_jour
    verifier_ssh
    echo "</pre><p>Alertes : ${alertes}</p>"
} > "${SORTIE}.tmp"
mv "${SORTIE}.tmp" "$SORTIE"

exit $(( alertes > 0 ))
```

Le script s'exécutera sous le compte `controle` : donnez-lui **seulement** les droits nécessaires. Pour lire le journal, un groupe système suffit : lequel ?

❓ À quoi sert `set -euo pipefail` ? Pourquoi écrire dans un fichier `.tmp` puis le renommer ?

## 4.2 Un timer plutôt que cron

Créez `controle.service` (type `oneshot`, sous le compte `controle`) et `controle.timer`, qui lance le contrôle **toutes les 15 minutes** et rattrape une exécution manquée si la machine était éteinte.

```bash
sudo systemctl enable --now controle.timer
systemctl list-timers 'controle*'
sudo systemctl start controle.service     # exécution immédiate pour tester
```

❓ Votre script renvoie `1` en cas d'alerte : quel effet sur `controle.service`, et sur la section « services en échec » du rapport suivant ? Que proposez-vous ?

❓ Citez deux avantages d'un timer systemd sur une ligne de `crontab`.

## 4.3 Mises à jour de sécurité automatiques

Vérifiez que `unattended-upgrades` est installé et actif, et qu'il n'applique que les mises à jour de **sécurité**. Faites un essai à blanc :

```bash
systemctl status unattended-upgrades
cat /etc/apt/apt.conf.d/20auto-upgrades
sudo unattended-upgrade --dry-run --debug
systemctl list-timers 'apt-daily*'
```

❓ Quels timers systemd déclenchent ces mises à jour ? Où en trouve-t-on les traces ?

❓ Quels risques présentent des mises à jour automatiques en production ? Faut-il autoriser le redémarrage automatique ?

::: encadre
**Jalon J3 · Services** — à valider avec le formateur

- les unités du prestataire sont neutralisées, plus rien n'écoute sur le port 4444 ;
- `pme-status` actif, sous le compte `controle` ;
- `controle.timer` actif et la page d'état mise à jour il y a moins de 20 minutes ;
- mises à jour de sécurité automatiques actives.
:::

::: astuce
**Pour aller plus loin** : faites passer `controle.sh` dans `shellcheck` sans aucun avertissement. Rejouez toute la phase 1 sur une VM neuve avec un playbook **Ansible** (IA permise : relisez chaque tâche avant de l'exécuter, et expliquez ce qui le rend rejouable sans effet de bord).
:::

# Annexe — Indices {.saut-page}

N'ouvrez un indice qu'après 10 minutes de recherche, et toujours dans l'ordre. Notez dans votre journal ceux que vous avez utilisés.

## E1 · Qui peut devenir root ?

1. Les droits sudo ne viennent pas seulement du groupe `sudo`.
2. Regardez le contenu du répertoire `/etc/sudoers.d/`.
3. `sudo ls -l /etc/sudoers.d/`, puis `sudo cat` du fichier qui n'a rien à faire là ; `getent passwd` du compte concerné.

## E2 · Un fichier modifiable par tous

1. Cherchez les fichiers modifiables par « les autres » (`o+w`), en évitant `/proc`.
2. `find` sait filtrer par droits (`-perm`) et rester sur une seule partition (`-xdev`). Ensuite, cherchez qui lance le fichier trouvé.
3. `sudo find / -xdev -type f -perm -o+w 2>/dev/null`, puis `grep -r <nom-du-fichier> /etc/cron*`.

## E3 · Les notes du prestataire

1. Les fichiers dont le nom commence par un point ne s'affichent pas avec un simple `ls`.
2. `ls -la` dans les répertoires de `/opt`, ou `find /opt -name '.*'`.
3. `find /opt -type f -name '.*'` puis `cat` du fichier trouvé.

## E4 · L'ancien journal d'authentification

1. Isolez d'abord les lignes d'échec avec `grep`, puis la colonne qui contient l'adresse IP.
2. `awk '{print $(NF-3)}'` affiche le 4e champ en partant de la fin de la ligne. Enchaînez ensuite `sort`, `uniq -c` et `sort -rn`.
3. `sudo grep 'Failed password' /var/log/presta/auth.log.1 | awk '{print $(NF-3)}' | sort | uniq -c | sort -rn | head -3`, puis `sudo grep Accepted /var/log/presta/auth.log.1 | grep <adresse>`.

## 1.4 · Créer les comptes

1. `adduser` est interactif : il crée le répertoire personnel et demande un mot de passe. `useradd` est la commande de bas niveau : sans option, ni l'un ni l'autre.
2. `alice` a besoin d'un **mot de passe**, même si SSH passera par clé : pour `ssh-copy-id` (2.1) et pour `sudo`, qui le lui demandera. Ajouter un compte à un groupe : `usermod -aG`.
3. `sudo passwd alice`. Et **jamais `usermod -G` sans `-a`** : `-G` seul remplace tous les groupes secondaires. Appliqué à `valtorine`, il lui retire `sudo` : vous perdez votre accès administrateur.

## 2.5 · Les clés du prestataire

1. La clé porte un commentaire reconnaissable ; les notes vous disent chez qui elle a été déposée.
2. `find` peut lancer une commande sur chaque fichier trouvé (`-exec`).
3. `sudo find / -xdev -name authorized_keys -exec grep -H presta {} \;`

## E5 · Les unités du prestataire

1. Un timer apparaît dans `systemctl list-timers --all` ; un port ouvert dans `ss -tlnp`.
2. `ss -tlnp` donne le PID du processus qui écoute ; `systemctl status` accepte un PID.
3. `sudo ss -tlnp | grep 4444`, puis `systemctl status <PID>` ; `systemctl cat` des unités trouvées.

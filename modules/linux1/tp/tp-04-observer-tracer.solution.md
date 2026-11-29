---
title: "TP 4 — Observer et tracer · Corrigé"
sous-titre: "Corrigé formateur"
numerotation: false
---

::: attention
Document formateur : ne pas distribuer. Les **kits de rattrapage** se donnent au point de synchronisation suivant aux étudiants bloqués.
:::

# Phase 1 — Centraliser les traces

## Corrigé

```bash
# srv
sudo install -d -o syslog -g adm -m 0750 /var/log/central
```

```text
# srv : /etc/rsyslog.d/10-central.conf
module(load="imudp")
input(type="imudp" port="514" ruleset="distant")
module(load="imtcp")
input(type="imtcp" port="514" ruleset="distant")

template(name="ParMachine" type="string"
         string="/var/log/central/%HOSTNAME:::secpath-replace%/%PROGRAMNAME:::secpath-replace%.log")

ruleset(name="distant") {
    action(type="omfile" dynaFile="ParMachine" dirCreateMode="0750" fileCreateMode="0640")
}
```

```bash
sudo rsyslogd -N1 && sudo systemctl restart rsyslog
sudo ss -tulpn | grep 514
```

```text
# gw et client : /etc/rsyslog.d/90-central.conf
*.* @@10.10.20.20:514
```

| Où | Réglage |
|---|---|
| pfSense, *Status › System Logs › Settings* | « Enable Remote Logging », source : interface DMZ, serveur `10.10.20.20:514`, contenu : « Everything » (ou au moins *Firewall Events*) |
| pfSense, règles LAN (avant le blocage final) | pass, LAN net → `10.10.20.20`, TCP `514` |

## Réponses attendues

- **Persistance** : sous Ubuntu, `/var/log/journal/` existe, le journal est donc persistant ; taille limitée par défaut à 10 % du système de fichiers (plafond de 4 Go), réglable par `SystemMaxUse` dans `journald.conf`.
- **Heure** : corréler des évènements de plusieurs machines suppose des horloges alignées à la seconde près ; sinon l'ordre des faits est faux. `timedatectl` doit indiquer « System clock synchronized: yes » (systemd-timesyncd) ; pfSense a son propre service NTP.
- **Pourquoi centraliser** : un attaquant root efface ou modifie les journaux locaux (comme le `history -c` du prestataire) ; une copie partie aussitôt vers une autre machine lui échappe. Centraliser permet aussi de corréler (une même attaque vue par pfSense, le bastion et le serveur) et de conserver plus longtemps.
- **TCP / UDP** : en UDP, aucun accusé de réception : des messages se perdent sans que personne le sache. En TCP simple, si `srv` est arrêté, `gw` met en mémoire puis abandonne : il faut une **file d'attente sur disque** (pour aller plus loin) pour ne rien perdre.
- **Qui peut écrire** : toute machine qui joint le port 514 de `srv` (la DMZ en entier, et le LAN par la règle ouverte), sans authentification ; en UDP, l'adresse source peut même être usurpée. On peut donc injecter de faux messages, ou noyer les vrais. D'où `secpath-replace` (un nom de machine forgé comme `../../etc` ne sort pas de `/var/log/central`), le filtrage des émetteurs et, mieux, rsyslog en TLS avec authentification mutuelle.

## Pièges fréquents

- `/var/log/central` créé par root sans changer le propriétaire : rsyslog, qui abandonne ses privilèges pour l'utilisateur `syslog`, ne peut pas y écrire (rien n'arrive, erreur seulement dans le journal de rsyslog).
- Règles de réception sans `ruleset` : les messages reçus finissent **aussi** dans `/var/log/syslog` de `srv`.
- Règle pfSense LAN ajoutée **après** le blocage final : jamais atteinte.
- `@` (UDP) au lieu de `@@` (TCP) côté clients alors que seul TCP a été ouvert sur pfSense.

## Kit de rattrapage

Les trois fichiers rsyslog et le tableau pfSense ci-dessus.

# Phase 2 — Détecter et réagir

## Corrigé

```text
# srv : /etc/fail2ban/filter.d/nginx-404.conf
[Definition]
failregex = ^<HOST> .*"[A-Z]+ [^"]*" 404\s
ignoreregex =
```

```ini
# srv : /etc/fail2ban/jail.d/nginx-404.conf
[nginx-404]
enabled   = true
backend   = auto
port      = http,https
filter    = nginx-404
logpath   = /var/log/nginx/access.log
maxretry  = 5
findtime  = 1m
bantime   = 10m
banaction = nftables-multiport
```

```bash
sudo apt install fail2ban
sudo fail2ban-regex /var/log/nginx/access.log /etc/fail2ban/filter.d/nginx-404.conf
sudo systemctl restart fail2ban
sudo fail2ban-client status nginx-404
sudo nft list table inet f2b-table
sudo fail2ban-client set nginx-404 unbanip 10.0.2.2
```

```text
# srv : /etc/audit/rules.d/50-pme.rules
-w /etc/passwd -p wa -k comptes
-w /etc/shadow -p wa -k comptes
-w /etc/group -p wa -k comptes
-w /etc/sudoers -p wa -k sudo
-w /etc/sudoers.d/ -p wa -k sudo
-w /root/.ssh/ -p wa -k cles_ssh
-w /etc/systemd/system/ -p wa -k persistance
-w /etc/cron.d/ -p wa -k persistance
-w /etc/shadow -p r -k lecture_shadow
-a always,exit -F arch=b64 -S execve -F euid=0 -F auid>=1000 -F auid!=unset -k commandes_root
```

```bash
sudo apt install auditd
sudo augenrules --load && sudo auditctl -l
sudo ausearch -k sudo -i
sudo aureport -k --summary
# greffon syslog : /etc/audit/plugins.d/syslog.conf → active = yes
sudo service auditd restart
sudo rm /etc/sudoers.d/99-test /etc/systemd/system/test.timer   # nettoyage après les tests
```

## Réponses attendues

- **Adresse source** : `10.0.2.2`, la passerelle du NAT de VirtualBox, pour toutes les requêtes : VirtualBox réécrit l'adresse de votre poste. pfSense, lui, conserve l'adresse source lors d'une redirection de port : en production, `srv` verrait l'adresse réelle de chaque robot.
- **Limites du blocage par adresse** : derrière un NAT (box, opérateur mobile, entreprise), une seule adresse cache beaucoup d'utilisateurs : on bannit des innocents ; à l'inverse, un attaquant change facilement d'adresse. Si fail2ban bannit le **bastion** (par exemple sur la prison SSH), plus personne n'administre `srv` : on le déclare dans `ignoreip`, et on garde un accès console.
- **`uid` / `auid`** : `uid` = identité effective au moment de l'action (root, à cause de sudo) ; `auid` (*audit UID*) = l'utilisateur qui s'est **connecté** à l'origine (`alice`), conservé à travers `sudo` et `su`. C'est ce qui rend l'action imputable à une personne, ce qu'un compte partagé ne permettait pas.
- **Root qui arrête auditd** : l'arrêt d'auditd lui-même est journalisé, et tout ce qui a été envoyé au serveur central **avant** est hors de sa portée. L'absence soudaine de journaux devient un signal d'alerte.
- **Le prestataire** :

| Action du TP1 | Empêchée par | Détectée ou tracée par |
|---|---|---|
| Compte `support` dans `sudoers.d` | comptes nominatifs, revue des droits | auditd (`sudo`, `comptes`), `auid` |
| Script root modifiable par tous | droits corrects, revue (`find -perm`) | auditd sur les fichiers exécutés par cron (`persistance`) |
| Clé SSH déposée | clés gérées par l'admin, certificats SSH | auditd (`cles_ssh`) |
| Timer d'exfiltration | filtrage sortant pfSense (DMZ : web seulement) | auditd (`persistance`), refus pfSense centralisés |
| Service sur le port 4444 | pfSense (rien d'ouvert vers la DMZ sauf le site), bastion | `ss`, auditd (`persistance`) |
| 312 tentatives de connexion | clés uniquement, SSH non publié (VPN) | journaux centralisés, prison SSH de fail2ban |

## Pièges fréquents

- Filtre fail2ban jamais testé : la prison est « active » mais ne bannit rien. Toujours `fail2ban-regex` sur le vrai journal.
- Paramètre global `backend = systemd` (réglage Debian par défaut pour SSH) hérité par la nouvelle prison : elle lit le journal systemd au lieu du fichier nginx. D'où `backend = auto` dans la prison.
- Bannissement « invisible » : les tests continuent sur une connexion déjà ouverte (navigateur) ; tester avec `curl -m 5`.
- `systemctl restart auditd` refusé (le service interdit l'arrêt manuel) : utiliser `service auditd restart`.
- Règle `execve` sans `-F arch=b64` : avertissement, et appels 32 bits mal pris en compte.

## Kit de rattrapage

Le filtre et la prison fail2ban, puis le fichier de règles auditd ci-dessus.

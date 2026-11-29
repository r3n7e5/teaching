---
title: "TP 4 — Observer et tracer"
sous-titre: "Travaux pratiques"
numerotation: false
---

::: objectifs
- Lire et filtrer les journaux d'une machine avec `journalctl`.
- Centraliser les journaux de toute l'infrastructure, pfSense compris, sur un serveur de logs.
- Détecter une attaque et y répondre automatiquement avec **fail2ban**.
- Tracer qui modifie quoi avec **auditd**, même derrière `sudo`.
:::

::: prerequis
TP3 terminé (jalon J6) : site vitrine publié sur `http://localhost:8080`, proxy et VPN en service.
:::

# Contexte

Au TP1, il a fallu **reconstituer** ce que le prestataire avait fait, à partir de traces éparses et d'un historique qu'il avait tenté d'effacer. La direction veut que cela ne se reproduise plus : chaque machine envoie ses journaux à un serveur central, les attaques sont repérées et bloquées, et toute modification sensible laisse une trace nominative.

# Phase 1 — Centraliser les traces [1h30]{.points}

## 1.1 Lire un journal

Sur `srv` :

```bash
journalctl -b -p warning
journalctl -u ssh --since today
journalctl -t sudo --since "1 hour ago"
journalctl --disk-usage
timedatectl
```

❓ Retrouvez les connexions SSH d'`alice` aujourd'hui, et les commandes qu'elle a lancées avec `sudo`.

❓ Le journal survit-il à un redémarrage ? Où est-il stocké, et combien de place peut-il prendre ?

❓ Pourquoi l'heure de chaque machine doit-elle être synchronisée pour exploiter des journaux ? Vérifiez sur `gw`, `srv`, `client` et pfSense.

## 1.2 Le serveur de logs

`srv` devient le serveur de logs de la PME. Avec rsyslog (fichier dans `/etc/rsyslog.d/`) :

- recevez les journaux en TCP et en UDP sur le port `514` ;
- rangez-les par machine et par programme : `/var/log/central/<machine>/<programme>.log` ;
- les journaux reçus ne doivent pas se mélanger aux journaux locaux de `srv`.

Le répertoire `/var/log/central` doit appartenir à l'utilisateur `syslog` et ne pas être lisible par tous. Vérifiez la configuration (`rsyslogd -N1`) avant de redémarrer le service.

## 1.3 Envoyer les journaux

- **`gw` et `client`** : un fichier dans `/etc/rsyslog.d/` qui envoie tous les journaux à `srv` en TCP.
- **pfSense** : *Status › System Logs › Settings*, journalisation distante vers `10.10.20.20:514`, journaux du pare-feu compris.
- **Règles pfSense** : `client` est sur le LAN, `srv` en DMZ. Autorisez **uniquement** ce flux de journaux.

Testez depuis chaque machine Linux, puis provoquez un refus du pare-feu depuis `client` :

```bash
logger -t test-central "bonjour depuis $(hostname)"
nc -vz -w 3 9.9.9.9 22          # sur client : refusé par pfSense
```

Sur `srv`, retrouvez chaque message et le refus de pfSense dans `/var/log/central/`.

❓ Pourquoi centraliser ? Pensez au `history -c` du prestataire.

❓ TCP ou UDP pour les journaux : qu'est-ce qu'on perd avec UDP ? Que se passe-t-il pour les journaux de `gw` si `srv` est arrêté ?

❓ Qui peut aujourd'hui écrire dans vos journaux centraux ? Un attaquant pourrait-il y injecter de faux messages ?

::: encadre
**Jalon J7 · Traces**

- `srv` reçoit les journaux de `gw`, `client` et pfSense, rangés dans `/var/log/central/<machine>/` ;
- les refus du pare-feu pfSense y apparaissent ;
- `/var/log/central` n'est pas lisible par tous ;
- seul le flux de journaux a été ouvert du LAN vers `srv`.
:::

::: astuce
**Pour aller plus loin** : chiffrez le transport des journaux (rsyslog en TLS). Ajoutez une file d'attente sur disque côté `gw` pour ne rien perdre quand `srv` redémarre. Limitez par le pare-feu local de `srv` les machines autorisées à envoyer des journaux.
:::

# Phase 2 — Détecter et réagir [1h30]{.points}

## 2.1 Repérer les robots

Le site vitrine est publié depuis le TP3. Sur Internet, il sera aussitôt balayé par des robots qui cherchent des pages vulnérables. Simulez-les depuis votre poste :

```bash
for p in wp-login.php .env phpmyadmin/ admin/ backup.zip config.php xmlrpc.php .git/config; do
    curl -s -o /dev/null -w "%{http_code} /$p\n" "http://localhost:8080/$p"
done
```

Sur `srv`, observez ces requêtes dans `/var/log/nginx/access.log`.

❓ Quelle adresse source voit `srv` ? Pourquoi, dans ce labo, toutes les requêtes « venues d'Internet » ont-elles la même adresse ? Et en production ?

## 2.2 Bannir automatiquement

Installez **fail2ban** sur `srv`. Écrivez :

- un **filtre** `nginx-404` qui repère les requêtes en erreur 404 dans le journal d'accès de nginx ; testez-le sur le vrai journal avec `fail2ban-regex` avant de l'activer ;
- une **prison** (`jail.d/`) qui bannit une adresse après **5 erreurs 404 en 1 minute**, pendant 10 minutes, avec l'action **nftables**.

Relancez la simulation de robots, puis :

```bash
sudo fail2ban-client status nginx-404
sudo nft list ruleset           # que fait fail2ban dans le pare-feu de srv ?
curl -m 5 http://localhost:8080 # sur le poste : le site ne répond plus
```

Levez le bannissement (`fail2ban-client set nginx-404 unbanip …`) et vérifiez que le site répond de nouveau.

❓ Une seule adresse est bannie, et c'est tout « Internet » qui disparaît : qu'est-ce que ça montre des limites du blocage par adresse ? Quel risque si fail2ban bannit l'adresse du bastion ?

## 2.3 Tracer les modifications sensibles

Installez **auditd** sur `srv`. Dans un fichier de `/etc/audit/rules.d/`, surveillez, chacun avec une clé (`-k`) :

- les comptes : `/etc/passwd`, `/etc/shadow`, `/etc/group` ;
- les droits d'administration : `/etc/sudoers` et `/etc/sudoers.d/` ;
- les clés SSH de root ;
- la **persistance** : `/etc/systemd/system/` et `/etc/cron.d/` ;
- les commandes exécutées en root par un utilisateur connecté.

Chargez les règles (`augenrules --load`) et vérifiez (`auditctl -l`). Puis, connecté en `alice`, rejouez les gestes du prestataire :

```bash
sudo visudo -f /etc/sudoers.d/99-test        # ajoutez une ligne de commentaire
sudo touch /etc/systemd/system/test.timer
sudo cat /etc/shadow > /dev/null
```

Retrouvez chaque geste avec `ausearch -k <clé> -i`, et un résumé avec `aureport -k`.

❓ Toutes ces commandes sont passées par `sudo`. Qu'indiquent les champs `uid` et `auid` ? Pourquoi `auid` est-il précieux ?

Enfin, faites remonter les évènements d'audit vers le serveur central (greffon `syslog` d'auditd, dans `/etc/audit/plugins.d/`), et vérifiez leur arrivée dans `/var/log/central/`.

❓ Un attaquant devenu root sur `srv` peut arrêter auditd et effacer `/var/log/audit/`. Qu'est-ce qui reste ?

## 2.4 Et si le prestataire revenait ?

❓ Pour chacune de ses actions du TP1, indiquez quel mécanisme du module l'aurait **empêchée**, **détectée** ou **tracée** : compte `support` dans `sudoers.d`, script modifiable par tous, clé SSH déposée, timer d'exfiltration, service sur le port 4444, 312 tentatives de connexion.

::: encadre
**Jalon J8 · Détection et traçabilité**

- prison `nginx-404` active sur `srv` ; une simulation de robots entraîne un bannissement visible dans nftables ;
- règles auditd chargées (comptes, sudo, clés SSH, persistance, commandes root) ;
- les évènements d'audit arrivent sur le serveur central.
:::

::: astuce
**Pour aller plus loin** : ajoutez une **double authentification** à SSH sur le bastion (`libpam-google-authenticator`, codes à usage unique). Ajoutez la prison `recidive`, qui bannit longtemps les adresses bannies plusieurs fois. Lancez un audit de durcissement avec **Lynis** sur `srv` et comparez avec l'état de départ du TP1.
:::

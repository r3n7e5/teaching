---
title: "TP 2 — Réseau et filtrage"
sous-titre: "Travaux pratiques"
version: "1.0"
numerotation: false
---

::: objectifs
- Lire et configurer le réseau d'une machine Linux : adresses, routes, ports en écoute.
- Faire de `gw` une passerelle : routage, NAT, et **reprendre un pare-feu nftables** hérité : le lire, le mettre à l'épreuve, le corriger.
- Remplacer la passerelle par un pare-feu d'entreprise, **pfSense**, qui sépare trois zones : LAN, DMZ et SERVEURS.
- Comprendre ce que l'interface de pfSense fait sous le capot, en appliquant **la même politique** des deux façons.
:::

::: prerequis
TP1 terminé (jalons J1 à J3). Les VM `gw`, `srv` et `client` (Ubuntu Server 26.04 LTS) importées, et la console VirtualBox disponible : vous allez couper des connexions réseau.
:::

# Contexte

Le TP1 l'a montré : chez Valtorine, le bastion protège SSH, mais **rien ne filtre le reste**. Le port 4444 était ouvert à tous, et tout le monde est encore sur le même réseau. La direction veut :

1. un **réseau interne** pour les postes des salariés, qui ne sort sur Internet que pour le web et le DNS ;
2. puis un **vrai pare-feu** qui sépare les postes (LAN), les points d'entrée (DMZ) et les serveurs internes (SERVEURS).

Vous construisez d'abord la passerelle à la main sous Linux, pour comprendre le mécanisme, puis vous la remplacez par pfSense : la topologie cible vue en introduction.

::: info
Avant toute modification réseau ou de filtrage : **gardez la console VirtualBox de la machine ouverte**. Une erreur de règle coupe votre session SSH, pas la console. Le mémo VirtualBox donne l'état de chaque carte réseau, à chaque étape.
:::

# Phase 1 — Réseau et routage [1h30]{.points}

VM allumées : `gw` et `client`. `srv` peut rester éteint jusqu'à la phase 3.

## 1.1 Lire le réseau

Sur `gw` :

```bash
ip -br link
ip -br address
ip route
sudo ss -tulpn
resolvectl status
```

❓ Quelle interface correspond à quelle carte VirtualBox (NAT, host-only) ? Quelle est la route par défaut, et par où sort-elle ?

❓ Quels services écoutent sur `gw`, sur quelles adresses ? Lesquels sont joignables depuis le réseau ?

## 1.2 Un réseau pour les postes

Plan d'adressage de cette phase :

| Réseau | Type VirtualBox | Adresses |
|---|---|---|
| Administration | host-only (existant) | `192.168.56.0/24` : poste `.1`, `gw` `.10` |
| LAN | réseau interne `lan` | `10.42.10.0/24` : `gw` `.1`, `client` `.30` |
| Internet | NAT (existant) | adresse attribuée par VirtualBox |

Dans VirtualBox :

- `gw` : ajoutez une **3e carte** en *Réseau interne*, nom `lan` ;
- `client` : passez la carte 1 en *Réseau interne* `lan`, et désactivez les autres cartes.

Configurez les adresses avec netplan (un fichier dans `/etc/netplan/`, appliqué avec `sudo netplan try`) :

- `gw` : `10.42.10.1/24` sur la nouvelle interface ;
- `client` (par la console VirtualBox) : `10.42.10.30/24`, passerelle `10.42.10.1`, DNS `9.9.9.9`. Remplacez la configuration existante (`ls /etc/netplan/`) : l'ancienne décrit des cartes qui ont changé.

Ajoutez `client` à votre `~/.ssh/config`, en passant par `gw` (`ProxyJump`), et vérifiez `ssh client`.

## 1.3 Router

Depuis `client`, testez :

```bash
ping -c 2 10.42.10.1
ping -c 2 9.9.9.9
```

Le second échoue. Activez le routage sur `gw` **de façon permanente** (un fichier dans `/etc/sysctl.d/`), puis recommencez, en observant le trafic sur l'interface NAT de `gw` :

```bash
sudo tcpdump -ni <interface-NAT> icmp
```

❓ Le paquet sort-il de `gw` ? Avec quelle adresse source ? Pourquoi la réponse ne revient-elle jamais ?

::: astuce
**Pour aller plus loin** : comparez `ss -tulpn` sur `gw`, `srv` et `client`, et dressez la liste des services exposés par machine. Lesquels n'ont aucune raison d'écouter sur le réseau ?
:::

# Phase 2 — Filtrer avec nftables [1h30]{.points}

## 2.0 Comprendre le filtrage

À lire avant d'écrire la moindre règle : tout le reste de la phase en découle.

### Les familles de pare-feu

| Famille | Ce qu'il regarde | Exemples |
|---|---|---|
| **Filtrage sans état** | chaque paquet isolément : adresses, protocole, ports | listes de contrôle d'un routeur |
| **Filtrage avec état** | en plus, la **connexion** à laquelle le paquet appartient | **nftables**, **pfSense** (ce TP) |
| **Applicatif** | le contenu : URL, en-têtes HTTP… | proxy **Squid** (TP3), pare-feu applicatif web |

### Netfilter : où passent les paquets

Le filtrage de Linux se fait **dans le noyau**, par **Netfilter**. Un paquet traverse des **points d'accroche** (*hooks*), et à chacun on peut attacher des règles :

```text
 entrée                    décision de routage
 carte --> PREROUTING --> [ ce paquet est-il pour moi ? ]
           (DNAT)                |                  |
                                oui                non
                                 v                  v
                               INPUT             FORWARD  (si le routage
                                 v                  |      est activé)
                          processus local           |
                                 v                  |
                              OUTPUT                |
                                 v                  v
 carte <-- POSTROUTING <---------+------------------+
 sortie    (SNAT, masquerade)
```

| Le paquet… | Point d'accroche | Exemple dans ce TP |
|---|---|---|
| est destiné à la machine elle-même | `input` | SSH de votre poste vers `gw` |
| traverse la machine (routage) | `forward` | `client` qui va sur Internet **à travers** `gw` |
| est émis par la machine | `output` | `gw` qui fait `apt update` |
| va sortir, juste avant la carte | `postrouting` | changement de l'adresse source (NAT) |
| vient d'arriver, avant le routage | `prerouting` | changement de l'adresse de destination (redirection de port) |

Une erreur classique : filtrer dans `input` le trafic qui **traverse** la machine. Pour un routeur, l'essentiel se passe dans `forward`.

### Le vocabulaire de nftables

- **Table** : un conteneur, avec une **famille** : `ip` (IPv4), `ip6`, ou **`inet`** (les deux à la fois).
- **Chaîne de base** : attachée à un point d'accroche, avec un **type** (`filter` pour filtrer, `nat` pour traduire), une **priorité** (l'ordre entre chaînes du même point), et une **politique** (`accept` ou `drop`) appliquée au paquet qu'aucune règle n'a tranché.
- **Règle** : des **critères** (interface, adresses, protocole, ports, état de connexion…) puis une **action**.

```text
table inet exemple {
    chain entree {
        type filter hook input priority filter; policy drop;
        tcp dport 80 accept                          # critère, puis action
        log prefix "refus-entree: " counter           # rien d'accepté plus haut : on trace
    }
}
```

### Comment une règle est évaluée

- Les règles d'une chaîne sont lues **dans l'ordre**, de haut en bas.
- Une règle s'applique si **tous** ses critères correspondent.
- La **première action définitive** (`accept`, `drop`, `reject`) arrête la lecture de la chaîne. `log` et `counter`, eux, ne tranchent rien : la lecture continue.
- Aucune règle n'a tranché ? C'est la **politique** de la chaîne qui s'applique.
- Conséquence : l'ordre compte. Une règle large placée trop haut masque toutes celles du dessous.

| Action | Effet | Vu par l'émetteur |
|---|---|---|
| `accept` | le paquet passe | — |
| `drop` | jeté en silence | `Connection timed out` |
| `reject` | jeté, avec une réponse d'erreur | `Connection refused` |
| `log` | trace dans le journal du noyau (`journalctl -k`), puis on continue | — |
| `counter` | compte paquets et octets, puis on continue | — |

### Le suivi de connexions

Un pare-feu **avec état** garde la liste des connexions en cours (*conntrack*). Chaque paquet a un **état** :

- `new` : le premier paquet d'une connexion ;
- `established` : un paquet d'une connexion déjà acceptée, **dans les deux sens** ;
- `related` : un paquet lié à une connexion existante (un message d'erreur ICMP, par exemple) ;
- `invalid` : un paquet qui n'appartient à rien de cohérent, à jeter.

On autorise donc le **premier paquet** des flux voulus, et une règle unique laisse passer **tout ce qui suit**, réponses comprises.

### La traduction d'adresses (NAT)

Les adresses du LAN (`10.42.10.0/24`) sont privées : elles ne circulent pas sur Internet. Pour qu'un poste du LAN sorte, la passerelle **remplace l'adresse source** par la sienne en sortie (point `postrouting`) et note la correspondance pour rendre la réponse au bon poste : c'est la **traduction d'adresse source** (SNAT), dont `masquerade` est une forme. L'inverse, **changer la destination** à l'arrivée (point `prerouting`), sert à publier un service interne : redirection de port, ou DNAT (au TP3, avec pfSense).

Le NAT ne remplace pas le filtrage : il se configure dans une chaîne de type `nat`, le filtrage dans des chaînes de type `filter`.

### iptables, ufw, firewalld : et nftables ?

`iptables` est l'ancienne interface de Netfilter : vous la croiserez dans beaucoup de documentations. **nftables** la remplace dans les distributions récentes. Des outils plus simples, comme **ufw** (Ubuntu) ou **firewalld** (Red Hat), écrivent des règles à votre place dans le noyau. Ne mélangez jamais deux de ces outils sur une même machine.

```bash
sudo nft list ruleset                 # tout ce qui est chargé, avec les compteurs
sudo nft -a list ruleset              # idem, avec le numéro (handle) de chaque règle
sudo nft -c -f /etc/nftables.conf     # vérifier un fichier sans l'appliquer
sudo nft -f /etc/nftables.conf        # appliquer
sudo journalctl -k -f                 # suivre les paquets journalisés
```

## 2.1 La politique voulue

Avant de lire ou d'écrire une règle, on écrit la **politique** :

| Flux | Décision |
|---|---|
| LAN → Internet : HTTP, HTTPS, DNS, ping | autorisé, avec traduction d'adresse (NAT) |
| Administration → `gw` : SSH | autorisé |
| `gw` → Internet (mises à jour, DNS) | autorisé |
| Réponses aux connexions autorisées | autorisé |
| Tout le reste, vers `gw` ou à travers `gw`, en IPv4 **comme en IPv6** | **refusé et journalisé** |

## 2.2 Le pare-feu du prestataire

Avant de partir, InfoGérance Express vous a envoyé par mail « le pare-feu de la passerelle, testé, OK pour la prod ». Il est dans votre archive : `tp/fichiers/tp-02/nftables-prestataire.conf`. Son en-tête raconte comment il a été écrit : le prestataire a demandé à un assistant IA de le générer, puis l'a appliqué sans le relire.

```text
« Écris-moi un fichier nftables pour ma passerelle Ubuntu : le réseau 10.42.10.0/24
  sort sur Internet par enp0s3 avec du NAT, et je veux pouvoir m'y connecter en SSH.
  Fais simple, ça doit marcher tout de suite. »
```

Votre mission : **le reprendre**. Le lire, le mettre à l'épreuve, le corriger, et prouver que la politique de 2.1 est appliquée.

::: attention
**Filet de sécurité** : avant d'appliquer un jeu de règles sur une machine distante, programmez son annulation automatique, et annulez-la une fois la connexion vérifiée. Gardez la console VirtualBox de `gw` ouverte.

```bash
sudo systemd-run --on-active=3min /usr/sbin/nft flush ruleset
sudo nft -c -f /etc/nftables.conf      # vérification de syntaxe, sans appliquer
sudo nft -f /etc/nftables.conf
systemctl list-timers 'run-*'          # puis : sudo systemctl stop run-<…>.timer
```
:::

Prenez un snapshot de `gw`, copiez le fichier depuis votre poste, installez-le comme configuration de `gw` et appliquez-le avec le filet de sécurité :

```bash
scp nftables-prestataire.conf gw:/tmp/                      # sur votre poste
sudo cp /tmp/nftables-prestataire.conf /etc/nftables.conf   # sur gw
```

Vérifiez que « ça marche » : depuis `client`, `curl -sI https://www.debian.org | head -1` répond.

## 2.3 Lire avant de tester

Avec la section 2.0 sous les yeux, lisez le fichier chaîne par chaîne. Pour chacune : à quel point d'accroche est-elle attachée, quelle est sa politique, que laisse-t-elle passer ?

Écrivez dans votre journal la **politique réelle** de ce fichier, sous la même forme que le tableau de 2.1, puis comparez les deux tableaux.

❓ L'en-tête de la chaîne `input` affirme « Sécurisé : tout est bloqué par défaut ». Est-ce vrai pour `input` ? Pour le reste du fichier ?

❓ Que filtre ce fichier en **IPv6** ? (Regardez la famille des tables.)

## 2.4 Mettre à l'épreuve

Lancez ces tests et notez pour chacun le résultat **attendu** (d'après 2.1) et le résultat **obtenu** :

```bash
# depuis client
nc -vz -w 3 9.9.9.9 22                  # SSH vers Internet
nc -vz -w 3 10.42.10.1 22               # SSH vers gw, depuis le LAN
ping -c 2 192.168.56.1                  # le réseau d'administration, depuis le LAN
ping -6 -c 2 <adresse fe80:: de gw sur le LAN>%<interface>   # IPv6 (ip -6 -br address sur gw)

# sur gw
sudo apt update                          # gw doit pouvoir se mettre à jour
sudo journalctl -k --since "10 min ago" # les refus sont-ils journalisés ?
sudo tcpdump -ni enp0s8 icmp            # pendant le ping de client vers 192.168.56.1 : quelle adresse source ?
sudo nft -f /etc/nftables.conf; sudo nft list ruleset | grep -c 'dport 22'   # recharger deux fois…
```

**Trouvez au moins 6 défauts.** Pour chacun, notez dans votre journal : la ligne en cause, ce qu'elle laisse faire (ou empêche), et le test qui le prouve.

## 2.5 Corriger

Corrigez `/etc/nftables.conf` pour appliquer **exactement** la politique de 2.1 : une table `inet` (IPv4 et IPv6), des chaînes `input` et `forward` en politique `drop` qui acceptent d'abord les connexions établies, les seuls flux de la politique, et des refus **journalisés** (`log prefix …`). Gardez le fichier lisible : variables (`define`), une règle par flux, des commentaires **vrais**.

Appliquez avec le filet de sécurité, relancez **tous** les tests de 2.4 : chaque résultat obtenu doit être le résultat attendu. Rendez les règles permanentes (`nftables.service`) et vérifiez après un redémarrage de `gw`.

❓ Pourquoi la règle `ct state established,related` est-elle la première ? Quel symptôme du fichier d'origine son absence expliquait-elle ?

❓ Que fait exactement `masquerade` ? Quelle différence avec `snat` ? Pourquoi faut-il préciser l'interface de sortie ?

❓ Que montre `sudo iptables -L` ? Pourquoi ne voit-on pas vos règles ?

❓ Le prestataire avait « testé : le client va sur Internet, le SSH fonctionne ». Pourquoi ces deux tests ne prouvaient-ils rien sur la sécurité ? Qu'est-ce qu'un bon test de pare-feu ?

::: encadre
**Jalon J4 · Passerelle Linux** — à valider avec le formateur

- la liste des défauts du fichier du prestataire est dans votre journal, chacun avec le test qui le prouve ;
- `client` sort sur Internet par `gw` (NAT) en HTTP, HTTPS, DNS et ping, et **rien d'autre** ;
- `input` et `forward` en politique `drop`, IPv4 et IPv6, refus journalisés ; `gw` se met à jour ;
- SSH vers `gw` uniquement depuis le réseau d'administration ;
- règles chargées au démarrage.
:::

::: astuce
**Pour aller plus loin**

- **Réécrivez le prompt** du prestataire pour qu'il soit précis : politique complète, interfaces, IPv6, journalisation. Faites générer un nouveau fichier par un assistant, puis soumettez-le **aux mêmes tests** qu'en 2.4 avant d'en appliquer une ligne. Que constatez-vous ? Un prompt précis exige de savoir ce que l'on veut : lequel des deux, du prompt ou du fichier, vous a demandé le plus de réflexion ?
- Limitez le ping entrant (`limit rate`), regroupez les ports dans un ensemble nommé (`set`).
:::

# Phase 3 — pfSense en coupure [1h30]{.points}

VM allumées : `pfsense`, `gw`, `srv` et `client` (4 × 1 Go).

::: attention
**Avant toute modification, prenez un snapshot de `gw`** (*Machine › Prendre un instantané*, nom : `passerelle-nftables`), VM éteinte de préférence. Il garde votre passerelle Linux de la phase 2, validée au jalon J4 : vous pourrez y revenir si la bascule vers pfSense tourne mal, et retrouver votre `nftables.conf` pour la comparaison de l'étape 4.4. Faites de même pour `srv`, qui change aussi de réseau.
:::

## 3.1 La nouvelle topologie

pfSense devient le pare-feu de Valtorine. `gw` devient le **bastion**, en DMZ, avec les points d'entrée. `srv` rejoint la zone **SERVEURS**, à l'abri :

| Machine | Administration (host-only) | LAN `10.42.10.0/24` | DMZ `10.42.20.0/24` | SERVEURS `10.42.30.0/24` | WAN |
|---|---|---|---|---|---|
| `pfsense` | — | `.1` | `.1` | `.1` | NAT VirtualBox |
| `gw` (bastion) | `192.168.56.10` | `.10` *(provisoire)* | `.10` | — | — |
| `srv` | — | — | — | `.20` | — |
| `client` | — | `.30` | — | — | — |

Le bastion **ne route plus rien** : pour joindre `srv` ou `client`, ses connexions traversent pfSense. Sa patte dans le LAN ne sert qu'à atteindre l'interface web de pfSense ; vous la retirerez en phase 4.

## 3.2 Installer pfSense

Créez une VM `pfsense` (type BSD, FreeBSD 64 bits, 1 Go de mémoire, disque de 8 Go) avec quatre cartes : 1 NAT, 2 réseau interne `lan`, 3 réseau interne `dmz`, 4 réseau interne `serveurs`. Installez pfSense depuis l'ISO fournie, puis, à la console :

- affectez les interfaces : WAN = carte 1, LAN = carte 2, OPT1 = carte 3, OPT2 = carte 4 ;
- adresses : LAN `10.42.10.1/24`, OPT1 `10.42.20.1/24`, OPT2 `10.42.30.1/24`, sans serveur DHCP.

## 3.3 Reconfigurer le réseau

Dans cet ordre, en gardant les consoles ouvertes :

1. **`gw`** : son adresse LAN passe de `.1` à `.10` ; ajoutez une 4e carte en réseau interne `dmz` (`10.42.20.10/24`) ; désactivez sa carte NAT, sa route par défaut passe par pfSense côté DMZ (`10.42.20.1`) ; **désactivez le routage** ; retirez de `nftables.conf` le NAT et les règles de transit (la chaîne `forward` reste en `drop`).
2. **`srv`** : avant tout, adaptez la directive `AllowUsers` du TP1 à la **nouvelle adresse du bastion** (`10.42.20.10`). Puis basculez sa carte host-only en réseau interne `serveurs`, désactivez sa carte NAT, et configurez `10.42.30.20/24`, passerelle et DNS `10.42.30.1`.
3. **Votre poste** : mettez à jour `~/.ssh/config` (nouvelle adresse de `srv`).

`client` n'a rien à changer : sa passerelle `10.42.10.1` est désormais pfSense.

❓ Pourquoi est-il indispensable que le bastion ne route pas ? Que deviendrait le pare-feu sinon ?

## 3.4 Prendre la main sur pfSense

L'interface web n'est accessible que depuis le LAN (règle « anti-lockout »). Passez par le bastion, qui y a encore une patte :

```bash
ssh -N -L 8443:10.42.10.1:443 gw
```

Ouvrez `https://localhost:8443`, connectez-vous, **changez immédiatement le mot de passe par défaut**, et suivez l'assistant (nom, DNS, fuseau horaire). Renommez OPT1 en `DMZ` et OPT2 en `SERVEURS`.

Testez : `client` sort-il sur Internet ? Et `srv` ? Le bastion joint-il `srv` en SSH ?

❓ Pourquoi `client` sort sans aucune règle de votre part, mais pas `srv`, et pourquoi le bastion ne joint-il plus `srv` ? Repérez la règle « anti-lockout » du LAN : à quoi sert-elle, quel risque présente-t-elle ?

# Phase 4 — La politique dans pfSense [1h30]{.points}

## 4.1 La politique

| Flux | Décision |
|---|---|
| LAN → Internet : HTTP, HTTPS, ping | autorisé |
| LAN → pfSense : DNS | autorisé |
| SERVEURS → Internet : HTTP, HTTPS (mises à jour) | autorisé |
| SERVEURS → pfSense : DNS | autorisé |
| DMZ → Internet : HTTP, HTTPS (mises à jour) | autorisé |
| DMZ → pfSense : DNS | autorisé |
| **Bastion** → pfSense : HTTPS (administration) | autorisé |
| **Bastion** → LAN et SERVEURS : SSH | autorisé |
| SERVEURS → LAN, DMZ → LAN, DMZ → SERVEURS : le reste | **refusé et journalisé** |
| Tout le reste | **refusé et journalisé** |

## 4.2 Mettre en œuvre

- Créez des alias : `PORTS_WEB` (80, 443) et `BASTION` (`10.42.20.10`).
- **LAN** : désactivez les règles par défaut « allow LAN to any » (IPv4 et IPv6), puis ajoutez les règles de la politique et une règle finale de blocage journalisée. Passez le DNS de `client` sur `10.42.10.1`.
- **DMZ** : d'abord les règles du bastion (administration de pfSense, SSH vers LAN et SERVEURS), puis le blocage journalisé de la DMZ vers les zones internes, puis les sorties autorisées, et une règle finale de blocage journalisée.
- **SERVEURS** : le blocage journalisé vers le LAN, puis les sorties autorisées, et une règle finale de blocage journalisée.

Une fois la règle d'administration du bastion testée (`ssh -N -L 8443:10.42.20.1:443 gw`), **retirez la patte LAN de `gw`** : le bastion n'en a plus besoin.

::: attention
Les connexions déjà établies survivent aux changements de règles. Pour tester une nouvelle règle, réinitialisez les états (*Diagnostics › States › Reset States*).
:::

## 4.3 Tester et observer

```bash
# depuis client
curl -sI https://www.debian.org | head -1     # autorisé
nc -vz -w 3 9.9.9.9 22                         # refusé
# depuis srv (par le bastion)
sudo apt update                                # autorisé
ping -c 2 10.42.10.30                          # refusé (SERVEURS → LAN)
```

Retrouvez chaque refus dans *Status › System Logs › Firewall*, et les connexions en cours dans *Diagnostics › States*.

❓ Votre connexion SSH du bastion vers `srv` apparaît-elle dans les états de pfSense ? Pourquoi ? Au TP3, une VM `web` rejoindra le bastion dans la DMZ : leur trafic passera-t-il par pfSense ? Qu'en concluez-vous sur le trafic **à l'intérieur** d'une même zone ?

## 4.4 Comparer avec nftables

❓ Pour chaque élément de votre `nftables.conf`, trouvez son équivalent dans pfSense : politique `drop`, `ct state established,related`, `masquerade`, `iifname`, `log`. Dans quel ordre pfSense évalue-t-il les règles d'une interface ?

## 4.5 Sauvegarder la configuration

Exportez la configuration (*Diagnostics › Backup & Restore*) et conservez `config.xml` sur `srv`, copié par le bastion, avec des droits `600`. (Si vous avez fait le TP bonus, ajoutez-le à votre sauvegarde restic.)

❓ Que contient `config.xml` de sensible ? Comment le protéger ?

::: encadre
**Jalon J5 · pfSense** — à valider avec le formateur

- pfSense en coupure : WAN, LAN `10.42.10.0/24`, DMZ `10.42.20.0/24`, SERVEURS `10.42.30.0/24` ;
- `gw` en DMZ, sans patte dans le LAN, et ne route pas ;
- `srv` dans SERVEURS, joignable en SSH uniquement par le bastion, à travers pfSense ;
- la politique est appliquée : sorties web seulement, aucune zone n'atteint le LAN, refus journalisés ;
- `config.xml` exporté et conservé sur `srv`, droits `600`.
:::

::: astuce
**Pour aller plus loin** : désactivez l'anti-lockout du LAN, puisque l'administration passe désormais par le bastion. Relisez vos règles : sont-elles lisibles par un collègue (alias, descriptions) ?
:::

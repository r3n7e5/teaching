---
title: "TP 2 — Réseau et filtrage"
sous-titre: "Travaux pratiques"
numerotation: false
---

::: objectifs
- Lire et configurer le réseau d'une machine Linux : adresses, routes, ports en écoute.
- Faire de `gw` une passerelle : routage, NAT, filtrage **nftables** avec une politique « tout refuser ».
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

## 2.1 La politique

Avant d'écrire une règle, on écrit la **politique** :

| Flux | Décision |
|---|---|
| LAN → Internet : HTTP, HTTPS, DNS, ping | autorisé, avec traduction d'adresse (NAT) |
| Administration → `gw` : SSH | autorisé |
| Réponses aux connexions autorisées | autorisé |
| Tout le reste, vers `gw` ou à travers `gw` | **refusé et journalisé** |

## 2.2 Le jeu de règles

Écrivez `/etc/nftables.conf`, avec :

- des variables (`define`) pour les noms d'interface et le réseau LAN ;
- une table `inet filtre` avec les chaînes `input` et `forward` en politique `drop`, qui acceptent d'abord les connexions déjà établies, puis seulement les flux de la politique, et **journalisent** ce qui est refusé (`log prefix …`) ;
- une table `ip nat` qui **masque** (`masquerade`) le LAN derrière l'interface NAT de `gw`.

::: attention
**Filet de sécurité** : avant d'appliquer un jeu de règles sur une machine distante, programmez son annulation automatique, et annulez-la une fois la connexion vérifiée.

```bash
sudo systemd-run --on-active=3min /usr/sbin/nft flush ruleset
sudo nft -c -f /etc/nftables.conf      # vérification de syntaxe, sans appliquer
sudo nft -f /etc/nftables.conf
systemctl list-timers 'run-*'          # puis : sudo systemctl stop run-<…>.timer
```
:::

Rendez les règles permanentes (`nftables.service`) et vérifiez après un redémarrage de `gw`.

## 2.3 Tester et observer

Depuis `client` :

```bash
curl -sI https://www.debian.org | head -1     # autorisé
ping -c 2 9.9.9.9                              # autorisé
nc -vz -w 3 9.9.9.9 22                         # refusé
```

Sur `gw`, retrouvez les refus dans le journal du noyau (`journalctl -k`) et les compteurs dans `sudo nft list ruleset`.

❓ Pourquoi la règle `ct state established,related` est-elle la première ? Que se passerait-il sans elle ?

❓ Que fait exactement `masquerade` ? Quelle différence avec `snat` ?

❓ Que montre `sudo iptables -L` ? Pourquoi ne voit-on pas vos règles ?

::: encadre
**Jalon J4 · Passerelle Linux** — à valider avec le formateur

- `client` sort sur Internet par `gw` (NAT) en HTTP, HTTPS, DNS et ping, et **rien d'autre** ;
- `input` et `forward` en politique `drop`, refus journalisés ;
- SSH vers `gw` uniquement depuis le réseau d'administration ;
- règles chargées au démarrage.
:::

::: astuce
**Pour aller plus loin** : limitez le ping entrant (`limit rate`), regroupez les ports dans un ensemble nommé (`set`), et ajoutez le support d'IPv6 sans ouvrir plus que la politique.
:::

# Phase 3 — pfSense en coupure [1h30]{.points}

VM allumées : `pfsense`, `gw`, `srv` et `client` (4 × 1 Go).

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
**Jalon J5 · pfSense** — à valider avec le formateur · état de référence avant Noël

- pfSense en coupure : WAN, LAN `10.42.10.0/24`, DMZ `10.42.20.0/24`, SERVEURS `10.42.30.0/24` ;
- `gw` en DMZ, sans patte dans le LAN, et ne route pas ;
- `srv` dans SERVEURS, joignable en SSH uniquement par le bastion, à travers pfSense ;
- la politique est appliquée : sorties web seulement, aucune zone n'atteint le LAN, refus journalisés ;
- `config.xml` exporté et conservé sur `srv`, droits `600`.

**Avant de partir en vacances** : préparez le TP3 (ci-dessous), puis snapshot des quatre VM (pfSense compris) et export (`.ova`) sur un support externe.
:::

::: astuce
**Pour aller plus loin** : désactivez l'anti-lockout du LAN, puisque l'administration passe désormais par le bastion. Relisez vos règles : sont-elles lisibles par un collègue (alias, descriptions) ?
:::

# Avant Noël : préparer le TP3 [30 min]{.points}

À faire au dernier créneau avant les vacances, pour que le TP3 commence directement par le travail utile :

- **pfSense** : installez le paquet **WireGuard** (*System › Package Manager › Available Packages*) ;
- **votre poste** : installez le client **WireGuard** (application officielle sous Windows et macOS, `wireguard-tools` sous Linux) ; si vous n'avez pas les droits administrateur sur votre poste, signalez-le **maintenant** ;
- **VirtualBox**, VM `pfsense`, carte 1 (NAT), *Redirection de ports* : créez deux règles :

| Nom | Protocole | IP hôte | Port hôte | Port invité |
|---|---|---|---|---|
| site | TCP | `127.0.0.1` | `8080` | `8080` |
| vpn | UDP | `127.0.0.1` | `51820` | `51820` |

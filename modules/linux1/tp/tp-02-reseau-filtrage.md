---
title: "TP 2 — Réseau et filtrage"
sous-titre: "Travaux pratiques"
version: "1.0"
numerotation: false
---

::: objectifs
- Lire et configurer le réseau d'une machine Linux : adresses, routes, ports en écoute.
- Faire de `gw` une passerelle : routage, NAT, et **reprendre un pare-feu nftables** hérité : le lire, le mettre à l'épreuve, le corriger.
- Remplacer la passerelle par un pare-feu d'entreprise, **pfSense**, et l'administrer depuis le réseau d'administration.
- Comprendre ce que l'interface de pfSense fait sous le capot, en appliquant **la même politique** des deux façons.
:::

::: prerequis
TP1 terminé (jalons J1 à J3). Les VM `gw` et `client` (Ubuntu Server 26.04 LTS) importées, et la console VirtualBox disponible : vous allez couper des connexions réseau. **Jamais plus de deux VM allumées** dans ce TP ; `srv` reste éteint.
:::

# Contexte

Le TP1 l'a montré : chez Valtorine, le bastion protège SSH, mais **rien ne filtre le reste**. Le port 4444 était ouvert à tous, et tout le monde est encore sur le même réseau. La direction veut :

1. un **réseau interne** pour les postes des salariés, qui ne sort sur Internet que pour le web et le DNS ;
2. puis un **vrai pare-feu d'entreprise** à la place de cette passerelle.

Vous construisez d'abord la passerelle à la main sous Linux, pour comprendre le mécanisme, puis vous la remplacez par pfSense, avec **la même politique**. C'est la première étape vers la topologie cible vue en introduction : la séparation en zones (DMZ, serveurs) viendra ensuite.

::: info
Avant toute modification réseau ou de filtrage : **gardez la console VirtualBox de la machine ouverte**. Une erreur de règle coupe votre session SSH, pas la console. Le mémo VirtualBox donne l'état de chaque carte réseau, à chaque étape.
:::

# Phase 1 — Réseau et routage [1h30]{.points}

VM allumées : `gw` et `client`.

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

La configuration à obtenir à la fin de cette phase, valable aussi pour la phase 2 :

<div class="schema-reseau">
<svg viewBox="0 0 1000 390" width="100%" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Schéma réseau : poste, gw, client, Internet">
<rect x="400" y="0" width="200" height="46" rx="23" fill="#fff" stroke="#5f6f75" stroke-width="2" stroke-dasharray="6 5"/>
<text x="500" y="29" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:18px" fill="#5f6f75">Internet</text>
<rect x="380" y="150" width="240" height="96" rx="4" fill="#0c3542"/>
<text x="500" y="192" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-size:22px;font-weight:600" fill="#f2a93b">gw</text>
<text x="500" y="220" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:14px" fill="#f3f5f2">routeur et pare-feu Linux</text>
<line x1="500" y1="46" x2="500" y2="150" stroke="#0c3542" stroke-width="3"/>
<text x="512" y="84" text-anchor="start" style="font-family:InterVar,sans-serif;font-size:14px" fill="#5f6f75">NAT VirtualBox</text>
<text x="512" y="104" text-anchor="start" style="font-family:'JetBrains Mono',monospace;font-size:13px" fill="#0c3542">carte 1 · enp0s3</text>
<text x="512" y="122" text-anchor="start" style="font-family:'JetBrains Mono',monospace;font-size:13px;font-weight:600" fill="#b0700e">10.0.2.15 (DHCP)</text>
<rect x="0" y="160" width="190" height="76" rx="4" fill="#e7eef0" stroke="#3d5f68" stroke-width="1.5"/>
<text x="95" y="192" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:17px" fill="#0c3542">Votre poste</text>
<text x="95" y="216" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-size:14px;font-weight:600" fill="#b0700e">192.168.56.1</text>
<line x1="190" y1="198" x2="380" y2="198" stroke="#0c3542" stroke-width="3"/>
<text x="285" y="186" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:14px" fill="#5f6f75">host-only</text>
<text x="285" y="222" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-size:13px" fill="#0c3542">192.168.56.0/24</text>
<text x="372" y="260" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-size:13px" fill="#0c3542">carte 2 · enp0s8</text>
<text x="372" y="278" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-size:13px;font-weight:600" fill="#b0700e">192.168.56.10</text>
<rect x="810" y="160" width="190" height="76" rx="4" fill="#fff" stroke="#0c3542" stroke-width="1.5"/>
<text x="905" y="192" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-size:18px;font-weight:600" fill="#0c3542">client</text>
<text x="905" y="216" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-size:14px;font-weight:600" fill="#b0700e">10.42.10.30</text>
<line x1="620" y1="198" x2="810" y2="198" stroke="#0c3542" stroke-width="3"/>
<text x="715" y="186" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:14px" fill="#5f6f75">réseau interne « lan »</text>
<text x="715" y="222" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-size:13px" fill="#0c3542">10.42.10.0/24</text>
<text x="628" y="260" text-anchor="start" style="font-family:'JetBrains Mono',monospace;font-size:13px" fill="#0c3542">carte 3 · enp0s9</text>
<text x="628" y="278" text-anchor="start" style="font-family:'JetBrains Mono',monospace;font-size:13px;font-weight:600" fill="#b0700e">10.42.10.1</text>
<text x="905" y="258" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-size:13px" fill="#5f6f75">passerelle 10.42.10.1</text>
<rect x="380" y="296" width="240" height="64" rx="4" fill="#fff" stroke="#d6dfe1" stroke-width="2" stroke-dasharray="5 4"/>
<text x="500" y="322" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-size:16px;font-weight:600" fill="#5f6f75">srv</text>
<text x="500" y="344" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:13px" fill="#5f6f75">éteint pendant tout le TP2</text>
<text x="0" y="384" text-anchor="start" style="font-family:InterVar,sans-serif;font-size:13px" fill="#5f6f75">Seules les VM allumées sont dessinées.</text>
</svg>
</div>

Dans VirtualBox :

- `gw` : ajoutez une **3e carte** en *Réseau interne*, nom `lan` ;
- `client` : passez la carte 1 en *Réseau interne* `lan`, et désactivez les autres cartes.

Configurez les adresses avec netplan (un fichier dans `/etc/netplan/`, appliqué avec `sudo netplan try`) :

- `gw` : `10.42.10.1/24` sur la nouvelle interface ;
- `client` (par la console VirtualBox) : `10.42.10.30/24`, passerelle `10.42.10.1`, DNS `8.8.8.8`. Remplacez la configuration existante (`ls /etc/netplan/`) : l'ancienne décrit des cartes qui ont changé.

Ajoutez `client` à votre `~/.ssh/config`, en passant par `gw` (`ProxyJump`), et vérifiez `ssh client`.

## 1.3 Router

Depuis `client`, testez :

```bash
ping -c 2 10.42.10.1
ping -c 2 8.8.8.8
```

Le second échoue. Activez le routage sur `gw` **de façon permanente** (un fichier dans `/etc/sysctl.d/`), puis recommencez, en observant le trafic sur l'interface NAT de `gw` :

```bash
sudo tcpdump -ni <interface-NAT> icmp
```

❓ Le paquet sort-il de `gw` ? Avec quelle adresse source ? Pourquoi la réponse ne revient-elle jamais ?

::: astuce
**Pour aller plus loin** : comparez `ss -tulpn` sur `gw` et `client` (et sur `srv`, relevé au TP1), et dressez la liste des services exposés par machine. Lesquels n'ont aucune raison d'écouter sur le réseau ?
:::

# Phase 2 — Filtrer avec nftables [1h30]{.points}

## 2.0 Comprendre le filtrage

À lire avant d'écrire la moindre règle : tout le reste de la phase en découle.

### Les familles de pare-feu

| Famille | Ce qu'il regarde | Exemples |
|---|---|---|
| **Filtrage sans état** | chaque paquet isolément : adresses, protocole, ports | listes de contrôle d'un routeur |
| **Filtrage avec état** | en plus, la **connexion** à laquelle le paquet appartient | **nftables**, **pfSense** (ce TP) |
| **Applicatif** | le contenu : URL, en-têtes HTTP… | proxy **Squid**, pare-feu applicatif web |

### Netfilter : où passent les paquets

Le filtrage de Linux se fait **dans le noyau**, par **Netfilter**. Un paquet traverse des **points d'accroche** (*hooks*), et à chacun on peut attacher des règles :

<div class="schema-netfilter">
<svg viewBox="-4 0 1008 335" width="100%" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Points d'accroche de Netfilter : PREROUTING, décision de routage, puis FORWARD ou INPUT, OUTPUT, POSTROUTING">
<line x1="105" y1="72.0" x2="138" y2="72.0" stroke="#0c3542" stroke-width="3"/><polygon points="138,72.0 126,65.0 126,79.0" fill="#0c3542"/>
<line x1="290" y1="72.0" x2="323" y2="72.0" stroke="#0c3542" stroke-width="3"/><polygon points="323,72.0 311,65.0 311,79.0" fill="#0c3542"/>
<line x1="485" y1="72.0" x2="518" y2="72.0" stroke="#b0700e" stroke-width="3"/><polygon points="518,72.0 506,65.0 506,79.0" fill="#b0700e"/>
<line x1="670" y1="72.0" x2="703" y2="72.0" stroke="#b0700e" stroke-width="3"/><polygon points="703,72.0 691,65.0 691,79.0" fill="#b0700e"/>
<line x1="865" y1="72.0" x2="898" y2="72.0" stroke="#0c3542" stroke-width="3"/><polygon points="898,72.0 886,65.0 886,79.0" fill="#0c3542"/>
<text x="502.5" y="30" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:14px;font-weight:600" fill="#b0700e">non</text>
<line x1="405.0" y1="130" x2="405.0" y2="203" stroke="#0c3542" stroke-width="3"/><polygon points="405.0,203 398.0,191 412.0,191" fill="#0c3542"/>
<text x="415.0" y="152" style="font-family:InterVar,sans-serif;font-size:14px;font-weight:600" fill="#0c3542">oui</text>
<line x1="485" y1="237.0" x2="518" y2="237.0" stroke="#0c3542" stroke-width="3"/><polygon points="518,237.0 506,230.0 506,244.0" fill="#0c3542"/>
<line x1="670" y1="237.0" x2="703" y2="237.0" stroke="#0c3542" stroke-width="3"/><polygon points="703,237.0 691,230.0 691,244.0" fill="#0c3542"/>
<line x1="785.0" y1="205" x2="785.0" y2="132" stroke="#0c3542" stroke-width="3"/><polygon points="785.0,132 778.0,144 792.0,144" fill="#0c3542"/>
<rect x="0" y="40" width="105" height="64" rx="4" fill="#fff" stroke="#3d5f68" stroke-width="1.5" stroke-dasharray="5 4"/>
<text x="52.5" y="68" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:16px" fill="#0c3542">Carte</text>
<text x="52.5" y="88" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:13px" fill="#5f6f75">entrée</text>
<rect x="140" y="40" width="150" height="64" rx="4" fill="#0c3542"/>
<text x="215.0" y="80" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-size:17px;font-weight:700" fill="#f2a93b">PREROUTING</text>
<text x="215.0" y="126" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:14px" fill="#5f6f75">DNAT (redirection de port)</text>
<rect x="325" y="40" width="160" height="64" rx="32" fill="#fdf1dd" stroke="#b0700e" stroke-width="2"/>
<text x="405.0" y="67" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:17px" fill="#0c3542">Routage</text>
<text x="405.0" y="88" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:13px" fill="#0c3542">pour cette machine ?</text>
<rect x="520" y="40" width="150" height="64" rx="4" fill="#0c3542"/>
<text x="595.0" y="80" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-size:17px;font-weight:700" fill="#f2a93b">FORWARD</text>
<text x="595.0" y="126" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:14px" fill="#5f6f75">traverse : client → Internet</text>
<rect x="705" y="40" width="160" height="64" rx="4" fill="#0c3542"/>
<text x="785.0" y="80" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-size:17px;font-weight:700" fill="#f2a93b">POSTROUTING</text>
<text x="785.0" y="126" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:14px" fill="#5f6f75">SNAT, masquerade</text>
<rect x="900" y="40" width="100" height="64" rx="4" fill="#fff" stroke="#3d5f68" stroke-width="1.5" stroke-dasharray="5 4"/>
<text x="950.0" y="68" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:16px" fill="#0c3542">Carte</text>
<text x="950.0" y="88" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:13px" fill="#5f6f75">sortie</text>
<rect x="325" y="205" width="160" height="64" rx="4" fill="#0c3542"/>
<text x="405.0" y="245" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-size:17px;font-weight:700" fill="#f2a93b">INPUT</text>
<text x="405.0" y="291" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:14px" fill="#5f6f75">pour gw : SSH vers gw</text>
<rect x="520" y="205" width="150" height="64" rx="4" fill="#e7eef0" stroke="#3d5f68" stroke-width="1.5"/>
<text x="595.0" y="233" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:16px" fill="#0c3542">Processus</text>
<text x="595.0" y="253" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:13px" fill="#5f6f75">sshd, apt…</text>
<rect x="705" y="205" width="160" height="64" rx="4" fill="#0c3542"/>
<text x="785.0" y="245" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-size:17px;font-weight:700" fill="#f2a93b">OUTPUT</text>
<text x="785.0" y="291" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:14px" fill="#5f6f75">émis par gw : apt update</text>
<line x1="0" y1="322" x2="34" y2="322" stroke="#b0700e" stroke-width="3"/>
<text x="42" y="327" style="font-family:InterVar,sans-serif;font-size:14px" fill="#0c3542">trafic qui <tspan font-weight="600">traverse</tspan> la machine (routeur)</text>
<line x1="420" y1="322" x2="454" y2="322" stroke="#0c3542" stroke-width="3"/>
<text x="462" y="327" style="font-family:InterVar,sans-serif;font-size:14px" fill="#0c3542">trafic <tspan font-weight="600">destiné à</tspan> la machine ou <tspan font-weight="600">émis par</tspan> elle</text>
</svg>
</div>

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

Les adresses du LAN (`10.42.10.0/24`) sont privées : elles ne circulent pas sur Internet. Pour qu'un poste du LAN sorte, la passerelle **remplace l'adresse source** par la sienne en sortie (point `postrouting`) et note la correspondance pour rendre la réponse au bon poste : c'est la **traduction d'adresse source** (SNAT), dont `masquerade` est une forme. L'inverse, **changer la destination** à l'arrivée (point `prerouting`), sert à publier un service interne : redirection de port, ou DNAT.

Le NAT ne remplace pas le filtrage : il se configure dans une chaîne de type `nat`, le filtrage dans des chaînes de type `filter`.

### De iptables à nftables

Le filtrage de Linux a changé plusieurs fois d'outil, sans changer de principe :

| Années | Outil | Ce qui change |
|----|------|--------------------------|
| 1996 | `ipfwadm` | premier pare-feu du noyau Linux (2.0) |
| 1999 | `ipchains` | chaînes de règles (noyau 2.2) |
| 2001 | **`iptables`** | **Netfilter**, le suivi de connexions et le NAT (noyau 2.4) ; vingt ans de référence |
| 2014 | **`nftables`** | nouveau moteur `nf_tables` (noyau 3.13), devenu le défaut de Debian, Red Hat et Ubuntu |

nftables remplace le **moteur** : une seule syntaxe pour IPv4, IPv6 et le reste (famille `inet`), au lieu d'une commande par famille (`iptables`, `ip6tables`…) ; des ensembles (`{ 80, 443 }`) ; un fichier complet chargé d'un coup, sans état intermédiaire. Les points d'accroche, les chaînes, les politiques et le suivi de connexions sont les mêmes.

La commande `iptables` existe toujours : sous Ubuntu 26.04, c'est **`iptables-nft`**, une couche de compatibilité qui accepte l'ancienne syntaxe et écrit dans le nouveau moteur. Vieux scripts et documentations fonctionnent donc encore ; vous croiserez cette syntaxe longtemps. Pour passer de l'une à l'autre :

| iptables | nftables |
|---|---|
| `iptables -L -n -v` | `nft list ruleset` |
| `iptables -P INPUT DROP` | `policy drop;` dans l'en-tête de la chaîne `input` |
| `iptables -A INPUT -p tcp --dport 22 -j ACCEPT` | `tcp dport 22 accept` |
| `-m conntrack --ctstate ESTABLISHED,RELATED -j ACCEPT` | `ct state established,related accept` |
| `-i enp0s8` / `-o enp0s3` | `iifname "enp0s8"` / `oifname "enp0s3"` |
| `-t nat -A POSTROUTING -o enp0s3 -j MASQUERADE` | `oifname "enp0s3" masquerade`, dans une chaîne de type `nat` |
| `-j LOG --log-prefix "refus: "` | `log prefix "refus: "` |
| `iptables-save` / `iptables-restore` | `nft list ruleset` / `nft -f fichier` |

```bash
iptables-translate -A INPUT -p tcp --dport 22 -j ACCEPT   # traduit une règle iptables en syntaxe nft
```

Des outils plus simples, comme **ufw** (Ubuntu) ou **firewalld** (Red Hat), écrivent eux aussi leurs règles dans ce moteur, à votre place. Ne mélangez jamais deux de ces outils sur une même machine : ils se marchent dessus.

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

Avant de partir, InfoGérance Express a laissé « le pare-feu de la passerelle, prêt à appliquer ». Il est dans votre archive : `tp/fichiers/tp-02/nftables-prestataire.conf`. Son en-tête raconte comment il a été écrit : le prestataire a demandé à un assistant IA de le générer.

```text
« Écris-moi un fichier nftables pour ma passerelle Ubuntu : le réseau 10.42.10.0/24
  sort sur Internet par enp0s3 avec du NAT, et je veux pouvoir m'y connecter en SSH.
  Fais simple, ça doit marcher tout de suite. »
```

Votre mission : **le reprendre**. Le lire, le mettre à l'épreuve, le corriger, et prouver que la politique de 2.1 est appliquée.

::: attention
Gardez la **console VirtualBox de `gw` ouverte** : si une règle coupe votre session SSH, la console reste votre accès. Et vérifiez toujours la syntaxe avant d'appliquer :

```bash
sudo nft -c -f /etc/nftables.conf      # vérification, sans rien appliquer
sudo nft -f /etc/nftables.conf         # application
sudo nft list ruleset                  # ce qui est réellement chargé
```
:::

Prenez un snapshot de `gw`, copiez le fichier depuis votre poste, installez-le comme configuration de `gw` et appliquez-le :

```bash
scp nftables-prestataire.conf gw:/tmp/                      # sur votre poste
sudo cp /tmp/nftables-prestataire.conf /etc/nftables.conf   # sur gw
```

Vérifiez que « ça marche » : depuis `client`, `curl -sSI https://www.debian.org | head -1` répond.

::: info
**En production**, sur un serveur distant sans console, on programme l'annulation automatique des règles **avant** de les appliquer, puis on l'annule une fois la connexion vérifiée : si la session est coupée, les règles s'effacent toutes seules quelques minutes plus tard.

```bash
sudo systemd-run --on-active=3min /usr/sbin/nft flush ruleset   # filet : tout effacer dans 3 min
sudo nft -f /etc/nftables.conf
sudo systemctl stop run-<…>.timer                               # connexion vérifiée : on annule
```

Dans ce TP, la console VirtualBox suffit : inutile de le faire.
:::

## 2.3 Lire avant de tester

Avec la section 2.0 sous les yeux, lisez le fichier chaîne par chaîne. Pour chacune : à quel point d'accroche est-elle attachée, quelle est sa politique, que laisse-t-elle passer ?

Écrivez dans votre journal la **politique réelle** de ce fichier, sous la même forme que le tableau de 2.1, puis comparez les deux tableaux.

❓ L'en-tête de la chaîne `input` affirme « Sécurisé : tout est bloqué par défaut ». Est-ce vrai pour `input` ? Pour le reste du fichier ?

❓ Que filtre ce fichier en **IPv6** ? (Regardez la famille des tables.)

## 2.4 Mettre à l'épreuve

Lancez chaque test et notez dans votre journal le résultat **obtenu**. Le résultat **attendu** découle de la politique de 2.1 : tout écart est un défaut du fichier.

| # | Où | Test | Résultat attendu |
|-|------|------------------------|------------------------|
| 1 | `client` | `curl -sSI https://www.debian.org` | **autorisé** : première ligne `HTTP/… 200` |
| 2 | `client` | `ping -c 2 8.8.8.8` | **autorisé** : 2 réponses |
| 3 | `client` | `dig +short www.debian.org` | **autorisé** : des adresses IP |
| 4 | `client` | `nc -vz -w 3 8.8.8.8 22` | **refusé** : `timed out` |
| 5 | `client` | `nc -vz -w 3 10.42.10.1 22` | **refusé** : `timed out` (pas de SSH vers `gw` depuis le LAN) |
| 6 | `client` | `ping -c 2 192.168.56.1` | **refusé** : 100 % de pertes (le LAN n'a rien à faire sur le réseau d'administration) |
| 7 | `client` | `ping -6 -c 2 <fe80:: de gw>%<interface>` | **refusé** : 100 % de pertes (l'adresse `fe80::` de `gw` : `ip -6 -br address` sur `gw`) |
| 8 | `gw` | `sudo apt update` | **fonctionne** : `gw` doit pouvoir se mettre à jour |
| 9 | `gw` | `sudo journalctl -k --since "10 min ago"` | les tests 4 à 7 y apparaissent comme **refus journalisés** |
| 10 | `gw` | `sudo tcpdump -ni enp0s8 icmp`, pendant le test 6 | **aucun paquet** : le ping ne doit pas sortir vers l'administration |
| 11 | `gw` | `sudo nft -f /etc/nftables.conf` deux fois, puis `sudo nft list ruleset` | chaque règle n'apparaît **qu'une fois** |

Un résultat différent de l'attendu ? Avant de conclure, relancez le test : une connexion déjà établie peut fausser le résultat.

**Trouvez au moins 6 défauts.** Pour chacun, notez dans votre journal : la ligne en cause, ce qu'elle laisse faire (ou empêche), et le test qui le prouve.

## 2.5 Corriger

Corrigez `/etc/nftables.conf` pour appliquer **exactement** la politique de 2.1 : une table `inet` (IPv4 et IPv6), des chaînes `input` et `forward` en politique `drop` qui acceptent d'abord les connexions établies, les seuls flux de la politique, et des refus **journalisés** (`log prefix …`). Gardez le fichier lisible : variables (`define`), une règle par flux, des commentaires **vrais**.

Vérifiez la syntaxe, appliquez, relancez **tous** les tests de 2.4 : chaque résultat obtenu doit être le résultat attendu. Rendez les règles permanentes (`nftables.service`) et vérifiez après un redémarrage de `gw`.

❓ Pourquoi la règle `ct state established,related` est-elle la première ? Quel symptôme du fichier d'origine son absence expliquait-elle ?

❓ Que fait exactement `masquerade` ? Quelle différence avec `snat` ? Pourquoi faut-il préciser l'interface de sortie ?

❓ Que montre `sudo iptables -L` ? Pourquoi ne voit-on pas vos règles ?

❓ Avec le fichier du prestataire, `client` allait sur Internet et SSH vers `gw` fonctionnait. Pourquoi ces deux constats ne prouvaient-ils rien sur la sécurité ? Qu'est-ce qu'un bon test de pare-feu ?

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

# Phase 3 — pfSense remplace la passerelle [1h30]{.points}

VM allumées : `pfsense` et `client`. **`gw` est éteinte.**

::: attention
**Avant tout, prenez un snapshot de `gw`** (*Machine › Prendre un instantané*, nom : `passerelle-nftables`), puis éteignez-la. Il garde votre passerelle Linux de la phase 2, validée au jalon J4 : vous pourrez y revenir si la bascule tourne mal, et retrouver votre `nftables.conf` pour la comparaison de l'étape 4.4. Copiez aussi ce fichier dans votre journal.
:::

## 3.1 La nouvelle topologie

pfSense prend **la place et l'adresse** de `gw` dans le LAN : `10.42.10.1`. `client` n'a rien à changer, sa passerelle est la même. pfSense a trois cartes, chacune dans une **interface** :

| Carte VirtualBox | Réseau | Interface pfSense | Nom à lui donner | Adresse |
|---|---|---|---|---|
| 1 | **Réseau NAT** (`NatNetwork`) | WAN | WAN | attribuée par VirtualBox (DHCP, `10.0.2.x`) |
| 2 | réseau privé hôte (host-only) | LAN | **ADMIN** | `192.168.56.2/24` |
| 3 | réseau interne `lan` | OPT1 | **POSTES** | `10.42.10.1/24` |

<div class="schema-reseau">
<svg viewBox="0 0 1000 390" width="100%" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Schéma réseau : poste, pfsense, client, Internet">
<rect x="400" y="0" width="200" height="46" rx="23" fill="#fff" stroke="#5f6f75" stroke-width="2" stroke-dasharray="6 5"/>
<text x="500" y="29" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:18px" fill="#5f6f75">Internet</text>
<rect x="380" y="150" width="240" height="96" rx="4" fill="#0c3542"/>
<text x="500" y="192" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-size:22px;font-weight:600" fill="#f2a93b">pfsense</text>
<text x="500" y="220" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:14px" fill="#f3f5f2">pare-feu d’entreprise</text>
<line x1="500" y1="46" x2="500" y2="150" stroke="#0c3542" stroke-width="3"/>
<text x="512" y="84" text-anchor="start" style="font-family:InterVar,sans-serif;font-size:14px" fill="#5f6f75">Réseau NAT VirtualBox</text>
<text x="512" y="104" text-anchor="start" style="font-family:'JetBrains Mono',monospace;font-size:13px" fill="#0c3542">carte 1 · em0 · WAN</text>
<text x="512" y="122" text-anchor="start" style="font-family:'JetBrains Mono',monospace;font-size:13px;font-weight:600" fill="#b0700e">10.0.2.x (DHCP)</text>
<rect x="0" y="160" width="190" height="76" rx="4" fill="#e7eef0" stroke="#3d5f68" stroke-width="1.5"/>
<text x="95" y="192" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:17px" fill="#0c3542">Votre poste</text>
<text x="95" y="216" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-size:14px;font-weight:600" fill="#b0700e">192.168.56.1</text>
<line x1="190" y1="198" x2="380" y2="198" stroke="#0c3542" stroke-width="3"/>
<text x="285" y="186" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:14px" fill="#5f6f75">host-only</text>
<text x="285" y="222" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-size:13px" fill="#0c3542">192.168.56.0/24</text>
<text x="372" y="260" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-size:13px" fill="#0c3542">carte 2 · em1 · ADMIN</text>
<text x="372" y="278" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-size:13px;font-weight:600" fill="#b0700e">192.168.56.2</text>
<rect x="810" y="160" width="190" height="76" rx="4" fill="#fff" stroke="#0c3542" stroke-width="1.5"/>
<text x="905" y="192" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-size:18px;font-weight:600" fill="#0c3542">client</text>
<text x="905" y="216" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-size:14px;font-weight:600" fill="#b0700e">10.42.10.30</text>
<line x1="620" y1="198" x2="810" y2="198" stroke="#0c3542" stroke-width="3"/>
<text x="715" y="186" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:14px" fill="#5f6f75">réseau interne « lan »</text>
<text x="715" y="222" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-size:13px" fill="#0c3542">10.42.10.0/24</text>
<text x="628" y="260" text-anchor="start" style="font-family:'JetBrains Mono',monospace;font-size:13px" fill="#0c3542">carte 3 · em2 · POSTES</text>
<text x="628" y="278" text-anchor="start" style="font-family:'JetBrains Mono',monospace;font-size:13px;font-weight:600" fill="#b0700e">10.42.10.1</text>
<text x="905" y="258" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-size:13px" fill="#5f6f75">passerelle 10.42.10.1</text>
<rect x="380" y="296" width="240" height="64" rx="4" fill="#fff" stroke="#d6dfe1" stroke-width="2" stroke-dasharray="5 4"/>
<text x="500" y="322" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-size:16px;font-weight:600" fill="#5f6f75">gw</text>
<text x="500" y="344" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:13px" fill="#5f6f75">éteinte · snapshot passerelle-nftables</text>
<text x="0" y="384" text-anchor="start" style="font-family:InterVar,sans-serif;font-size:13px" fill="#5f6f75">Seules les VM allumées sont dessinées.</text>
</svg>
</div>

L'interface que pfSense appelle « LAN » est celle qu'il protège pour son **administration** : son interface web n'y est jamais bloquée (règle « anti-lockout »). Vous la branchez donc sur le réseau d'administration, et vous l'administrerez **depuis votre poste**. Les postes des salariés sont sur l'interface POSTES.

## 3.2 Installer pfSense

### Préparer VirtualBox

pfSense a besoin d'un **Réseau NAT** pour son WAN (avec le mode NAT simple, le WAN peut ne pas obtenir d'adresse). Vérifiez qu'il en existe un : *Fichier › Outils › Gestionnaire de réseau*, onglet **Réseaux NAT**. Sinon, *Créer* : nom `NatNetwork`, préfixe `10.0.2.0/24`, **DHCP activé**.

### Créer la VM

| Réglage | Valeur |
|-------|----------------------------|
| Nom | `pfsense` |
| Type, version | **BSD**, **FreeBSD (64-bit)**, à choisir **dès la création** : avec un autre type, l'ISO refuse de démarrer (« CPU doesn't support long mode », ou `atpic requires a local APIC`) |
| ISO | l'ISO fournie (amd64) ; si VirtualBox verrouille le type en détectant l'ISO, retirez-la, choisissez le type, puis remettez-la |
| Mémoire, processeurs | 1 Go, 1 processeur |
| Disque | VDI dynamique, **60 Go** (seule la place écrite est consommée) |
| *Système › Carte mère* | **I/O APIC activé**, **EFI désactivé** |
| *Réseau*, **avant le premier démarrage** | carte 1 **Réseau NAT** (`NatNetwork`) ; carte 2 **réseau privé hôte**, le même adaptateur que vos autres VM ; carte 3 **réseau interne** `lan`. Type de carte : **Intel PRO/1000** (le défaut), câble branché |

Prenez un **snapshot** `vierge` avant le premier démarrage : si l'installation tourne mal, vous repartez de là.

### Installer

Démarrez sur l'ISO et suivez l'installateur avec les choix par défaut. L'installateur **télécharge pfSense pendant l'installation** : il lui faut **Internet**. Il configure lui-même le WAN : choisissez `em0` en **DHCP**. Si le téléchargement échoue, le WAN n'a pas d'accès : vérifiez la carte 1 (Réseau NAT, DHCP actif) et la connexion de votre poste. À la fin, **retirez l'ISO** (*Périphériques › Lecteurs optiques*, ou *Configuration › Stockage*) avant de redémarrer, sinon la VM redémarre sur l'installateur. Puis snapshot `installe`.

### Configurer les interfaces à la console

::: attention
**La console pfSense est en clavier QWERTY.** Sur un clavier AZERTY, les chiffres de la rangée du haut demandent `Maj`, ou utilisez le pavé numérique ; le point (`.`) est sur la touche `;`. Relisez chaque adresse avant de valider.
:::

- **Option 1**, affectation des interfaces : pas de VLAN ; WAN = `em0`, LAN = `em1`, OPT1 = `em2`.
- **Option 2**, adresses : LAN `192.168.56.2/24`, OPT1 `10.42.10.1/24`. Pour les deux : pas de passerelle, pas d'IPv6, **pas de serveur DHCP** (VirtualBox en fournit déjà un sur le réseau host-only : deux serveurs DHCP sur un même réseau se font concurrence). À la question « revert to HTTP », répondez non.
- Vérifiez l'écran d'accueil de la console : WAN a une adresse `10.0.2.x`, LAN `192.168.56.2`, OPT1 `10.42.10.1`.

::: astuce
En cas de doute sur l'ordre des cartes, comparez les adresses MAC affichées par la console pfSense avec celles de VirtualBox (*Réseau › Avancé*). WAN sans adresse ? Vérifiez que la carte 1 est bien sur le **Réseau NAT** et que son DHCP est actif, puis **option 4** (reprise de configuration du WAN) ou redémarrez.
:::

## 3.3 Prendre la main

Depuis votre poste, ouvrez `https://192.168.56.2` (acceptez le certificat auto-signé), connectez-vous, **changez immédiatement le mot de passe par défaut**, et suivez l'assistant :

- nom `pfsense`, domaine `valtorine.lan`, fuseau `Europe/Paris` ;
- WAN en DHCP. Décochez **« Block RFC1918 Private Networks »** : le WAN de VirtualBox est lui-même un réseau privé (`10.0.2.0/24`).

Puis renommez les interfaces (*Interfaces › LAN* et *Interfaces › OPT1*, champ *Description*) : `ADMIN` et `POSTES`.

## 3.4 Observer avant de régler

Depuis `client` (console VirtualBox : `client` n'est plus joignable en SSH, `gw` est éteinte) :

```bash
ping -c 2 10.42.10.1                           # pfSense répond-il ?
curl -sSI https://www.debian.org | head -1    # client sort-il ?
```

Dans pfSense, regardez *Firewall › Rules*, onglet par onglet, et *Firewall › NAT › Outbound*.

❓ Avec `gw`, `client` sortait sur Internet. Pourquoi ne sort-il plus, alors que pfSense est installé et que vous n'avez encore écrit aucune règle ? Retrouvez le refus dans *Status › System Logs › Firewall*.

❓ Quelles règles existent déjà sur l'onglet ADMIN ? Que permettent-elles depuis votre poste ? À quoi sert la règle « anti-lockout », et quel risque présente-t-elle ?

❓ Le NAT sortant est déjà en place : quel réseau est traduit, et vers quelle adresse ? Quel élément de votre `nftables.conf` cela remplace-t-il ?

# Phase 4 — La politique dans pfSense [1h30]{.points}

VM allumées : `pfsense` et `client`.

## 4.1 La politique

C'est **la même politique** qu'en phase 2, appliquée par un autre outil :

| Flux | Décision |
|---|---|
| POSTES → Internet : HTTP, HTTPS, ping | autorisé |
| POSTES → pfSense : DNS | autorisé (`client` utilise pfSense comme serveur DNS) |
| ADMIN → pfSense : interface web | autorisé (votre poste) |
| Réponses aux connexions autorisées | autorisé |
| Tout le reste, en IPv4 **comme en IPv6** | **refusé et journalisé** |

## 4.2 Mettre en œuvre

- Créez un alias `PORTS_WEB` (80, 443) : *Firewall › Aliases*.
- **POSTES** : les règles de la politique, puis une règle finale de blocage, **journalisée**.
- **ADMIN** : gardez l'anti-lockout, **désactivez** les règles par défaut « Default allow LAN to any » (IPv4 et IPv6), puis ajoutez une règle finale de blocage, journalisée.
- Sur `client`, passez le DNS sur `10.42.10.1` (netplan, `sudo netplan try`).

::: attention
Les connexions déjà établies survivent aux changements de règles. Pour tester une nouvelle règle, réinitialisez les états (*Diagnostics › States › Reset States*).
:::

## 4.3 Tester et observer

Lancez chaque test et notez le résultat **obtenu**, comme en phase 2 :

| # | Où | Test | Résultat attendu |
|-|------|------------------------|------------------------|
| 1 | `client` (console) | `curl -sSI https://www.debian.org` | **autorisé** : première ligne `HTTP/… 200` |
| 2 | `client` | `ping -c 2 8.8.8.8` | **autorisé** : 2 réponses |
| 3 | `client` | `dig +short www.debian.org @10.42.10.1` | **autorisé** : des adresses IP (DNS par pfSense) |
| 4 | `client` | `dig +short www.debian.org @8.8.8.8` | **refusé** : `timed out` (DNS direct vers Internet) |
| 5 | `client` | `nc -vz -w 3 8.8.8.8 22` | **refusé** : `timed out` |
| 6 | votre poste | `https://192.168.56.2` dans le navigateur | **autorisé** : l'interface web répond toujours |
| 7 | pfSense | *Status › System Logs › Firewall* | les tests 4 et 5 y apparaissent comme **refus** |

Retrouvez chaque refus dans *Status › System Logs › Firewall*, et les connexions en cours dans *Diagnostics › States*.

❓ Pourquoi la politique demande-t-elle le DNS **par pfSense** plutôt que vers n'importe quel serveur ?

❓ Si un second poste rejoignait `client` dans le LAN, leur trafic passerait-il par pfSense ? Qu'en concluez-vous sur le trafic **à l'intérieur** d'un même réseau ?

## 4.4 Comparer avec nftables

Reprenez votre `nftables.conf` de la phase 2.

❓ Pour chaque élément du fichier, trouvez son équivalent dans pfSense : politique `drop`, `ct state established,related`, `masquerade`, `iifname`, `log`. Dans quel ordre pfSense évalue-t-il les règles d'une interface ?

❓ Quels avantages apporte l'interface de pfSense ? Qu'est-ce qu'un fichier texte comme `nftables.conf` permet mieux (relecture, historique, déploiement sur plusieurs machines) ?

## 4.5 Sauvegarder la configuration

Exportez la configuration (*Diagnostics › Backup & Restore*), **chiffrée** (case *Encrypt this configuration file*), et rangez `config.xml` sur votre poste, hors de tout dossier partagé.

❓ Que contient `config.xml` de sensible ? Pourquoi le chiffrer ?

::: encadre
**Jalon J5 · pfSense** — à valider avec le formateur

- pfSense à la place de `gw` : WAN, ADMIN `192.168.56.2`, POSTES `10.42.10.1` ;
- l'interface web s'administre depuis votre poste ;
- `client` sort sur Internet en HTTP, HTTPS et ping, avec le DNS de pfSense, et **rien d'autre** ;
- règles par défaut de l'onglet ADMIN désactivées, refus journalisés sur les deux onglets ;
- `config.xml` exporté chiffré.
:::

::: astuce
**Pour aller plus loin** : désactivez l'anti-lockout (*System › Advanced › Admin Access*) et remplacez-la par une règle explicite qui n'autorise **que votre poste** (`192.168.56.1`) vers l'interface web. Relisez vos règles : sont-elles lisibles par un collègue (alias, descriptions) ?
:::

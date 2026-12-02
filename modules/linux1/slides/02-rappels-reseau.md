---
marp: true
theme: eliden
paginate: true
title: "Linux — Administration avancée : rappels réseau"
lang: fr-FR
---

<!-- _class: titre -->
<!-- _paginate: skip -->

### Rappels avant le TP2

# Le réseau, des couches à la requête

**Renan DARCEL**

<!--
⏱ 1h20, en début de séance 6, avant le TP2. Rythme : poser des questions, faire taper les commandes sur srv au fil de l'eau.
Objectif : que chacun sache, avant de construire un routeur et un pare-feu, ce qui circule sur le fil et comment le voir sous Linux.
-->

---

## cat sommaire.txt

1. Les couches
2. DHCP, DNS, HTTPS
3. Diagnostiquer sous Linux
4. Une requête de bout en bout : `https://www.esiea.fr`

---

<!-- _class: chapitre -->

### 01

# Les couches

<!--
⏱ 0:00 → 0:20
-->

---

## cat /etc/osi

| | Couche | Rôle | Unité | Exemples |
|---|---|---|---|---|
| 7 | Application | le service rendu | données | HTTP, DNS, SSH, DHCP |
| 6 | Présentation | format, chiffrement | | TLS (à cheval sur 5-6) |
| 5 | Session | dialogue | | |
| 4 | **Transport** | de programme à programme : **ports** | segment | **TCP**, **UDP** |
| 3 | **Réseau** | de machine à machine, à travers les réseaux : **IP** | paquet | IPv4, IPv6, ICMP |
| 2 | **Liaison** | sur un même réseau local : **MAC** | trame | Ethernet, Wi-Fi, ARP |
| 1 | Physique | le signal | bits | câble, ondes, fibre |

<!--
Le modèle OSI est un modèle de référence : personne n'implémente 7 couches séparées. On s'en sert pour situer un problème et un équipement (« c'est un problème de couche 2 »).
Moyen mnémotechnique (de 1 à 7) : « Pour Le Réseau, Tout Se Passe Automatiquement ».
Les couches 2, 3 et 4 sont celles de l'administrateur réseau et du TP2 : en gras.
-->

---

## diff osi tcp-ip

<div class="colonnes">
<div>

Sur le terrain, on parle le modèle **TCP/IP**, en 4 couches :

- **Application** = OSI 5 à 7
- **Transport** = OSI 4
- **Internet** = OSI 3
- **Accès réseau** = OSI 1 et 2

Chaque couche ne parle qu'à sa voisine, et à **son homologue** de l'autre côté.

</div>
<div class="pile">
<div>Application : HTTP, DNS, SSH, TLS</div>
<div>Transport : TCP, UDP (ports)</div>
<div>Internet : IP, ICMP (adresses)</div>
<div>Accès réseau : Ethernet, Wi-Fi (MAC)</div>
</div>
</div>

<!--
« Couche 7 » reste courant dans le vocabulaire (pare-feu de couche 7, répartiteur de charge de couche 7) : il faut connaître la numérotation OSI même si on raisonne en TCP/IP.
-->

---

## cat trame.txt

<svg viewBox="0 0 1120 300" width="1120" height="300" xmlns="http://www.w3.org/2000/svg">
<rect x="0" y="40" width="1120" height="110" fill="#0c3542"/>
<text x="20" y="70" style="font-family:Jost,sans-serif;font-weight:600;font-size:22px" fill="#f2a93b">Ethernet</text>
<text x="20" y="96" style="font-family:'JetBrains Mono',monospace;font-size:15px" fill="#f3f5f2">MAC source</text>
<text x="20" y="116" style="font-family:'JetBrains Mono',monospace;font-size:15px" fill="#f3f5f2">MAC destination</text>
<rect x="190" y="52" width="910" height="86" fill="#3d5f68"/>
<text x="206" y="80" style="font-family:Jost,sans-serif;font-weight:600;font-size:22px" fill="#f2a93b">IP</text>
<text x="206" y="104" style="font-family:'JetBrains Mono',monospace;font-size:15px" fill="#f3f5f2">IP source</text>
<text x="206" y="124" style="font-family:'JetBrains Mono',monospace;font-size:15px" fill="#f3f5f2">IP destination</text>
<rect x="360" y="62" width="730" height="66" fill="#e7eef0"/>
<text x="376" y="88" style="font-family:Jost,sans-serif;font-weight:600;font-size:22px" fill="#0c3542">TCP</text>
<text x="376" y="112" style="font-family:'JetBrains Mono',monospace;font-size:15px" fill="#0c3542">ports src / dst</text>
<rect x="530" y="70" width="550" height="50" fill="#fdf1dd" stroke="#b0700e"/>
<text x="546" y="101" style="font-family:Jost,sans-serif;font-weight:600;font-size:22px" fill="#0c3542">TLS</text>
<rect x="620" y="78" width="450" height="34" fill="#f2a93b"/>
<text x="845" y="101" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-size:17px;font-weight:600" fill="#0c3542">GET / HTTP/1.1  Host: www.esiea.fr</text>
<text x="95" y="185" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:16px" fill="#5f6f75">couche 2</text>
<text x="275" y="185" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:16px" fill="#5f6f75">couche 3</text>
<text x="445" y="185" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:16px" fill="#5f6f75">couche 4</text>
<text x="575" y="185" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:16px" fill="#5f6f75">chiffrement</text>
<text x="845" y="185" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:16px" fill="#5f6f75">couche 7 : la vraie demande</text>
<text x="560" y="240" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:21px" fill="#0c3542">Chaque couche <tspan font-weight="600">emballe</tspan> la précédente : c'est l'<tspan font-weight="600">encapsulation</tspan>.</text>
<text x="560" y="272" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:21px" fill="#0c3542">Un switch lit l'enveloppe Ethernet, un routeur l'enveloppe IP, un pare-feu IP + ports.</text>
</svg>

<!--
À l'envoi on emballe (7 → 1), à la réception on déballe (1 → 7).
Ordres de grandeur : en-tête Ethernet 14 octets, IP 20, TCP 20 ; trame Ethernet de 1500 octets utiles maximum (MTU).
Point clé pour la suite : l'enveloppe Ethernet est refaite à chaque saut de routeur (nouvelles MAC), l'enveloppe IP traverse tout le trajet (sauf NAT).
-->

---

## grep adresse /etc/couches

| Couche | Adresse | Portée | Qui la lit |
|---|---|---|---|
| 2 | **MAC** `08:00:27:3a:91:0c` | le réseau local seulement | switch |
| 3 | **IP** `10.42.10.30` | de bout en bout (sauf NAT) | routeur |
| 4 | **port** `443` | le service sur la machine | pare-feu |
| 7 | **nom** `www.esiea.fr` | lisible par les humains | proxy, DNS |

**ARP** fait le lien entre 3 et 2 : « qui a l'IP `10.42.10.1` ? donnez-moi votre MAC ».

<div class="question">

Votre pare-feu du TP2 filtre sur quelles couches ?

</div>

<!--
Réponse : 3 et 4 (adresses, protocole, ports), plus l'état de la connexion (suivi de connexion, conntrack). pfSense, pareil. Le proxy Squid du TP3 travaille en couche 7.
Les adresses MAC VirtualBox commencent par 08:00:27.
IPv6 remplace ARP par NDP (Neighbor Discovery, en ICMPv6).
-->

---

## cat /etc/services

<div class="colonnes">
<div>

| Port | Service |
|---|---|
| 22/tcp | SSH |
| 53/udp + tcp | DNS |
| 67-68/udp | DHCP |
| 80/tcp, 443/tcp | HTTP, HTTPS |
| 123/udp | NTP (heure) |
| 514/udp | syslog |
| 3128/tcp | proxy Squid |
| 51820/udp | WireGuard |

</div>
<div>

**TCP** : connexion établie, ordre garanti, renvoi des pertes. Plus lent à démarrer.

**UDP** : on envoie, sans garantie. Rapide, simple : DNS, DHCP, VPN, vidéo.

Ports **< 1024** : réservés à root.

</div>
</div>

<!--
Le fichier /etc/services existe vraiment : c'est la table nom ↔ numéro (grep 3128 /etc/services).
Tous ces ports reviendront dans les TP : 22 (TP1), 53/67 (TP2, pfSense), 80/443/3128/51820 (TP3), 514 (TP4).
DNS passe en TCP pour les grosses réponses et les transferts de zone.
-->

---

## ss -tan

<div class="colonnes">
<div class="log">

```text
client                     serveur
  │ ─── SYN ─────────────────▶ │  LISTEN
  │ ◀── SYN, ACK ──────────── │
  │ ─── ACK ─────────────────▶ │  ESTAB
  │ ═══ données ════════════▶ │
  │ ◀══ données ═════════════ │
  │ ─── FIN ─────────────────▶ │
```

</div>
<div>

- La **poignée de main en 3 temps** ouvre toute connexion TCP
- `ss -tan` montre l'état : `LISTEN`, `SYN-SENT`, `ESTAB`, `TIME-WAIT`
- Un `SYN-SENT` qui dure : personne ne répond, **paquet filtré**
- Un refus immédiat (`RST`) : rien n'écoute sur ce port

</div>
</div>

<!--
Le SYN sans réponse et le RST sont les deux signatures à reconnaître au TP2 : « timeout » (DROP du pare-feu) contre « connection refused » (port fermé, ou REJECT).
Démo possible sur srv : ss -tan pendant une connexion SSH.
-->

---

<!-- _class: chapitre -->

### 02

# DHCP, DNS, HTTPS

<!--
⏱ 0:20 → 0:45
-->

---

## cat dhcp.txt

<div class="colonnes">
<div class="log">

```text
poste                         serveur DHCP
  │ ── DISCOVER (diffusion) ──▶ │
  │ ◀──────────── OFFER ─────── │
  │ ── REQUEST (diffusion) ───▶ │
  │ ◀──────────── ACK ───────── │
       UDP 68 → 67, puis 67 → 68
```

</div>
<div>

Le poste n'a pas encore d'IP : il **crie** sur le réseau local (`255.255.255.255`).

Il reçoit, pour une durée limitée (**bail**) :

- son adresse et son masque
- la **passerelle**
- les serveurs **DNS**

</div>
</div>

<!--
DORA : Discover, Offer, Request, Ack. Le renouvellement se tente à mi-bail, directement auprès du serveur.
La diffusion ne traverse pas les routeurs : un serveur DHCP par réseau local, ou un relais (DHCP relay).
Dans les TP : le NAT de VirtualBox fait serveur DHCP (10.0.2.15) ; au TP2, pfSense devient le serveur DHCP du LAN.
Sous Ubuntu Server, c'est systemd-networkd qui fait le client DHCP (netplan dhcp4: true) : networkctl status enp0s3.
Attaque classique : un faux serveur DHCP (rogue DHCP) qui annonce sa propre passerelle : tout le trafic passe par l'attaquant.
-->

---

## dig +trace www.esiea.fr

<div class="colonnes d-1-2">
<div>

1. Le poste demande à son **résolveur**
2. Le résolveur, s'il ne sait pas, demande à la **racine** `.`
3. … qui renvoie vers les serveurs de **`.fr`**
4. … qui renvoient vers ceux d'**`esiea.fr`** : Cloudflare
5. Réponse : **`149.62.158.57`**, gardée en cache (**TTL**)

</div>
<div class="pile">
<div>Racine « . »</div>
<div>.fr (AFNIC)</div>
<div>esiea.fr (Cloudflare)</div>
<div>www.esiea.fr = 149.62.158.57</div>
</div>
</div>

<!--
Relevé le 30/11/2026 : esiea.fr est délégué à terry.ns.cloudflare.com et amber.ns.cloudflare.com ; www.esiea.fr → 149.62.158.57 (adresse IPv4 seule, pas d'AAAA). À revérifier en direct avec dig, ça peut changer.
Le résolveur fait le travail (requête récursive) ; les serveurs interrogés répondent seulement « demandez plutôt à… » (requêtes itératives).
DNS est en clair (UDP 53) : tout le réseau voit quels sites vous visitez, sauf DNS chiffré (DoH, DoT).
Démo : dig +trace www.esiea.fr depuis srv (la pile se lit de haut en bas, dans l'ordre des requêtes).
-->

---

## dig esiea.fr ANY

| Type | Rôle | Exemple (esiea.fr) |
|---|---|---|
| `A` / `AAAA` | nom → IPv4 / IPv6 | `www` → `149.62.158.57` |
| `CNAME` | alias vers un autre nom | |
| `MX` | serveur de messagerie | `esiea-fr.mail.protection.outlook.com` |
| `NS` | serveurs qui font autorité | `amber.ns.cloudflare.com` |
| `PTR` | IP → nom (résolution inverse) | |
| `TXT` | texte libre : SPF, vérifications | |

```bash
dig +short www.esiea.fr        # la réponse seule
dig MX esiea.fr                # un type précis
dig @1.1.1.1 www.esiea.fr      # en interrogeant un autre résolveur
```

<!--
Le titre est pour l'image : les serveurs refusent souvent ANY aujourd'hui (RFC 8482). On demande type par type.
MX chez Microsoft (Outlook / Exchange Online) : la messagerie de l'école est hébergée chez Microsoft, le site ailleurs. Le DNS cartographie l'infrastructure d'une organisation : c'est la première étape d'une reconnaissance.
-->

---

## resolvectl status

<div class="colonnes">
<div>

Sous Ubuntu, une application qui cherche un nom passe par :

1. **`/etc/hosts`** d'abord (ordre fixé par `/etc/nsswitch.conf`)
2. le résolveur local **systemd-resolved**, `127.0.0.53`
3. les DNS reçus par DHCP ou écrits dans netplan

</div>
<div class="log">

```text
$ cat /etc/resolv.conf
nameserver 127.0.0.53

$ resolvectl query www.esiea.fr
www.esiea.fr: 149.62.158.57

$ getent hosts srv
192.168.56.20   srv
```

</div>
</div>

<!--
Piège : dig interroge directement un serveur DNS et ignore /etc/hosts ; ping, curl et ssh passent par nsswitch (donc par /etc/hosts). getent hosts reproduit ce que voit une application.
resolvectl status montre quel DNS est utilisé sur chaque interface.
Ne pas éditer /etc/resolv.conf à la main : c'est un lien géré par systemd-resolved ; les DNS se déclarent dans netplan (nameservers:).
-->

---

## curl -v https://www.esiea.fr

<div class="log">

```text
* Connected to www.esiea.fr (149.62.158.57) port 443
* SSL connection using TLSv1.3 / TLS_AES_256_GCM_SHA384
* Server certificate:
*  subject: CN=*.esiea.fr
*  expire date: Jan 21 23:59:59 2027 GMT
*  issuer: C=GB; O=Sectigo Limited; CN=Sectigo Public Server Authentication CA DV R36
> GET / HTTP/1.1
> Host: www.esiea.fr
< HTTP/1.1 200 OK
< server: Apache/2.4.69 (Debian)
< content-type: text/html; charset=UTF-8
```

</div>

**HTTPS** = HTTP **dans** un tunnel TLS : TCP d'abord, puis TLS, puis la requête HTTP.

<!--
Extrait relevé le 30/11/2026 (TLS 1.3, certificat générique *.esiea.fr de Sectigo, valable jusqu'au 21/01/2027) ; la présentation exacte de curl -v varie selon la version. Faire la démo en direct depuis srv.
Lignes « * » : ce que curl raconte ; « > » : ce qu'il envoie ; « < » : ce qu'il reçoit.
Remarque sécurité : l'en-tête server annonce le logiciel et sa version : information utile à un attaquant (on le masque en production : ServerTokens Prod sous Apache).
http://www.esiea.fr répond 301 vers https:// : la redirection force le chiffrement.
-->

---

## openssl s_client -connect www.esiea.fr:443

<div class="cartes trois">
<div>

**Ce que TLS garantit**

- **confidentialité** : contenu chiffré
- **intégrité** : pas de modification en route
- **authenticité** du serveur : son certificat

</div>
<div>

**Le certificat**

- signé par une **autorité de certification**
- vérifié jusqu'à une racine de confiance du navigateur ou du système
- valable pour un **nom** et une **durée**

</div>
<div>

**Ce que TLS ne cache pas**

- l'**IP** du serveur
- le **nom** demandé (SNI), sauf ECH
- la requête **DNS**, sauf DoH/DoT
- l'heure, le volume

</div>
</div>

<!--
Un certificat expiré, ou émis pour un autre nom : le navigateur bloque. Erreur fréquente en production : oublier de renouveler (Let's Encrypt et certbot automatisent).
TLS 1.3 chiffre aussi le certificat pendant la poignée de main, mais le SNI du ClientHello reste lisible : un pare-feu ou un proxy sait vers quel site vous allez, pas quelle page.
Question pour le TP3 : le proxy Squid voit-il les URL des pages HTTPS ? Non : il voit « CONNECT www.esiea.fr:443 » et relaie un tunnel chiffré, sauf interception TLS (SSL bump, avec un certificat d'entreprise installé sur les postes).
-->

---

<!-- _class: chapitre -->

### 03

# Diagnostiquer sous Linux

<!--
⏱ 0:45 → 1:05
-->

---

## cat methode-diag.txt

| | Question | Commande |
|---|---|---|
| 1 | La carte est-elle branchée et active ? | `ip -br link` |
| 2 | Ai-je une adresse sur le bon réseau ? | `ip -br address` |
| 3 | Ai-je une route, ma passerelle répond-elle ? | `ip route`, `ping <passerelle>` |
| 4 | Puis-je sortir de mon réseau ? | `ping 1.1.1.1`, `tracepath` |
| 5 | Les noms se résolvent-ils ? | `resolvectl query`, `dig` |
| 6 | Le port distant répond-il ? | `nc -zv hôte port`, `curl -v` |
| 7 | Le service écoute-t-il, et où ? | `ss -tlnp`, `journalctl -u` |
| 8 | Un pare-feu bloque-t-il ? | `nft list ruleset`, journaux pfSense |

**Du bas vers le haut** : inutile de chercher dans le DNS si la carte est débranchée.

<!--
La méthode compte plus que les commandes : une hypothèse, une commande qui la teste, on remonte.
Raccourci qui fait gagner du temps : ping 1.1.1.1 marche mais ping ubuntu.com non → c'est le DNS, pas le réseau.
-->

---

## ip route get 1.1.1.1

```bash
ip -br link                     # cartes : UP / DOWN
ip -br address                  # adresses
ip route                        # table de routage
ip route get 1.1.1.1            # quelle route, quelle carte, quelle source pour cette destination
ip neigh                        # cache ARP : IP ↔ MAC des voisins
ip -s link show enp0s8          # compteurs : paquets, erreurs, pertes
```

<div class="log">

```text
$ ip route get 1.1.1.1
1.1.1.1 via 10.0.2.2 dev enp0s3 src 10.0.2.15
```

</div>

<!--
ip remplace ifconfig, route et arp (paquet net-tools, absent d'Ubuntu Server par défaut).
ip route get répond à la question du TP2 : « par où part ce paquet ? ». Indispensable quand une machine a plusieurs cartes.
ip neigh : une entrée FAILED ou INCOMPLETE = le voisin ne répond pas en ARP (mauvais réseau interne VirtualBox, carte débranchée).
-->

---

## ping -c 3 10.42.10.1

<div class="colonnes">
<div>

- `ping` : la machine répond-elle ? (ICMP, couche 3)
- `tracepath` / `traceroute` : par quels routeurs passe-t-on ?
- `mtr` : les deux en continu, avec les pertes

</div>
<div class="attention">

Un `ping` qui échoue ne prouve **pas** que la machine est éteinte : beaucoup de pare-feu bloquent ICMP. Un `ping` qui marche ne prouve pas que le **service** répond.

</div>
</div>

<div class="log">

```text
$ tracepath -n 1.1.1.1
 1:  10.42.10.1        0.412ms          ← votre routeur du TP2
 2:  10.0.2.2          0.731ms          ← le NAT de VirtualBox
 3:  192.168.1.254     2.104ms          ← la box ou le réseau de l'école
```

</div>

<!--
Exemple construit pour la topologie du TP2 (le client derrière gw) : les adresses réelles dépendent du réseau de chacun.
tracepath ne demande pas root (paquet iputils-tracepath, installé par défaut) ; traceroute est installé sur les VM.
-->

---

## ss -tlnp

<div class="log">

```text
$ sudo ss -tlnp
State   Local Address:Port   Process
LISTEN  0.0.0.0:22           users:(("sshd",pid=812))
LISTEN  127.0.0.1:8080       users:(("python3",pid=1203))
LISTEN  0.0.0.0:4444         users:(("python3",pid=640))
```

</div>

- `-t` TCP, `-u` UDP, `-l` en écoute, `-n` sans résolution, `-p` processus
- **`0.0.0.0`** : écoute sur toutes les cartes, joignable depuis le réseau
- **`127.0.0.1`** : seulement depuis la machine elle-même

<!--
Le grand classique : « le service tourne mais je n'y accède pas depuis l'extérieur » → il écoute sur 127.0.0.1. C'est voulu pour la page d'état du TP1 (8080, accessible par tunnel SSH).
Le 4444 en 0.0.0.0 : vous le reconnaissez (TP1, presta-debug).
ss remplace netstat. ss -tn (sans -l) : les connexions établies.
-->

---

## nc -zv -w 3 srv 22

```bash
nc -zv -w 3 10.42.30.20 22          # le port TCP répond-il ? (3 s max)
curl -v http://10.42.20.20/         # une vraie requête HTTP, avec les détails
curl -I https://www.esiea.fr        # en-têtes de la réponse seulement
openssl s_client -connect www.esiea.fr:443 -servername www.esiea.fr </dev/null
                                    # le certificat présenté
```

<div class="log">

```text
Connection to 10.42.30.20 22 port [tcp/ssh] succeeded!
nc: connect to 10.42.30.20 port 22 (tcp) failed: Connection refused
nc: connect to 10.42.30.20 port 22 (tcp) timed out: Operation now in progress
```

</div>

<!--
Les trois réponses possibles de nc, à savoir interpréter : ouvert / refusé (rien n'écoute, ou REJECT) / délai dépassé (DROP, ou machine injoignable). Voir le tableau des erreurs plus loin.
Adresses de la topologie cible : 10.42.30.20 = srv (SERVEURS), 10.42.20.20 = web (DMZ, TP3).
-->

---

## tcpdump -ni enp0s3 port 53

<div class="log">

```text
$ sudo tcpdump -ni enp0s3 port 53
10:02:11.120 IP 10.0.2.15.41873 > 10.0.2.3.53: 2201+ A? www.esiea.fr. (30)
10:02:11.141 IP 10.0.2.3.53 > 10.0.2.15.41873: 2201 1/0/0 A 149.62.158.57 (46)
```

</div>

```bash
sudo tcpdump -ni enp0s8 icmp                 # les ping
sudo tcpdump -ni any host 10.42.10.30        # tout ce qui concerne le client
sudo tcpdump -ni enp0s3 -w capture.pcap      # enregistrer, puis ouvrir dans Wireshark
```

<!--
tcpdump est la preuve ultime : le paquet passe-t-il sur cette carte, oui ou non ? Au TP2, on capture sur les deux cartes du routeur pour voir le NAT réécrire la source.
-n : pas de résolution de noms (sinon tcpdump génère lui-même du DNS, qu'il capture…).
Capture = données sensibles (mots de passe en clair, cookies) : à ne pas laisser traîner.
Sortie construite à partir des relevés du 30/11/2026, format exact selon la version.
-->

---

## grep -i error /dev/reseau

| Message | Ce que ça veut dire |
|---|---|
| `Network is unreachable` | aucune route vers ce réseau : `ip route` |
| `No route to host` | le voisin ne répond pas en ARP, ou un pare-feu rejette |
| `Connection refused` | la machine répond, **rien n'écoute** sur ce port (ou `reject`) |
| `Connection timed out` | **aucune réponse** : paquet jeté (`drop`) ou machine injoignable |
| `Could not resolve host`, `Temporary failure in name resolution` | **DNS** |
| `certificate has expired`, `… doesn't match` | **TLS** : date, ou nom du certificat |

<!--
Ce tableau vaut de l'or au TP2 : chaque message pointe une couche.
refused vs timed out : la différence entre « reject » (le pare-feu répond non) et « drop » (le pare-feu se tait). Pour l'extérieur, drop ne révèle pas que la machine existe ; en interne, reject fait gagner du temps de diagnostic.
-->

---

<!-- debut-animation -->

<!-- _class: chapitre -->

### 04

# Une requête de bout en bout

<!--
⏱ 1:05 → 1:20
Animation générée par outils/animation-requete.py : modifier le script, pas les SVG.
-->

---

## ./requete.sh 0/8

<svg viewBox="0 0 1120 440" width="1120" height="440" xmlns="http://www.w3.org/2000/svg">
<rect x="-6" y="24" width="618" height="232" fill="none" stroke="#d6dfe1" stroke-width="2" stroke-dasharray="4 4"/>
<text x="4" y="16" style="font-family:InterVar,sans-serif;font-size:14px" fill="#5f6f75">Réseau de l'école (adresses internes fictives)</text>
<line x1="170" y1="210" x2="222" y2="210" stroke="#d6dfe1" stroke-width="3"/>
<line x1="352" y1="210" x2="404" y2="210" stroke="#d6dfe1" stroke-width="3"/>
<line x1="604" y1="210" x2="656" y2="210" stroke="#d6dfe1" stroke-width="3"/>
<line x1="816" y1="210" x2="868" y2="210" stroke="#d6dfe1" stroke-width="3"/>
<line x1="287" y1="178" x2="287" y2="100" stroke="#d6dfe1" stroke-width="3"/>
<line x1="504" y1="178" x2="504" y2="100" stroke="#d6dfe1" stroke-width="3"/>
<line x1="736" y1="178" x2="736" y2="100" stroke="#d6dfe1" stroke-width="3"/>
<rect x="0" y="178" width="170" height="64" fill="#fff" stroke="#0c3542" stroke-width="1.5"/><text x="85" y="204" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:20px" fill="#0c3542">Portable</text><text x="85" y="226" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-size:14px" fill="#5f6f75">10.60.14.27</text>
<rect x="222" y="178" width="130" height="64" fill="#fff" stroke="#0c3542" stroke-width="1.5"/><text x="287" y="204" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:20px" fill="#0c3542">Wi-Fi</text><text x="287" y="226" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-size:14px" fill="#5f6f75">point d'accès</text>
<rect x="404" y="178" width="200" height="64" fill="#0c3542" stroke="#0c3542" stroke-width="1.5"/><text x="504" y="204" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:20px" fill="#f2a93b">Routeur pare-feu</text><text x="504" y="226" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-size:14px" fill="#f3f5f2">NAT · 10.60.0.1</text>
<rect x="656" y="178" width="160" height="64" rx="30" fill="#fff" stroke="#5f6f75" stroke-width="1.5" stroke-dasharray="6 5"/><text x="736" y="217" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:20px" fill="#5f6f75">Internet</text>
<rect x="868" y="178" width="252" height="64" fill="#fff" stroke="#0c3542" stroke-width="1.5"/><text x="994" y="204" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:20px" fill="#0c3542">www.esiea.fr</text><text x="994" y="226" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-size:14px" fill="#5f6f75">149.62.158.57</text>
<rect x="200" y="40" width="174" height="60" fill="#e7eef0" stroke="#0c3542" stroke-width="1.5"/><text x="287" y="66" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:20px" fill="#0c3542">Serveur DHCP</text><text x="287" y="88" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-size:14px" fill="#5f6f75">de l'école</text>
<rect x="404" y="40" width="200" height="60" fill="#e7eef0" stroke="#0c3542" stroke-width="1.5"/><text x="504" y="66" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:20px" fill="#0c3542">Résolveur DNS</text><text x="504" y="88" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-size:14px" fill="#5f6f75">10.61.0.53</text>
<rect x="656" y="40" width="464" height="60" fill="#e7eef0" stroke="#0c3542" stroke-width="1.5"/><text x="888" y="66" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:20px" fill="#0c3542">Serveurs DNS</text><text x="888" y="88" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-size:14px" fill="#5f6f75">racine · .fr · esiea.fr (Cloudflare)</text>
<text x="560" y="420" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:19px" fill="#0c3542">Un étudiant ouvre son portable à l'école et tape https://www.esiea.fr. Que se passe-t-il ?</text>
</svg>

<!--
Faire deviner l'ordre des étapes avant de dérouler. Les adresses du site sont réelles (relevé du 30/11/2026), celles du réseau de l'école sont inventées : demander aux étudiants de relever les vraies sur leur poste (ip -br address, ip route).
-->

---

## ./requete.sh 1/8 dhcp

<svg viewBox="0 0 1120 440" width="1120" height="440" xmlns="http://www.w3.org/2000/svg">
<rect x="-6" y="24" width="618" height="232" fill="none" stroke="#d6dfe1" stroke-width="2" stroke-dasharray="4 4"/>
<text x="4" y="16" style="font-family:InterVar,sans-serif;font-size:14px" fill="#5f6f75">Réseau de l'école (adresses internes fictives)</text>
<line x1="170" y1="210" x2="222" y2="210" stroke="#d6dfe1" stroke-width="3"/>
<line x1="352" y1="210" x2="404" y2="210" stroke="#d6dfe1" stroke-width="3"/>
<line x1="604" y1="210" x2="656" y2="210" stroke="#d6dfe1" stroke-width="3"/>
<line x1="816" y1="210" x2="868" y2="210" stroke="#d6dfe1" stroke-width="3"/>
<line x1="287" y1="178" x2="287" y2="100" stroke="#d6dfe1" stroke-width="3"/>
<line x1="504" y1="178" x2="504" y2="100" stroke="#d6dfe1" stroke-width="3"/>
<line x1="736" y1="178" x2="736" y2="100" stroke="#d6dfe1" stroke-width="3"/>
<rect x="0" y="178" width="170" height="64" fill="#fff" stroke="#f2a93b" stroke-width="4"/><text x="85" y="204" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:20px" fill="#0c3542">Portable</text><text x="85" y="226" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-size:14px" fill="#5f6f75">10.60.14.27</text>
<rect x="222" y="178" width="130" height="64" fill="#fff" stroke="#0c3542" stroke-width="1.5"/><text x="287" y="204" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:20px" fill="#0c3542">Wi-Fi</text><text x="287" y="226" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-size:14px" fill="#5f6f75">point d'accès</text>
<rect x="404" y="178" width="200" height="64" fill="#0c3542" stroke="#0c3542" stroke-width="1.5"/><text x="504" y="204" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:20px" fill="#f2a93b">Routeur pare-feu</text><text x="504" y="226" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-size:14px" fill="#f3f5f2">NAT · 10.60.0.1</text>
<rect x="656" y="178" width="160" height="64" rx="30" fill="#fff" stroke="#5f6f75" stroke-width="1.5" stroke-dasharray="6 5"/><text x="736" y="217" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:20px" fill="#5f6f75">Internet</text>
<rect x="868" y="178" width="252" height="64" fill="#fff" stroke="#0c3542" stroke-width="1.5"/><text x="994" y="204" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:20px" fill="#0c3542">www.esiea.fr</text><text x="994" y="226" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-size:14px" fill="#5f6f75">149.62.158.57</text>
<rect x="200" y="40" width="174" height="60" fill="#e7eef0" stroke="#f2a93b" stroke-width="4"/><text x="287" y="66" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:20px" fill="#0c3542">Serveur DHCP</text><text x="287" y="88" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-size:14px" fill="#5f6f75">de l'école</text>
<rect x="404" y="40" width="200" height="60" fill="#e7eef0" stroke="#0c3542" stroke-width="1.5"/><text x="504" y="66" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:20px" fill="#0c3542">Résolveur DNS</text><text x="504" y="88" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-size:14px" fill="#5f6f75">10.61.0.53</text>
<rect x="656" y="40" width="464" height="60" fill="#e7eef0" stroke="#0c3542" stroke-width="1.5"/><text x="888" y="66" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:20px" fill="#0c3542">Serveurs DNS</text><text x="888" y="88" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-size:14px" fill="#5f6f75">racine · .fr · esiea.fr (Cloudflare)</text>
<polyline points="170,202 222,202" fill="none" stroke="#b0700e" stroke-width="5" stroke-linejoin="round"/><polygon points="222,202 206,193 206,211" fill="#b0700e"/>
<polyline points="279,178 279,100" fill="none" stroke="#b0700e" stroke-width="5" stroke-linejoin="round"/><polygon points="279,100 270,116 288,116" fill="#b0700e"/>
<text x="300" y="140" text-anchor="start" style="font-family:InterVar,sans-serif;font-size:16px;font-weight:600" fill="#b0700e">DISCOVER, REQUEST</text>
<polyline points="295,100 295,178" fill="none" stroke="#0c3542" stroke-width="5" stroke-linejoin="round"/><polygon points="295,178 286,162 304,162" fill="#0c3542"/>
<polyline points="222,218 170,218" fill="none" stroke="#0c3542" stroke-width="5" stroke-linejoin="round"/><polygon points="170,218 186,209 186,227" fill="#0c3542"/>
<text x="100" y="270" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:16px;font-weight:600" fill="#0c3542">OFFER, ACK</text>
<rect x="0" y="296" width="308" height="84" fill="#0c3542"/><text x="12" y="320" style="font-family:Jost,sans-serif;font-weight:600;font-size:17px" fill="#f2a93b">Ethernet</text><text x="12" y="346" style="font-family:'JetBrains Mono',monospace;font-size:14px" fill="#f3f5f2">3c:22:fb:7a:10:4e →</text><text x="12" y="368" style="font-family:'JetBrains Mono',monospace;font-size:14px" fill="#f3f5f2">ff:ff:ff:ff:ff:ff (tous)</text><rect x="316" y="296" width="190" height="84" fill="#3d5f68"/><text x="328" y="320" style="font-family:Jost,sans-serif;font-weight:600;font-size:17px" fill="#f2a93b">IP</text><text x="328" y="346" style="font-family:'JetBrains Mono',monospace;font-size:14px" fill="#f3f5f2">0.0.0.0 →</text><text x="328" y="368" style="font-family:'JetBrains Mono',monospace;font-size:14px" fill="#f3f5f2">255.255.255.255</text><rect x="514" y="296" width="124" height="84" fill="#e7eef0"/><text x="526" y="320" style="font-family:Jost,sans-serif;font-weight:600;font-size:17px" fill="#0c3542">UDP</text><text x="526" y="346" style="font-family:'JetBrains Mono',monospace;font-size:14px" fill="#0c3542">68 → 67</text><text x="526" y="368" style="font-family:'JetBrains Mono',monospace;font-size:14px" fill="#0c3542"></text><rect x="646" y="296" width="466" height="84" fill="#f2a93b"/><text x="658" y="320" style="font-family:Jost,sans-serif;font-weight:600;font-size:17px" fill="#0c3542">DHCP</text><text x="658" y="346" style="font-family:'JetBrains Mono',monospace;font-size:14px" fill="#0c3542">reçoit : 10.60.14.27/16,</text><text x="658" y="368" style="font-family:'JetBrains Mono',monospace;font-size:14px" fill="#0c3542">passerelle 10.60.0.1, DNS 10.61.0.53</text>
<text x="560" y="420" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:19px" fill="#0c3542">Sans adresse, le portable crie sur le réseau local, et repart avec IP, passerelle et DNS.</text>
</svg>

<!--
Diffusion (broadcast) : tout le réseau local entend, seul le serveur DHCP répond. Sur un Wi-Fi d'école, le point d'accès relaie souvent vers un serveur DHCP central (relais DHCP).
-->

---

## ./requete.sh 2/8 arp

<svg viewBox="0 0 1120 440" width="1120" height="440" xmlns="http://www.w3.org/2000/svg">
<rect x="-6" y="24" width="618" height="232" fill="none" stroke="#d6dfe1" stroke-width="2" stroke-dasharray="4 4"/>
<text x="4" y="16" style="font-family:InterVar,sans-serif;font-size:14px" fill="#5f6f75">Réseau de l'école (adresses internes fictives)</text>
<line x1="170" y1="210" x2="222" y2="210" stroke="#d6dfe1" stroke-width="3"/>
<line x1="352" y1="210" x2="404" y2="210" stroke="#d6dfe1" stroke-width="3"/>
<line x1="604" y1="210" x2="656" y2="210" stroke="#d6dfe1" stroke-width="3"/>
<line x1="816" y1="210" x2="868" y2="210" stroke="#d6dfe1" stroke-width="3"/>
<line x1="287" y1="178" x2="287" y2="100" stroke="#d6dfe1" stroke-width="3"/>
<line x1="504" y1="178" x2="504" y2="100" stroke="#d6dfe1" stroke-width="3"/>
<line x1="736" y1="178" x2="736" y2="100" stroke="#d6dfe1" stroke-width="3"/>
<rect x="0" y="178" width="170" height="64" fill="#fff" stroke="#f2a93b" stroke-width="4"/><text x="85" y="204" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:20px" fill="#0c3542">Portable</text><text x="85" y="226" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-size:14px" fill="#5f6f75">10.60.14.27</text>
<rect x="222" y="178" width="130" height="64" fill="#fff" stroke="#0c3542" stroke-width="1.5"/><text x="287" y="204" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:20px" fill="#0c3542">Wi-Fi</text><text x="287" y="226" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-size:14px" fill="#5f6f75">point d'accès</text>
<rect x="404" y="178" width="200" height="64" fill="#0c3542" stroke="#f2a93b" stroke-width="4"/><text x="504" y="204" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:20px" fill="#f2a93b">Routeur pare-feu</text><text x="504" y="226" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-size:14px" fill="#f3f5f2">NAT · 10.60.0.1</text>
<rect x="656" y="178" width="160" height="64" rx="30" fill="#fff" stroke="#5f6f75" stroke-width="1.5" stroke-dasharray="6 5"/><text x="736" y="217" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:20px" fill="#5f6f75">Internet</text>
<rect x="868" y="178" width="252" height="64" fill="#fff" stroke="#0c3542" stroke-width="1.5"/><text x="994" y="204" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:20px" fill="#0c3542">www.esiea.fr</text><text x="994" y="226" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-size:14px" fill="#5f6f75">149.62.158.57</text>
<rect x="200" y="40" width="174" height="60" fill="#e7eef0" stroke="#0c3542" stroke-width="1.5"/><text x="287" y="66" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:20px" fill="#0c3542">Serveur DHCP</text><text x="287" y="88" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-size:14px" fill="#5f6f75">de l'école</text>
<rect x="404" y="40" width="200" height="60" fill="#e7eef0" stroke="#0c3542" stroke-width="1.5"/><text x="504" y="66" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:20px" fill="#0c3542">Résolveur DNS</text><text x="504" y="88" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-size:14px" fill="#5f6f75">10.61.0.53</text>
<rect x="656" y="40" width="464" height="60" fill="#e7eef0" stroke="#0c3542" stroke-width="1.5"/><text x="888" y="66" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:20px" fill="#0c3542">Serveurs DNS</text><text x="888" y="88" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-size:14px" fill="#5f6f75">racine · .fr · esiea.fr (Cloudflare)</text>
<polyline points="170,202 222,202" fill="none" stroke="#b0700e" stroke-width="5" stroke-linejoin="round"/><polygon points="222,202 206,193 206,211" fill="#b0700e"/>
<polyline points="352,202 404,202" fill="none" stroke="#b0700e" stroke-width="5" stroke-linejoin="round"/><polygon points="404,202 388,193 388,211" fill="#b0700e"/>
<text x="290" y="166" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:16px;font-weight:600" fill="#b0700e">Qui a 10.60.0.1 ?</text>
<polyline points="404,218 352,218" fill="none" stroke="#0c3542" stroke-width="5" stroke-linejoin="round"/><polygon points="352,218 368,209 368,227" fill="#0c3542"/>
<polyline points="222,218 170,218" fill="none" stroke="#0c3542" stroke-width="5" stroke-linejoin="round"/><polygon points="170,218 186,209 186,227" fill="#0c3542"/>
<text x="290" y="270" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:16px;font-weight:600" fill="#0c3542">C'est moi : 00:1a:8c:…</text>
<rect x="0" y="296" width="648" height="84" fill="#0c3542"/><text x="12" y="320" style="font-family:Jost,sans-serif;font-weight:600;font-size:17px" fill="#f2a93b">Ethernet</text><text x="12" y="346" style="font-family:'JetBrains Mono',monospace;font-size:14px" fill="#f3f5f2">3c:22:fb:7a:10:4e →</text><text x="12" y="368" style="font-family:'JetBrains Mono',monospace;font-size:14px" fill="#f3f5f2">ff:ff:ff:ff:ff:ff (tous)</text><rect x="656" y="296" width="456" height="84" fill="#0c3542"/><text x="668" y="320" style="font-family:Jost,sans-serif;font-weight:600;font-size:17px" fill="#f2a93b">ARP</text><text x="668" y="346" style="font-family:'JetBrains Mono',monospace;font-size:14px" fill="#f3f5f2">who-has 10.60.0.1</text><text x="668" y="368" style="font-family:'JetBrains Mono',monospace;font-size:14px" fill="#f3f5f2">tell 10.60.14.27</text>
<text x="560" y="420" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:19px" fill="#0c3542">Pour sortir du réseau local, il faut d'abord l'adresse MAC de la passerelle.</text>
</svg>

<!--
Le résolveur DNS (10.61.0.53) n'est pas sur le même réseau que le portable (10.60.0.0/16) : il faut passer par la passerelle, donc connaître sa MAC. Résultat gardé en cache : ip neigh.
-->

---

## ./requete.sh 3/8 dns

<svg viewBox="0 0 1120 440" width="1120" height="440" xmlns="http://www.w3.org/2000/svg">
<rect x="-6" y="24" width="618" height="232" fill="none" stroke="#d6dfe1" stroke-width="2" stroke-dasharray="4 4"/>
<text x="4" y="16" style="font-family:InterVar,sans-serif;font-size:14px" fill="#5f6f75">Réseau de l'école (adresses internes fictives)</text>
<line x1="170" y1="210" x2="222" y2="210" stroke="#d6dfe1" stroke-width="3"/>
<line x1="352" y1="210" x2="404" y2="210" stroke="#d6dfe1" stroke-width="3"/>
<line x1="604" y1="210" x2="656" y2="210" stroke="#d6dfe1" stroke-width="3"/>
<line x1="816" y1="210" x2="868" y2="210" stroke="#d6dfe1" stroke-width="3"/>
<line x1="287" y1="178" x2="287" y2="100" stroke="#d6dfe1" stroke-width="3"/>
<line x1="504" y1="178" x2="504" y2="100" stroke="#d6dfe1" stroke-width="3"/>
<line x1="736" y1="178" x2="736" y2="100" stroke="#d6dfe1" stroke-width="3"/>
<rect x="0" y="178" width="170" height="64" fill="#fff" stroke="#f2a93b" stroke-width="4"/><text x="85" y="204" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:20px" fill="#0c3542">Portable</text><text x="85" y="226" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-size:14px" fill="#5f6f75">10.60.14.27</text>
<rect x="222" y="178" width="130" height="64" fill="#fff" stroke="#0c3542" stroke-width="1.5"/><text x="287" y="204" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:20px" fill="#0c3542">Wi-Fi</text><text x="287" y="226" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-size:14px" fill="#5f6f75">point d'accès</text>
<rect x="404" y="178" width="200" height="64" fill="#0c3542" stroke="#0c3542" stroke-width="1.5"/><text x="504" y="204" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:20px" fill="#f2a93b">Routeur pare-feu</text><text x="504" y="226" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-size:14px" fill="#f3f5f2">NAT · 10.60.0.1</text>
<rect x="656" y="178" width="160" height="64" rx="30" fill="#fff" stroke="#5f6f75" stroke-width="1.5" stroke-dasharray="6 5"/><text x="736" y="217" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:20px" fill="#5f6f75">Internet</text>
<rect x="868" y="178" width="252" height="64" fill="#fff" stroke="#0c3542" stroke-width="1.5"/><text x="994" y="204" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:20px" fill="#0c3542">www.esiea.fr</text><text x="994" y="226" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-size:14px" fill="#5f6f75">149.62.158.57</text>
<rect x="200" y="40" width="174" height="60" fill="#e7eef0" stroke="#0c3542" stroke-width="1.5"/><text x="287" y="66" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:20px" fill="#0c3542">Serveur DHCP</text><text x="287" y="88" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-size:14px" fill="#5f6f75">de l'école</text>
<rect x="404" y="40" width="200" height="60" fill="#e7eef0" stroke="#f2a93b" stroke-width="4"/><text x="504" y="66" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:20px" fill="#0c3542">Résolveur DNS</text><text x="504" y="88" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-size:14px" fill="#5f6f75">10.61.0.53</text>
<rect x="656" y="40" width="464" height="60" fill="#e7eef0" stroke="#0c3542" stroke-width="1.5"/><text x="888" y="66" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:20px" fill="#0c3542">Serveurs DNS</text><text x="888" y="88" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-size:14px" fill="#5f6f75">racine · .fr · esiea.fr (Cloudflare)</text>
<polyline points="170,202 222,202" fill="none" stroke="#b0700e" stroke-width="5" stroke-linejoin="round"/><polygon points="222,202 206,193 206,211" fill="#b0700e"/>
<polyline points="352,202 404,202" fill="none" stroke="#b0700e" stroke-width="5" stroke-linejoin="round"/><polygon points="404,202 388,193 388,211" fill="#b0700e"/>
<polyline points="496,178 496,100" fill="none" stroke="#b0700e" stroke-width="5" stroke-linejoin="round"/><polygon points="496,100 487,116 505,116" fill="#b0700e"/>
<text x="520" y="140" text-anchor="start" style="font-family:InterVar,sans-serif;font-size:16px;font-weight:600" fill="#b0700e">A? www.esiea.fr</text>
<polyline points="512,100 512,178" fill="none" stroke="#0c3542" stroke-width="5" stroke-linejoin="round"/><polygon points="512,178 503,162 521,162" fill="#0c3542"/>
<polyline points="404,218 352,218" fill="none" stroke="#0c3542" stroke-width="5" stroke-linejoin="round"/><polygon points="352,218 368,209 368,227" fill="#0c3542"/>
<polyline points="222,218 170,218" fill="none" stroke="#0c3542" stroke-width="5" stroke-linejoin="round"/><polygon points="170,218 186,209 186,227" fill="#0c3542"/>
<text x="100" y="270" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:16px;font-weight:600" fill="#0c3542">149.62.158.57</text>
<rect x="0" y="296" width="258" height="84" fill="#0c3542"/><text x="12" y="320" style="font-family:Jost,sans-serif;font-weight:600;font-size:17px" fill="#f2a93b">Ethernet</text><text x="12" y="346" style="font-family:'JetBrains Mono',monospace;font-size:14px" fill="#f3f5f2">→ 00:1a:8c:02:00:01</text><text x="12" y="368" style="font-family:'JetBrains Mono',monospace;font-size:14px" fill="#f3f5f2">(la passerelle)</text><rect x="266" y="296" width="342" height="84" fill="#3d5f68"/><text x="278" y="320" style="font-family:Jost,sans-serif;font-weight:600;font-size:17px" fill="#f2a93b">IP</text><text x="278" y="346" style="font-family:'JetBrains Mono',monospace;font-size:14px" fill="#f3f5f2">10.60.14.27 →</text><text x="278" y="368" style="font-family:'JetBrains Mono',monospace;font-size:14px" fill="#f3f5f2">10.61.0.53 (le résolveur)</text><rect x="616" y="296" width="132" height="84" fill="#e7eef0"/><text x="628" y="320" style="font-family:Jost,sans-serif;font-weight:600;font-size:17px" fill="#0c3542">UDP</text><text x="628" y="346" style="font-family:'JetBrains Mono',monospace;font-size:14px" fill="#0c3542">41873 → 53</text><text x="628" y="368" style="font-family:'JetBrains Mono',monospace;font-size:14px" fill="#0c3542"></text><rect x="756" y="296" width="356" height="84" fill="#f2a93b"/><text x="768" y="320" style="font-family:Jost,sans-serif;font-weight:600;font-size:17px" fill="#0c3542">DNS</text><text x="768" y="346" style="font-family:'JetBrains Mono',monospace;font-size:14px" fill="#0c3542">question : A? www.esiea.fr</text><text x="768" y="368" style="font-family:'JetBrains Mono',monospace;font-size:14px" fill="#0c3542"></text>
<text x="560" y="420" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:19px" fill="#0c3542">MAC de destination : la passerelle. IP de destination : le résolveur. Pas la même machine !</text>
</svg>

<!--
Point clé de tout le chapitre : l'enveloppe Ethernet vise le prochain saut, l'enveloppe IP vise la destination finale. Le port source (41873) est tiré au hasard par le système.
-->

---

## ./requete.sh 4/8 recursion

<svg viewBox="0 0 1120 440" width="1120" height="440" xmlns="http://www.w3.org/2000/svg">
<rect x="-6" y="24" width="618" height="232" fill="none" stroke="#d6dfe1" stroke-width="2" stroke-dasharray="4 4"/>
<text x="4" y="16" style="font-family:InterVar,sans-serif;font-size:14px" fill="#5f6f75">Réseau de l'école (adresses internes fictives)</text>
<line x1="170" y1="210" x2="222" y2="210" stroke="#d6dfe1" stroke-width="3"/>
<line x1="352" y1="210" x2="404" y2="210" stroke="#d6dfe1" stroke-width="3"/>
<line x1="604" y1="210" x2="656" y2="210" stroke="#d6dfe1" stroke-width="3"/>
<line x1="816" y1="210" x2="868" y2="210" stroke="#d6dfe1" stroke-width="3"/>
<line x1="287" y1="178" x2="287" y2="100" stroke="#d6dfe1" stroke-width="3"/>
<line x1="504" y1="178" x2="504" y2="100" stroke="#d6dfe1" stroke-width="3"/>
<line x1="736" y1="178" x2="736" y2="100" stroke="#d6dfe1" stroke-width="3"/>
<rect x="0" y="178" width="170" height="64" fill="#fff" stroke="#0c3542" stroke-width="1.5"/><text x="85" y="204" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:20px" fill="#0c3542">Portable</text><text x="85" y="226" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-size:14px" fill="#5f6f75">10.60.14.27</text>
<rect x="222" y="178" width="130" height="64" fill="#fff" stroke="#0c3542" stroke-width="1.5"/><text x="287" y="204" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:20px" fill="#0c3542">Wi-Fi</text><text x="287" y="226" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-size:14px" fill="#5f6f75">point d'accès</text>
<rect x="404" y="178" width="200" height="64" fill="#0c3542" stroke="#0c3542" stroke-width="1.5"/><text x="504" y="204" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:20px" fill="#f2a93b">Routeur pare-feu</text><text x="504" y="226" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-size:14px" fill="#f3f5f2">NAT · 10.60.0.1</text>
<rect x="656" y="178" width="160" height="64" rx="30" fill="#fff" stroke="#5f6f75" stroke-width="1.5" stroke-dasharray="6 5"/><text x="736" y="217" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:20px" fill="#5f6f75">Internet</text>
<rect x="868" y="178" width="252" height="64" fill="#fff" stroke="#0c3542" stroke-width="1.5"/><text x="994" y="204" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:20px" fill="#0c3542">www.esiea.fr</text><text x="994" y="226" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-size:14px" fill="#5f6f75">149.62.158.57</text>
<rect x="200" y="40" width="174" height="60" fill="#e7eef0" stroke="#0c3542" stroke-width="1.5"/><text x="287" y="66" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:20px" fill="#0c3542">Serveur DHCP</text><text x="287" y="88" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-size:14px" fill="#5f6f75">de l'école</text>
<rect x="404" y="40" width="200" height="60" fill="#e7eef0" stroke="#f2a93b" stroke-width="4"/><text x="504" y="66" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:20px" fill="#0c3542">Résolveur DNS</text><text x="504" y="88" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-size:14px" fill="#5f6f75">10.61.0.53</text>
<rect x="656" y="40" width="464" height="60" fill="#e7eef0" stroke="#f2a93b" stroke-width="4"/><text x="888" y="66" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:20px" fill="#0c3542">Serveurs DNS</text><text x="888" y="88" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-size:14px" fill="#5f6f75">racine · .fr · esiea.fr (Cloudflare)</text>
<polyline points="496,100 496,178" fill="none" stroke="#b0700e" stroke-width="5" stroke-linejoin="round"/><polygon points="496,178 487,162 505,162" fill="#b0700e"/>
<polyline points="604,202 656,202" fill="none" stroke="#b0700e" stroke-width="5" stroke-linejoin="round"/><polygon points="656,202 640,193 640,211" fill="#b0700e"/>
<polyline points="728,178 728,100" fill="none" stroke="#b0700e" stroke-width="5" stroke-linejoin="round"/><polygon points="728,100 719,116 737,116" fill="#b0700e"/>
<text x="760" y="128" text-anchor="start" style="font-family:InterVar,sans-serif;font-size:16px;font-weight:600" fill="#b0700e">racine ? .fr ? esiea.fr ?</text>
<polyline points="744,100 744,178" fill="none" stroke="#0c3542" stroke-width="5" stroke-linejoin="round"/><polygon points="744,178 735,162 753,162" fill="#0c3542"/>
<polyline points="656,218 604,218" fill="none" stroke="#0c3542" stroke-width="5" stroke-linejoin="round"/><polygon points="604,218 620,209 620,227" fill="#0c3542"/>
<polyline points="512,178 512,100" fill="none" stroke="#0c3542" stroke-width="5" stroke-linejoin="round"/><polygon points="512,100 503,116 521,116" fill="#0c3542"/>
<text x="760" y="30" text-anchor="start" style="font-family:InterVar,sans-serif;font-size:16px;font-weight:600" fill="#0c3542">A 149.62.158.57</text>
<rect x="0" y="296" width="365" height="84" fill="#f2a93b"/><text x="12" y="320" style="font-family:Jost,sans-serif;font-weight:600;font-size:17px" fill="#0c3542">Racine « . »</text><text x="12" y="346" style="font-family:'JetBrains Mono',monospace;font-size:14px" fill="#0c3542">« demandez aux</text><text x="12" y="368" style="font-family:'JetBrains Mono',monospace;font-size:14px" fill="#0c3542">serveurs de .fr »</text><rect x="373" y="296" width="409" height="84" fill="#f2a93b"/><text x="385" y="320" style="font-family:Jost,sans-serif;font-weight:600;font-size:17px" fill="#0c3542">.fr (AFNIC)</text><text x="385" y="346" style="font-family:'JetBrains Mono',monospace;font-size:14px" fill="#0c3542">« demandez à</text><text x="385" y="368" style="font-family:'JetBrains Mono',monospace;font-size:14px" fill="#0c3542">ns.cloudflare.com »</text><rect x="790" y="296" width="321" height="84" fill="#f2a93b"/><text x="802" y="320" style="font-family:Jost,sans-serif;font-weight:600;font-size:17px" fill="#0c3542">esiea.fr</text><text x="802" y="346" style="font-family:'JetBrains Mono',monospace;font-size:14px" fill="#0c3542">www.esiea.fr</text><text x="802" y="368" style="font-family:'JetBrains Mono',monospace;font-size:14px" fill="#0c3542">A 149.62.158.57</text>
<text x="560" y="420" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:19px" fill="#0c3542">Le résolveur fait le tour à la place du portable, puis garde la réponse en cache (TTL).</text>
</svg>

<!--
Les serveurs interrogés ne répondent que « demandez plutôt à… » (itératif) ; le résolveur enchaîne (récursif). Le cache évite de refaire le tour : la plupart des requêtes s'arrêtent au résolveur. À montrer : dig +trace www.esiea.fr.
-->

---

## ./requete.sh 5/8 tcp

<svg viewBox="0 0 1120 440" width="1120" height="440" xmlns="http://www.w3.org/2000/svg">
<rect x="-6" y="24" width="618" height="232" fill="none" stroke="#d6dfe1" stroke-width="2" stroke-dasharray="4 4"/>
<text x="4" y="16" style="font-family:InterVar,sans-serif;font-size:14px" fill="#5f6f75">Réseau de l'école (adresses internes fictives)</text>
<line x1="170" y1="210" x2="222" y2="210" stroke="#d6dfe1" stroke-width="3"/>
<line x1="352" y1="210" x2="404" y2="210" stroke="#d6dfe1" stroke-width="3"/>
<line x1="604" y1="210" x2="656" y2="210" stroke="#d6dfe1" stroke-width="3"/>
<line x1="816" y1="210" x2="868" y2="210" stroke="#d6dfe1" stroke-width="3"/>
<line x1="287" y1="178" x2="287" y2="100" stroke="#d6dfe1" stroke-width="3"/>
<line x1="504" y1="178" x2="504" y2="100" stroke="#d6dfe1" stroke-width="3"/>
<line x1="736" y1="178" x2="736" y2="100" stroke="#d6dfe1" stroke-width="3"/>
<rect x="0" y="178" width="170" height="64" fill="#fff" stroke="#f2a93b" stroke-width="4"/><text x="85" y="204" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:20px" fill="#0c3542">Portable</text><text x="85" y="226" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-size:14px" fill="#5f6f75">10.60.14.27</text>
<rect x="222" y="178" width="130" height="64" fill="#fff" stroke="#0c3542" stroke-width="1.5"/><text x="287" y="204" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:20px" fill="#0c3542">Wi-Fi</text><text x="287" y="226" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-size:14px" fill="#5f6f75">point d'accès</text>
<rect x="404" y="178" width="200" height="64" fill="#0c3542" stroke="#f2a93b" stroke-width="4"/><text x="504" y="204" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:20px" fill="#f2a93b">Routeur pare-feu</text><text x="504" y="226" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-size:14px" fill="#f3f5f2">NAT · 10.60.0.1</text>
<rect x="656" y="178" width="160" height="64" rx="30" fill="#fff" stroke="#5f6f75" stroke-width="1.5" stroke-dasharray="6 5"/><text x="736" y="217" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:20px" fill="#5f6f75">Internet</text>
<rect x="868" y="178" width="252" height="64" fill="#fff" stroke="#f2a93b" stroke-width="4"/><text x="994" y="204" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:20px" fill="#0c3542">www.esiea.fr</text><text x="994" y="226" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-size:14px" fill="#5f6f75">149.62.158.57</text>
<rect x="200" y="40" width="174" height="60" fill="#e7eef0" stroke="#0c3542" stroke-width="1.5"/><text x="287" y="66" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:20px" fill="#0c3542">Serveur DHCP</text><text x="287" y="88" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-size:14px" fill="#5f6f75">de l'école</text>
<rect x="404" y="40" width="200" height="60" fill="#e7eef0" stroke="#0c3542" stroke-width="1.5"/><text x="504" y="66" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:20px" fill="#0c3542">Résolveur DNS</text><text x="504" y="88" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-size:14px" fill="#5f6f75">10.61.0.53</text>
<rect x="656" y="40" width="464" height="60" fill="#e7eef0" stroke="#0c3542" stroke-width="1.5"/><text x="888" y="66" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:20px" fill="#0c3542">Serveurs DNS</text><text x="888" y="88" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-size:14px" fill="#5f6f75">racine · .fr · esiea.fr (Cloudflare)</text>
<polyline points="170,202 222,202" fill="none" stroke="#b0700e" stroke-width="5" stroke-linejoin="round"/><polygon points="222,202 206,193 206,211" fill="#b0700e"/>
<polyline points="352,202 404,202" fill="none" stroke="#b0700e" stroke-width="5" stroke-linejoin="round"/><polygon points="404,202 388,193 388,211" fill="#b0700e"/>
<polyline points="604,202 656,202" fill="none" stroke="#b0700e" stroke-width="5" stroke-linejoin="round"/><polygon points="656,202 640,193 640,211" fill="#b0700e"/>
<polyline points="816,202 868,202" fill="none" stroke="#b0700e" stroke-width="5" stroke-linejoin="round"/><polygon points="868,202 852,193 852,211" fill="#b0700e"/>
<text x="742" y="166" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:16px;font-weight:600" fill="#b0700e">SYN</text>
<polyline points="868,218 816,218" fill="none" stroke="#0c3542" stroke-width="5" stroke-linejoin="round"/><polygon points="816,218 832,209 832,227" fill="#0c3542"/>
<polyline points="656,218 604,218" fill="none" stroke="#0c3542" stroke-width="5" stroke-linejoin="round"/><polygon points="604,218 620,209 620,227" fill="#0c3542"/>
<polyline points="404,218 352,218" fill="none" stroke="#0c3542" stroke-width="5" stroke-linejoin="round"/><polygon points="352,218 368,209 368,227" fill="#0c3542"/>
<polyline points="222,218 170,218" fill="none" stroke="#0c3542" stroke-width="5" stroke-linejoin="round"/><polygon points="170,218 186,209 186,227" fill="#0c3542"/>
<text x="742" y="270" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:16px;font-weight:600" fill="#0c3542">SYN-ACK</text>
<rect x="0" y="296" width="372" height="84" fill="#f2a93b"/><text x="12" y="320" style="font-family:Jost,sans-serif;font-weight:600;font-size:17px" fill="#0c3542">IP avant le NAT</text><text x="12" y="346" style="font-family:'JetBrains Mono',monospace;font-size:14px" fill="#0c3542">10.60.14.27:50412 →</text><text x="12" y="368" style="font-family:'JetBrains Mono',monospace;font-size:14px" fill="#0c3542">149.62.158.57:443</text><rect x="380" y="296" width="392" height="84" fill="#f2a93b"/><text x="392" y="320" style="font-family:Jost,sans-serif;font-weight:600;font-size:17px" fill="#0c3542">IP après le NAT</text><text x="392" y="346" style="font-family:'JetBrains Mono',monospace;font-size:14px" fill="#0c3542">203.0.113.10:61001 →</text><text x="392" y="368" style="font-family:'JetBrains Mono',monospace;font-size:14px" fill="#0c3542">149.62.158.57:443</text><rect x="780" y="296" width="332" height="84" fill="#e7eef0"/><text x="792" y="320" style="font-family:Jost,sans-serif;font-weight:600;font-size:17px" fill="#0c3542">TCP</text><text x="792" y="346" style="font-family:'JetBrains Mono',monospace;font-size:14px" fill="#0c3542">SYN, SYN-ACK, ACK</text><text x="792" y="368" style="font-family:'JetBrains Mono',monospace;font-size:14px" fill="#0c3542">connexion établie</text>
<text x="560" y="420" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:19px" fill="#0c3542">Le routeur remplace l'adresse privée par l'adresse publique de l'école (NAT), et note la correspondance.</text>
</svg>

<!--
Les adresses 10.x ne sont pas routées sur Internet : sans NAT, le serveur ne saurait pas répondre. 203.0.113.10 est une adresse de documentation, l'adresse publique réelle de l'école est différente. Au TP2, gw fait exactement ce NAT avec nftables (masquerade).
-->

---

## ./requete.sh 6/8 tls

<svg viewBox="0 0 1120 440" width="1120" height="440" xmlns="http://www.w3.org/2000/svg">
<rect x="-6" y="24" width="618" height="232" fill="none" stroke="#d6dfe1" stroke-width="2" stroke-dasharray="4 4"/>
<text x="4" y="16" style="font-family:InterVar,sans-serif;font-size:14px" fill="#5f6f75">Réseau de l'école (adresses internes fictives)</text>
<line x1="170" y1="210" x2="222" y2="210" stroke="#d6dfe1" stroke-width="3"/>
<line x1="352" y1="210" x2="404" y2="210" stroke="#d6dfe1" stroke-width="3"/>
<line x1="604" y1="210" x2="656" y2="210" stroke="#d6dfe1" stroke-width="3"/>
<line x1="816" y1="210" x2="868" y2="210" stroke="#d6dfe1" stroke-width="3"/>
<line x1="287" y1="178" x2="287" y2="100" stroke="#d6dfe1" stroke-width="3"/>
<line x1="504" y1="178" x2="504" y2="100" stroke="#d6dfe1" stroke-width="3"/>
<line x1="736" y1="178" x2="736" y2="100" stroke="#d6dfe1" stroke-width="3"/>
<rect x="0" y="178" width="170" height="64" fill="#fff" stroke="#f2a93b" stroke-width="4"/><text x="85" y="204" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:20px" fill="#0c3542">Portable</text><text x="85" y="226" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-size:14px" fill="#5f6f75">10.60.14.27</text>
<rect x="222" y="178" width="130" height="64" fill="#fff" stroke="#0c3542" stroke-width="1.5"/><text x="287" y="204" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:20px" fill="#0c3542">Wi-Fi</text><text x="287" y="226" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-size:14px" fill="#5f6f75">point d'accès</text>
<rect x="404" y="178" width="200" height="64" fill="#0c3542" stroke="#0c3542" stroke-width="1.5"/><text x="504" y="204" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:20px" fill="#f2a93b">Routeur pare-feu</text><text x="504" y="226" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-size:14px" fill="#f3f5f2">NAT · 10.60.0.1</text>
<rect x="656" y="178" width="160" height="64" rx="30" fill="#fff" stroke="#5f6f75" stroke-width="1.5" stroke-dasharray="6 5"/><text x="736" y="217" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:20px" fill="#5f6f75">Internet</text>
<rect x="868" y="178" width="252" height="64" fill="#fff" stroke="#f2a93b" stroke-width="4"/><text x="994" y="204" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:20px" fill="#0c3542">www.esiea.fr</text><text x="994" y="226" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-size:14px" fill="#5f6f75">149.62.158.57</text>
<rect x="200" y="40" width="174" height="60" fill="#e7eef0" stroke="#0c3542" stroke-width="1.5"/><text x="287" y="66" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:20px" fill="#0c3542">Serveur DHCP</text><text x="287" y="88" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-size:14px" fill="#5f6f75">de l'école</text>
<rect x="404" y="40" width="200" height="60" fill="#e7eef0" stroke="#0c3542" stroke-width="1.5"/><text x="504" y="66" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:20px" fill="#0c3542">Résolveur DNS</text><text x="504" y="88" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-size:14px" fill="#5f6f75">10.61.0.53</text>
<rect x="656" y="40" width="464" height="60" fill="#e7eef0" stroke="#0c3542" stroke-width="1.5"/><text x="888" y="66" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:20px" fill="#0c3542">Serveurs DNS</text><text x="888" y="88" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-size:14px" fill="#5f6f75">racine · .fr · esiea.fr (Cloudflare)</text>
<polyline points="170,202 222,202" fill="none" stroke="#b0700e" stroke-width="5" stroke-linejoin="round"/><polygon points="222,202 206,193 206,211" fill="#b0700e"/>
<polyline points="352,202 404,202" fill="none" stroke="#b0700e" stroke-width="5" stroke-linejoin="round"/><polygon points="404,202 388,193 388,211" fill="#b0700e"/>
<polyline points="604,202 656,202" fill="none" stroke="#b0700e" stroke-width="5" stroke-linejoin="round"/><polygon points="656,202 640,193 640,211" fill="#b0700e"/>
<polyline points="816,202 868,202" fill="none" stroke="#b0700e" stroke-width="5" stroke-linejoin="round"/><polygon points="868,202 852,193 852,211" fill="#b0700e"/>
<text x="742" y="166" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:16px;font-weight:600" fill="#b0700e">ClientHello (SNI)</text>
<polyline points="868,218 816,218" fill="none" stroke="#0c3542" stroke-width="5" stroke-linejoin="round"/><polygon points="816,218 832,209 832,227" fill="#0c3542"/>
<polyline points="656,218 604,218" fill="none" stroke="#0c3542" stroke-width="5" stroke-linejoin="round"/><polygon points="604,218 620,209 620,227" fill="#0c3542"/>
<polyline points="404,218 352,218" fill="none" stroke="#0c3542" stroke-width="5" stroke-linejoin="round"/><polygon points="352,218 368,209 368,227" fill="#0c3542"/>
<polyline points="222,218 170,218" fill="none" stroke="#0c3542" stroke-width="5" stroke-linejoin="round"/><polygon points="170,218 186,209 186,227" fill="#0c3542"/>
<text x="742" y="270" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:16px;font-weight:600" fill="#0c3542">certificat *.esiea.fr</text>
<rect x="0" y="296" width="208" height="84" fill="#e7eef0"/><text x="12" y="320" style="font-family:Jost,sans-serif;font-weight:600;font-size:17px" fill="#0c3542">TCP</text><text x="12" y="346" style="font-family:'JetBrains Mono',monospace;font-size:14px" fill="#0c3542">50412 → 443</text><text x="12" y="368" style="font-family:'JetBrains Mono',monospace;font-size:14px" fill="#0c3542"></text><rect x="216" y="296" width="483" height="84" fill="#f2a93b"/><text x="228" y="320" style="font-family:Jost,sans-serif;font-weight:600;font-size:17px" fill="#0c3542">TLS 1.3 · client</text><text x="228" y="346" style="font-family:'JetBrains Mono',monospace;font-size:14px" fill="#0c3542">ClientHello : versions,</text><text x="228" y="368" style="font-family:'JetBrains Mono',monospace;font-size:14px" fill="#0c3542">SNI www.esiea.fr en clair</text><rect x="707" y="296" width="405" height="84" fill="#f2a93b"/><text x="719" y="320" style="font-family:Jost,sans-serif;font-weight:600;font-size:17px" fill="#0c3542">TLS 1.3 · serveur</text><text x="719" y="346" style="font-family:'JetBrains Mono',monospace;font-size:14px" fill="#0c3542">certificat *.esiea.fr</text><text x="719" y="368" style="font-family:'JetBrains Mono',monospace;font-size:14px" fill="#0c3542">signé par Sectigo</text>
<text x="560" y="420" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:19px" fill="#0c3542">Le navigateur vérifie le certificat : bon nom, encore valable, signé par une autorité reconnue.</text>
</svg>

<!--
Relevé le 30/11/2026 : TLS 1.3, certificat générique *.esiea.fr émis par Sectigo, valable jusqu'au 21/01/2027. Le SNI (le nom demandé) reste lisible par le réseau ; en TLS 1.3 le certificat, lui, est chiffré. Les deux côtés dérivent ensuite des clés de session.
-->

---

## ./requete.sh 7/8 http

<svg viewBox="0 0 1120 440" width="1120" height="440" xmlns="http://www.w3.org/2000/svg">
<rect x="-6" y="24" width="618" height="232" fill="none" stroke="#d6dfe1" stroke-width="2" stroke-dasharray="4 4"/>
<text x="4" y="16" style="font-family:InterVar,sans-serif;font-size:14px" fill="#5f6f75">Réseau de l'école (adresses internes fictives)</text>
<line x1="170" y1="210" x2="222" y2="210" stroke="#d6dfe1" stroke-width="3"/>
<line x1="352" y1="210" x2="404" y2="210" stroke="#d6dfe1" stroke-width="3"/>
<line x1="604" y1="210" x2="656" y2="210" stroke="#d6dfe1" stroke-width="3"/>
<line x1="816" y1="210" x2="868" y2="210" stroke="#d6dfe1" stroke-width="3"/>
<line x1="287" y1="178" x2="287" y2="100" stroke="#d6dfe1" stroke-width="3"/>
<line x1="504" y1="178" x2="504" y2="100" stroke="#d6dfe1" stroke-width="3"/>
<line x1="736" y1="178" x2="736" y2="100" stroke="#d6dfe1" stroke-width="3"/>
<rect x="0" y="178" width="170" height="64" fill="#fff" stroke="#f2a93b" stroke-width="4"/><text x="85" y="204" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:20px" fill="#0c3542">Portable</text><text x="85" y="226" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-size:14px" fill="#5f6f75">10.60.14.27</text>
<rect x="222" y="178" width="130" height="64" fill="#fff" stroke="#0c3542" stroke-width="1.5"/><text x="287" y="204" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:20px" fill="#0c3542">Wi-Fi</text><text x="287" y="226" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-size:14px" fill="#5f6f75">point d'accès</text>
<rect x="404" y="178" width="200" height="64" fill="#0c3542" stroke="#0c3542" stroke-width="1.5"/><text x="504" y="204" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:20px" fill="#f2a93b">Routeur pare-feu</text><text x="504" y="226" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-size:14px" fill="#f3f5f2">NAT · 10.60.0.1</text>
<rect x="656" y="178" width="160" height="64" rx="30" fill="#fff" stroke="#5f6f75" stroke-width="1.5" stroke-dasharray="6 5"/><text x="736" y="217" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:20px" fill="#5f6f75">Internet</text>
<rect x="868" y="178" width="252" height="64" fill="#fff" stroke="#f2a93b" stroke-width="4"/><text x="994" y="204" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:20px" fill="#0c3542">www.esiea.fr</text><text x="994" y="226" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-size:14px" fill="#5f6f75">149.62.158.57</text>
<rect x="200" y="40" width="174" height="60" fill="#e7eef0" stroke="#0c3542" stroke-width="1.5"/><text x="287" y="66" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:20px" fill="#0c3542">Serveur DHCP</text><text x="287" y="88" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-size:14px" fill="#5f6f75">de l'école</text>
<rect x="404" y="40" width="200" height="60" fill="#e7eef0" stroke="#0c3542" stroke-width="1.5"/><text x="504" y="66" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:20px" fill="#0c3542">Résolveur DNS</text><text x="504" y="88" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-size:14px" fill="#5f6f75">10.61.0.53</text>
<rect x="656" y="40" width="464" height="60" fill="#e7eef0" stroke="#0c3542" stroke-width="1.5"/><text x="888" y="66" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:20px" fill="#0c3542">Serveurs DNS</text><text x="888" y="88" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-size:14px" fill="#5f6f75">racine · .fr · esiea.fr (Cloudflare)</text>
<polyline points="170,202 222,202" fill="none" stroke="#b0700e" stroke-width="5" stroke-linejoin="round"/><polygon points="222,202 206,193 206,211" fill="#b0700e"/>
<polyline points="352,202 404,202" fill="none" stroke="#b0700e" stroke-width="5" stroke-linejoin="round"/><polygon points="404,202 388,193 388,211" fill="#b0700e"/>
<polyline points="604,202 656,202" fill="none" stroke="#b0700e" stroke-width="5" stroke-linejoin="round"/><polygon points="656,202 640,193 640,211" fill="#b0700e"/>
<polyline points="816,202 868,202" fill="none" stroke="#b0700e" stroke-width="5" stroke-linejoin="round"/><polygon points="868,202 852,193 852,211" fill="#b0700e"/>
<text x="742" y="166" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:16px;font-weight:600" fill="#b0700e">GET / (chiffré)</text>
<polyline points="868,218 816,218" fill="none" stroke="#0c3542" stroke-width="5" stroke-linejoin="round"/><polygon points="816,218 832,209 832,227" fill="#0c3542"/>
<polyline points="656,218 604,218" fill="none" stroke="#0c3542" stroke-width="5" stroke-linejoin="round"/><polygon points="604,218 620,209 620,227" fill="#0c3542"/>
<polyline points="404,218 352,218" fill="none" stroke="#0c3542" stroke-width="5" stroke-linejoin="round"/><polygon points="352,218 368,209 368,227" fill="#0c3542"/>
<polyline points="222,218 170,218" fill="none" stroke="#0c3542" stroke-width="5" stroke-linejoin="round"/><polygon points="170,218 186,209 186,227" fill="#0c3542"/>
<text x="742" y="270" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:16px;font-weight:600" fill="#0c3542">200 OK + HTML</text>
<rect x="0" y="296" width="212" height="84" fill="#e7eef0"/><text x="12" y="320" style="font-family:Jost,sans-serif;font-weight:600;font-size:17px" fill="#0c3542">TCP</text><text x="12" y="346" style="font-family:'JetBrains Mono',monospace;font-size:14px" fill="#0c3542">50412 → 443</text><text x="12" y="368" style="font-family:'JetBrains Mono',monospace;font-size:14px" fill="#0c3542"></text><rect x="220" y="296" width="332" height="84" fill="#fdf1dd"/><text x="232" y="320" style="font-family:Jost,sans-serif;font-weight:600;font-size:17px" fill="#0c3542">TLS</text><text x="232" y="346" style="font-family:'JetBrains Mono',monospace;font-size:14px" fill="#0c3542">tunnel chiffré</text><text x="232" y="368" style="font-family:'JetBrains Mono',monospace;font-size:14px" fill="#0c3542">(clés de session)</text><rect x="560" y="296" width="552" height="84" fill="#f2a93b"/><text x="572" y="320" style="font-family:Jost,sans-serif;font-weight:600;font-size:17px" fill="#0c3542">HTTP</text><text x="572" y="346" style="font-family:'JetBrains Mono',monospace;font-size:14px" fill="#0c3542">GET / · Host: www.esiea.fr</text><text x="572" y="368" style="font-family:'JetBrains Mono',monospace;font-size:14px" fill="#0c3542">← 200 OK, text/html (Apache)</text>
<text x="560" y="420" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:19px" fill="#0c3542">Puis des dizaines d'autres requêtes : styles, images, polices… parfois vers d'autres domaines.</text>
</svg>

<!--
Chaque autre domaine (polices, statistiques, vidéos) relance DNS, TCP et TLS. Les outils de développement du navigateur (F12, onglet Réseau) les montrent toutes : à faire montrer par un étudiant. L'en-tête Host permet à un même serveur d'héberger plusieurs sites.
-->

---

## ./requete.sh 8/8 retour

<svg viewBox="0 0 1120 440" width="1120" height="440" xmlns="http://www.w3.org/2000/svg">
<rect x="-6" y="24" width="618" height="232" fill="none" stroke="#d6dfe1" stroke-width="2" stroke-dasharray="4 4"/>
<text x="4" y="16" style="font-family:InterVar,sans-serif;font-size:14px" fill="#5f6f75">Réseau de l'école (adresses internes fictives)</text>
<line x1="170" y1="210" x2="222" y2="210" stroke="#d6dfe1" stroke-width="3"/>
<line x1="352" y1="210" x2="404" y2="210" stroke="#d6dfe1" stroke-width="3"/>
<line x1="604" y1="210" x2="656" y2="210" stroke="#d6dfe1" stroke-width="3"/>
<line x1="816" y1="210" x2="868" y2="210" stroke="#d6dfe1" stroke-width="3"/>
<line x1="287" y1="178" x2="287" y2="100" stroke="#d6dfe1" stroke-width="3"/>
<line x1="504" y1="178" x2="504" y2="100" stroke="#d6dfe1" stroke-width="3"/>
<line x1="736" y1="178" x2="736" y2="100" stroke="#d6dfe1" stroke-width="3"/>
<rect x="0" y="178" width="170" height="64" fill="#fff" stroke="#f2a93b" stroke-width="4"/><text x="85" y="204" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:20px" fill="#0c3542">Portable</text><text x="85" y="226" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-size:14px" fill="#5f6f75">10.60.14.27</text>
<rect x="222" y="178" width="130" height="64" fill="#fff" stroke="#0c3542" stroke-width="1.5"/><text x="287" y="204" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:20px" fill="#0c3542">Wi-Fi</text><text x="287" y="226" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-size:14px" fill="#5f6f75">point d'accès</text>
<rect x="404" y="178" width="200" height="64" fill="#0c3542" stroke="#f2a93b" stroke-width="4"/><text x="504" y="204" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:20px" fill="#f2a93b">Routeur pare-feu</text><text x="504" y="226" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-size:14px" fill="#f3f5f2">NAT · 10.60.0.1</text>
<rect x="656" y="178" width="160" height="64" rx="30" fill="#fff" stroke="#5f6f75" stroke-width="1.5" stroke-dasharray="6 5"/><text x="736" y="217" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:20px" fill="#5f6f75">Internet</text>
<rect x="868" y="178" width="252" height="64" fill="#fff" stroke="#0c3542" stroke-width="1.5"/><text x="994" y="204" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:20px" fill="#0c3542">www.esiea.fr</text><text x="994" y="226" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-size:14px" fill="#5f6f75">149.62.158.57</text>
<rect x="200" y="40" width="174" height="60" fill="#e7eef0" stroke="#0c3542" stroke-width="1.5"/><text x="287" y="66" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:20px" fill="#0c3542">Serveur DHCP</text><text x="287" y="88" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-size:14px" fill="#5f6f75">de l'école</text>
<rect x="404" y="40" width="200" height="60" fill="#e7eef0" stroke="#0c3542" stroke-width="1.5"/><text x="504" y="66" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:20px" fill="#0c3542">Résolveur DNS</text><text x="504" y="88" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-size:14px" fill="#5f6f75">10.61.0.53</text>
<rect x="656" y="40" width="464" height="60" fill="#e7eef0" stroke="#0c3542" stroke-width="1.5"/><text x="888" y="66" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:20px" fill="#0c3542">Serveurs DNS</text><text x="888" y="88" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-size:14px" fill="#5f6f75">racine · .fr · esiea.fr (Cloudflare)</text>
<polyline points="868,218 816,218" fill="none" stroke="#0c3542" stroke-width="5" stroke-linejoin="round"/><polygon points="816,218 832,209 832,227" fill="#0c3542"/>
<polyline points="656,218 604,218" fill="none" stroke="#0c3542" stroke-width="5" stroke-linejoin="round"/><polygon points="604,218 620,209 620,227" fill="#0c3542"/>
<polyline points="404,218 352,218" fill="none" stroke="#0c3542" stroke-width="5" stroke-linejoin="round"/><polygon points="352,218 368,209 368,227" fill="#0c3542"/>
<polyline points="222,218 170,218" fill="none" stroke="#0c3542" stroke-width="5" stroke-linejoin="round"/><polygon points="170,218 186,209 186,227" fill="#0c3542"/>
<text x="742" y="270" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:16px;font-weight:600" fill="#0c3542">réponse</text>
<rect x="0" y="296" width="272" height="84" fill="#f2a93b"/><text x="12" y="320" style="font-family:Jost,sans-serif;font-weight:600;font-size:17px" fill="#0c3542">IP à l'arrivée</text><text x="12" y="346" style="font-family:'JetBrains Mono',monospace;font-size:14px" fill="#0c3542">149.62.158.57:443 →</text><text x="12" y="368" style="font-family:'JetBrains Mono',monospace;font-size:14px" fill="#0c3542">203.0.113.10:61001</text><rect x="280" y="296" width="272" height="84" fill="#f2a93b"/><text x="292" y="320" style="font-family:Jost,sans-serif;font-weight:600;font-size:17px" fill="#0c3542">Table NAT (conntrack)</text><text x="292" y="346" style="font-family:'JetBrains Mono',monospace;font-size:14px" fill="#0c3542">203.0.113.10:61001</text><text x="292" y="368" style="font-family:'JetBrains Mono',monospace;font-size:14px" fill="#0c3542">= 10.60.14.27:50412</text><rect x="560" y="296" width="272" height="84" fill="#f2a93b"/><text x="572" y="320" style="font-family:Jost,sans-serif;font-weight:600;font-size:17px" fill="#0c3542">IP livrée</text><text x="572" y="346" style="font-family:'JetBrains Mono',monospace;font-size:14px" fill="#0c3542">149.62.158.57:443 →</text><text x="572" y="368" style="font-family:'JetBrains Mono',monospace;font-size:14px" fill="#0c3542">10.60.14.27:50412</text><rect x="840" y="296" width="272" height="84" fill="#0c3542"/><text x="852" y="320" style="font-family:Jost,sans-serif;font-weight:600;font-size:17px" fill="#f2a93b">Ethernet</text><text x="852" y="346" style="font-family:'JetBrains Mono',monospace;font-size:14px" fill="#f3f5f2">→ 3c:22:fb:7a:10:4e</text><text x="852" y="368" style="font-family:'JetBrains Mono',monospace;font-size:14px" fill="#f3f5f2">(le portable)</text>
<text x="560" y="420" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:19px" fill="#0c3542">Grâce à sa table de suivi de connexions, le routeur sait à qui rendre la réponse.</text>
</svg>

<!--
C'est aussi ce suivi de connexions qui permet à un pare-feu de n'autoriser que les réponses aux connexions sortantes (ct state established,related accept). Sous Linux : conntrack -L (paquet conntrack). Transition vers la diapo suivante : au TP2, ce routeur, c'est vous.
-->

---

## cat recapitulatif.txt

| Étape | Couche | Protocole | Pour l'observer sous Linux |
|---|---|---|---|
| 1 | 7 (sur UDP) | DHCP | `networkctl status`, `journalctl -u systemd-networkd` |
| 2 | 2 ↔ 3 | ARP | `ip neigh` |
| 3-4 | 7 (sur UDP) | DNS | `dig +trace`, `resolvectl query` |
| 5 | 3 et 4 | IP, TCP, NAT | `ss -tn`, `tcpdump`, `conntrack -L` |
| 6 | 5-6 | TLS | `curl -v`, `openssl s_client` |
| 7 | 7 | HTTP | `curl -I`, outils du navigateur (F12) |

<!--
Huit étapes, une demi-seconde en tout. Chaque ligne est un endroit où ça peut casser, donc une commande à connaître.
-->

---

<!-- _class: sombre -->

<div class="punch">

Au TP2, le routeur, le NAT et le pare-feu de cette animation,
**c'est vous qui les construisez.**

</div>

<!-- fin-animation -->

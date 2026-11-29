---
title: "TP 3 — pfSense en entreprise · Corrigé"
sous-titre: "Corrigé formateur"
numerotation: false
---

::: attention
Document formateur : ne pas distribuer. Les **kits de rattrapage** se donnent au point de synchronisation suivant aux étudiants bloqués.
:::

# Préparation

- **Point de reprise** : les quatre VM à l'état J5 (fin du TP2), à distribuer au retour des vacances.
- **Paquet WireGuard** de pfSense : vérifier sa disponibilité sur la version de pfSense retenue et tester le tunnel de bout en bout dans VirtualBox (redirection UDP comprise).
- **Proxy** : installé sur `srv` (Squid sous Ubuntu) plutôt qu'en paquet pfSense, dont la pérennité est incertaine. Si le paquet Squid de pfSense est disponible et souhaité, la phase 1.3 s'adapte (proxy sur `10.10.10.1:3128`, sans règle LAN → DMZ).
- **Préparation faite au C10** (fin du TP2) : paquet WireGuard sur pfSense, client WireGuard sur les postes (droits administrateur), redirections VirtualBox TCP 8080 et UDP 51820. Le **C15** sert de débordement si le TP3 n'est pas terminé au C12.
- Vérifier sur l'image Ubuntu que `/etc/squid/squid.conf` inclut bien `/etc/squid/conf.d/*.conf` **avant** la règle finale `http_access deny all`.

# Phase 1 — Publier et filtrer

## Corrigé

```bash
# srv : site vitrine
sudo apt install nginx
echo '<h1>PME — site vitrine</h1>' | sudo tee /var/www/html/index.html
```

| Où | Réglage |
|---|---|
| VirtualBox, `pfsense`, carte 1 NAT | Redirection TCP, hôte `127.0.0.1:8080` → invité `8080` (faite au C10) |
| *Firewall › NAT › Port Forward* | Interface WAN, TCP, destination « WAN address » port `8080`, redirection `10.10.20.20:80`, « Add associated filter rule » |
| *Interfaces › WAN* | « Block private networks and loopback addresses » décoché |

```text
# srv : /etc/squid/conf.d/pme.conf
acl reseau_lan src 10.10.10.0/24
acl sites_bloques dstdomain .example.org
http_access deny sites_bloques
http_access allow reseau_lan
```

```bash
sudo apt install squid
sudo squid -k parse && sudo systemctl reload squid
```

| Interface | Ordre | Action | Source | Destination | Port |
|---|---|---|---|---|---|
| LAN | 1 | pass | LAN net | `10.10.20.20` | TCP 3128 |
| LAN | 2 | pass | LAN net | LAN address | TCP/UDP 53 |
| LAN | 3 | pass | LAN net | any | ICMP echo request |
| LAN | 4 | block (journal) | any | any | any |

```bash
# client : dans le shell (pour aller plus loin : /etc/profile.d/proxy.sh, avec no_proxy)
export https_proxy=http://10.10.20.20:3128 http_proxy=http://10.10.20.20:3128
```

```text
# pour aller plus loin — client : /etc/apt/apt.conf.d/95proxy
Acquire::http::Proxy "http://10.10.20.20:3128";
Acquire::https::Proxy "http://10.10.20.20:3128";
```

## Réponses attendues

- **Réseaux privés sur le WAN** : dans ce labo, le trafic redirigé par VirtualBox arrive sur le WAN avec l'adresse source `10.0.2.2`, une adresse privée ; la case le bloquerait. En production, le WAN est relié à Internet, où aucune adresse privée ne doit apparaître en source : un tel paquet est usurpé, on le bloque.
- **Site compromis** : depuis `srv`, l'attaquant ne peut pas atteindre le LAN (DMZ → LAN refusé par pfSense), ne sort qu'en web. Il peut joindre les autres machines **de la DMZ** sans passer par pfSense, dont le bastion : celui-ci tient parce que ses propres règles nftables n'acceptent SSH que depuis l'administration (et le VPN). Hébergé sur le LAN, le site compromis aurait donné un accès direct aux postes internes. C'est la raison d'être d'une DMZ.
- **HTTPS sans interception** : le proxy voit la méthode `CONNECT`, le **nom de domaine** et le port, le volume et la durée ; ni l'URL complète, ni le contenu. Pour voir les URL, il faut déchiffrer (interception TLS) : déployer une autorité de certification sur tous les postes, casser la vérification de bout en bout, gérer les exceptions (banque, santé), informer les salariés (charte informatique, consultation du CSE), respecter le RGPD et le secret des correspondances.
- **Proxy en DMZ** : il reçoit des réponses d'Internet et analyse du contenu venu de l'extérieur ; compromis, il ne doit pas se trouver au milieu des postes. Le LAN n'y accède que sur un port précis.
- **Pour aller plus loin** : `sudo awk '{print $7}' /var/log/squid/access.log | sort | uniq -c | sort -rn | head -5` ; refus : `grep -c TCP_DENIED`.

## Pièges fréquents

- Règle de filtrage associée non créée lors de la redirection : la redirection existe mais le WAN bloque.
- Redirection VirtualBox sur l'adresse de l'hôte `0.0.0.0` au lieu de `127.0.0.1` : le site est exposé sur le réseau de l'école.
- Règles Squid ajoutées **après** `http_access deny all` (fichier inclus au mauvais endroit, ou ajouts en fin de `squid.conf`) : tout est refusé.
- États pfSense non réinitialisés : le `client` continue de sortir en direct sur une connexion existante et le test semble raté.
- Variables `export` perdues à la déconnexion : normal, elles ne valent que pour la session (le rendre permanent est en « pour aller plus loin »).

## Kit de rattrapage

La configuration nginx et `pme.conf` ci-dessus, et le tableau de règles LAN.

# Phase 2 — Accès distant avec WireGuard

## Corrigé

| Où | Réglage |
|---|---|
| *VPN › WireGuard › Tunnels* | `tun_wg0`, port `51820`, clés générées, adresse `10.10.99.1/24` |
| *VPN › WireGuard › Peers* | tunnel `tun_wg0`, clé publique du poste, *Allowed IPs* `10.10.99.2/32` |
| VirtualBox, `pfsense`, carte 1 NAT | Redirection **UDP**, hôte `127.0.0.1:51820` → invité `51820` (faite au C10) |
| *Firewall › Rules › WAN* | pass UDP, destination « WAN address », port `51820` |
| *Interfaces › Assignments* | `tun_wg0` affectée, activée, nommée `VPN` |
| *Firewall › Rules › VPN* | pass `10.10.99.0/24` → `10.10.20.10` TCP 22 ; block (journal) any → any |

```ini
# Poste : tunnel WireGuard
[Interface]
PrivateKey = <clé privée du poste>
Address = 10.10.99.2/24

[Peer]
PublicKey = <clé publique de pfSense>
Endpoint = 127.0.0.1:51820
AllowedIPs = 10.10.20.10/32
PersistentKeepalive = 25
```

```text
# gw : ajout dans la chaîne input de /etc/nftables.conf (variable DMZ = interface DMZ de gw)
iifname $DMZ ip saddr 10.10.99.0/24 tcp dport 22 accept
```

## Réponses attendues

- **Pourquoi pas SSH sur le WAN** : un port SSH public est scanné et attaqué en permanence (souvenez-vous des 312 tentatives du TP1), et toute faille d'OpenSSH devient exploitable depuis Internet. WireGuard ne répond **qu'aux paquets authentifiés par une clé connue** : le port paraît fermé pour les autres, et on ajoute une barrière avant le bastion.
- **Double restriction** : `AllowedIPs` sur le poste est une configuration de **l'utilisateur** : il peut la modifier. La règle sur l'interface `VPN` de pfSense est sous le contrôle de l'entreprise : c'est elle qui protège. On garde aussi la première, qui évite d'envoyer par erreur tout son trafic dans le tunnel, et la règle nftables de `gw`, troisième couche.
- **Portable volé** : supprimer le pair dans pfSense (effet immédiat, quelques secondes), puis retirer la clé SSH de l'administrateur des `authorized_keys` (ou révoquer son certificat SSH si vous avez fait le bonus du TP1). Les deux secrets sont sur le portable : il faut révoquer les deux.
- **`config.xml`** : en plus du reste, la **clé privée WireGuard** de pfSense : qui la détient peut se faire passer pour le serveur VPN.

## Pièges fréquents

- Redirection VirtualBox en **TCP** au lieu d'UDP : aucune poignée de main.
- Interface du tunnel non affectée : impossible de lui attacher des règles, tout est bloqué.
- `gw` répond mais par sa route par défaut : sans le passage par pfSense, la réponse ne revient pas. Ici la route par défaut de `gw` est bien pfSense : vérifier `ip route` en cas de doute.
- Règle nftables ajoutée sur `gw` sans filet de sécurité, avec une faute : bastion injoignable, passer par la console.
- Clé privée du poste collée dans pfSense au lieu de la clé publique.

## Kit de rattrapage

Le tableau de réglages pfSense, la configuration du poste et la ligne nftables ci-dessus.

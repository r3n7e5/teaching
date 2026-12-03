---
title: "TP 2 — Réseau et filtrage · Corrigé"
sous-titre: "Corrigé formateur"
version: "1.0"
numerotation: false
---

::: attention
Document formateur : ne pas distribuer. Les **kits de rattrapage** se donnent au point de synchronisation suivant aux étudiants bloqués.
:::

# Préparation

- **ISO pfSense CE** à fournir sur clé ou partage : vérifier avant le module le mode de distribution actuel de Netgate (installateur en ligne pour les versions récentes) et la version retenue. Tester l'installation complète dans VirtualBox.
- Noms d'interface VirtualBox (cartes Intel PRO/1000) : `enp0s3`, `enp0s8`, `enp0s9`, `enp0s10` sous Ubuntu ; `em0`, `em1`, `em2` sous pfSense. Vérifier sur les images.
- Mémoire : 4 VM allumées en phases 3-4 (`pfsense`, `gw`, `srv`, `client`), 1 Go chacune ; `srv` peut rester éteint en phases 1-2.
- pfSense a **quatre cartes** (WAN, LAN, DMZ, SERVEURS) : le maximum proposé par l'interface de VirtualBox.
- Le **point de reprise** de fin de TP2 correspond au jalon J5 (fin de la phase 4) : **quatre VM**, pfSense compris.

# Phase 1 — Réseau et routage

## Corrigé

```yaml
# gw : /etc/netplan/60-lan.yaml (droits 600)
network:
  version: 2
  ethernets:
    enp0s9:
      addresses: [10.42.10.1/24]
```

```yaml
# client : remplace le fichier existant de /etc/netplan/
network:
  version: 2
  ethernets:
    enp0s3:
      addresses: [10.42.10.30/24]
      routes:
        - to: default
          via: 10.42.10.1
      nameservers:
        addresses: [9.9.9.9]
```

```bash
sudo netplan try                       # annule seul sans confirmation
echo 'net.ipv4.ip_forward = 1' | sudo tee /etc/sysctl.d/90-routage.conf
sudo sysctl --system
```

```text
# ~/.ssh/config sur le poste
Host client
    HostName 10.42.10.30
    User valtorine          # ou alice si créée sur client
    ProxyJump gw
```

## Réponses attendues

- **Interfaces** : carte 1 NAT = `enp0s3` (adresse `10.0.2.15`, route par défaut via `10.0.2.2`), carte 2 host-only = `enp0s8`.
- **Services en écoute** : `sshd` sur toutes les adresses ; `systemd-resolved` sur `127.0.0.53` (local seulement).
- **Sans NAT** : le paquet sort bien par l'interface NAT, mais avec l'adresse source `10.42.10.30`. Personne à l'extérieur ne sait router vers `10.42.10.0/24` (adresse privée, et le moteur NAT de VirtualBox ne connaît que `10.0.2.15`) : la réponse ne peut pas revenir. Il faut **réécrire l'adresse source** en sortie.

## Pièges fréquents

- Carte VirtualBox ajoutée sans réseau interne nommé identiquement (`lan` / `Lan`) : les deux machines ne se voient pas.
- `netplan apply` à distance avec une erreur : session coupée. `netplan try` annule seul.
- Ancienne configuration netplan laissée sur `client` : deux routes par défaut, ou DHCP qui échoue en boucle.
- Routage activé par `sysctl -w` seulement : perdu au redémarrage.

## Kit de rattrapage

Les deux fichiers netplan, le fichier `sysctl.d` et le bloc `~/.ssh/config`.

# Phase 2 — Reprendre le pare-feu du prestataire

Fichier distribué : `modules/linux1/assets/tp-02/nftables-prestataire.conf` (dans l'archive étudiant : `tp/fichiers/tp-02/`). Syntaxe valide (`nft -c` le passe) : tous les défauts sont **de sens**, pas de syntaxe. Il « marche » : le client sort sur Internet, SSH vers `gw` fonctionne.

## Les défauts

| # | Ligne en cause | Conséquence | Le test qui le prouve | Correction |
|-|----------|------------------------|----------------|------------|
| 1 | `table ip filtre` | famille `ip` = IPv4 seulement : **IPv6 n'est filtré nulle part**, ni vers `gw` ni à travers | `ping -6` (ou `ssh -6`) vers l'adresse `fe80::` de `gw` depuis `client` : répond | `table inet filtre` |
| 2 | `input` sans `ct state established,related accept` | les **réponses** aux connexions de `gw` lui-même sont jetées : `apt update`, résolution DNS de `gw` échouent (le « à regarder un jour » de l'en-tête). SSH entrant marche quand même, car chaque paquet vise le port 22 | `sudo apt update` sur `gw` : bloqué | `ct state established,related accept` en tête de `input` (et de `forward`) |
| 3 | `iifname $LAN accept` en tête de `input` | tout le LAN atteint **tous les services** de `gw` ; la règle masque toutes celles du dessous pour le LAN | `nc -vz 10.42.10.1 22` depuis `client` : accepté | supprimer : le LAN n'a rien à demander à `gw` (sauf, au choix, le ping) |
| 4 | `tcp dport 22 accept` sans interface | SSH ouvert depuis **toutes** les cartes : LAN, et WAN dès qu'une redirection de port existe | même test que 3 ; lecture de la règle | `iifname $ADMIN tcp dport 22 accept` |
| 5 | `forward` en `policy accept` | **tout le transit passe**, dans tous les sens et sur tous les ports ; les deux règles d'acceptation sont décoratives | `nc -vz -w 3 9.9.9.9 22` depuis `client` : accepté ; `ping 192.168.56.1` : le LAN atteint le réseau d'administration | `policy drop`, `established,related` en tête, puis les seuls flux de la politique |
| 6 | aucune règle `log` | les refus de `input` sont **silencieux** : impossible de diagnostiquer ou de détecter une tentative | `journalctl -k` : rien | `log prefix "nft-…-refus: "` en fin de `input` et de `forward` |
| 7 | `masquerade` sans `oifname $WAN` ni `ip saddr` | **tout** ce qui sort, par n'importe quelle carte, est traduit, y compris vers le réseau d'administration : les journaux ne voient plus l'adresse réelle des postes | `tcpdump -ni enp0s8 icmp` sur `gw` pendant le ping vers `192.168.56.1` : source `192.168.56.10` au lieu de `10.42.10.30` | `oifname $WAN ip saddr $NET_LAN masquerade` |
| 8 | pas de `flush ruleset` en tête | recharger le fichier **ajoute** les règles une seconde fois au lieu de les remplacer : doublons, et des corrections qui ne prennent pas effet | `nft -f` deux fois, puis `nft list ruleset` : chaque règle apparaît **deux fois** (le test de 2.4 compte `2` règles SSH) | `flush ruleset` en première ligne |

Défauts secondaires, à valoriser s'ils sont trouvés : DNS en TCP absent (les grosses réponses échouent), pas de `ct state invalid drop`, commentaires faux (« Sécurisé : tout est bloqué par défaut »), noms d'interface non vérifiés.

Attendu au jalon : **au moins 6** des 8, chacun prouvé par un test.

## Le fichier corrigé

```bash
#!/usr/sbin/nft -f
# /etc/nftables.conf — gw, passerelle LAN
flush ruleset

define WAN     = "enp0s3"
define ADMIN   = "enp0s8"
define LAN     = "enp0s9"
define NET_LAN = 10.42.10.0/24

table inet filtre {
    chain input {
        type filter hook input priority filter; policy drop;
        ct state established,related accept
        ct state invalid drop
        iif "lo" accept
        iifname $ADMIN tcp dport 22 accept
        icmp type echo-request accept
        log prefix "nft-input-refus: " level info
    }

    chain forward {
        type filter hook forward priority filter; policy drop;
        ct state established,related accept
        ct state invalid drop
        iifname $LAN oifname $WAN ip saddr $NET_LAN tcp dport { 80, 443 } accept
        iifname $LAN oifname $WAN ip saddr $NET_LAN meta l4proto { tcp, udp } th dport 53 accept
        iifname $LAN oifname $WAN ip saddr $NET_LAN icmp type echo-request accept
        log prefix "nft-forward-refus: " level info
    }

    chain output {
        type filter hook output priority filter; policy accept;
    }
}

table ip nat {
    chain postrouting {
        type nat hook postrouting priority srcnat; policy accept;
        oifname $WAN ip saddr $NET_LAN masquerade
    }
}
```

Avec une table `inet` et `input` en `drop`, **tout IPv6 est refusé**, découverte des voisins comprise : c'est conforme à la politique (IPv6 n'est pas utilisé dans le labo). Ouvrir IPv6 proprement (ICMPv6 nécessaire, mêmes flux) est une piste « pour aller plus loin ».

```bash
sudo systemd-run --on-active=3min /usr/sbin/nft flush ruleset
sudo nft -c -f /etc/nftables.conf && sudo nft -f /etc/nftables.conf
sudo systemctl stop run-<…>.timer             # une fois la session vérifiée
sudo systemctl enable --now nftables
sudo journalctl -k -g nft-forward-refus
```

Résultats attendus des tests de 2.4 après correction : SSH vers Internet refusé (délai dépassé), SSH vers `gw` depuis le LAN refusé, ping vers `192.168.56.1` refusé, `ping -6` vers `gw` refusé, `apt update` fonctionne, refus présents dans `journalctl -k`, un seul exemplaire de chaque règle après deux chargements.

## Réponses attendues

- **« Sécurisé : tout est bloqué par défaut »** : vrai pour `input` en IPv4 seulement, et encore, la règle 3 l'annule pour tout le LAN. Faux pour `forward` (`accept`) et pour IPv6 (rien). Leçon : un commentaire n'est pas une preuve, ni dans un fichier généré, ni dans un fichier écrit par un humain.
- **IPv6** : une table de famille `ip` ne voit que l'IPv4. Tout l'IPv6 passe : `gw` et tout ce qui est routé sont joignables en IPv6 sans aucun filtrage. Défaut classique, et invisible si on ne teste qu'en IPv4.
- **`established,related` en premier** : l'immense majorité des paquets appartient à une connexion déjà acceptée ; on les accepte tout de suite (performance) et, surtout, sans cette règle les **réponses** sont bloquées par la politique `drop`. C'est exactement le symptôme du fichier d'origine : `apt update` impossible sur `gw`.
- **`masquerade`** : remplace l'adresse source par celle de l'interface de sortie, en suivant ses changements (adresse obtenue par DHCP, comme ici). `snat to <adresse>` fixe une adresse : plus efficace quand elle est statique. Sans `oifname`, on traduit aussi ce qui sort vers les réseaux internes (défaut 7).
- **`iptables -L`** : sous Ubuntu 26.04, `iptables` est `iptables-nft` ; il n'affiche que ses propres tables (`ip filter`…), pas la table `inet filtre` écrite directement en nftables. Deux outils qui écrivent dans le même noyau sans se voir : source classique de règles « fantômes ».
- **Les tests du prestataire** : « le client va sur Internet » et « SSH marche » ne vérifient que ce qui doit **passer**. Un pare-feu se teste surtout sur ce qui doit être **refusé** : chaque ligne « refusé » de la politique mérite un test, depuis chaque zone, en IPv4 et en IPv6, et le refus doit apparaître dans le journal.
- **Prompt (pour aller plus loin)** : le prompt vague (« fais simple, ça doit marcher tout de suite ») a obtenu ce qu'il demandait : un fichier qui marche, pas un fichier sûr. Un bon prompt contient la politique complète, donc suppose de l'avoir écrite : c'est le travail de 2.1. Le fichier généré à partir d'un bon prompt doit tout de même passer les tests de 2.4.

## Pièges fréquents

- Appliquer le fichier corrigé sans la règle SSH d'administration : session coupée. D'où le filet `systemd-run` et la console.
- Corriger `input` et oublier `forward` (défaut 5), ou l'inverse pour `established,related`.
- Garder `table ip` en « corrigeant » le reste : IPv6 toujours ouvert.
- Oublier `flush ruleset` : les corrections s'empilent sur l'ancien jeu de règles chargé, et les tests donnent des résultats incohérents. `sudo nft list ruleset` montre ce qui est **réellement** chargé.
- `nftables.service` non activé : règles perdues au redémarrage.
- Noms d'interface recopiés sans vérifier : règles qui ne correspondent à rien.

## Kit de rattrapage

La liste des défauts 1 à 5 (sans les corrections) pour ceux qui n'en trouvent pas ; en fin de phase, le fichier corrigé complet.

# Phase 3 — pfSense en coupure

## Corrigé

- Console pfSense : option 1 (affectation des interfaces) : WAN `em0`, LAN `em1`, OPT1 `em2`, OPT2 `em3` ; option 2 (adresses) : LAN `10.42.10.1/24`, OPT1 `10.42.20.1/24`, OPT2 `10.42.30.1/24`, pas de passerelle amont sur les zones internes, pas de DHCP.
- `gw` : adresse LAN `10.42.10.10/24` (provisoire), nouvelle carte `enp0s10` en `10.42.20.10/24` avec route par défaut et DNS via `10.42.20.1` ; carte NAT décochée (« câble branché ») ; `net.ipv4.ip_forward = 0` dans `/etc/sysctl.d/90-routage.conf` ; `nftables.conf` sans la table `nat` ni les règles de `forward`.
- `srv`, **avant** la bascule : `/etc/ssh/sshd_config.d/20-bastion.conf` → `AllowUsers *@10.42.20.10`, `sudo sshd -t && sudo systemctl reload ssh`. Puis carte host-only → réseau interne `serveurs`, carte NAT décochée, netplan `10.42.30.20/24`, passerelle et DNS `10.42.30.1`.
- Poste : `HostName 10.42.30.20` pour `srv` dans `~/.ssh/config` (toujours `ProxyJump gw`).

## Réponses attendues

- **Bastion qui route** : il relierait directement l'administration, le LAN, la DMZ **en contournant pfSense** : tout le cloisonnement serait annulé par une machine Linux sans règles de transit.
- **`client` sort, pas `srv`** : pfSense crée sur le LAN une règle par défaut « allow LAN to any » ; les interfaces OPT n'ont **aucune règle**, donc tout y est bloqué (refus implicite).
- **Le bastion ne joint plus `srv`** : il est en DMZ, `srv` en SERVEURS ; la connexion entre par l'interface DMZ de pfSense, qui n'a encore aucune règle. Au TP1, ils étaient sur le même réseau : rien ne s'interposait.
- **Anti-lockout** : règle cachée qui autorise toujours l'accès à l'interface web et à SSH depuis le LAN, pour ne pas s'enfermer dehors. Risque : n'importe quel poste du LAN peut tenter d'administrer le pare-feu. On la désactive une fois l'administration organisée depuis le bastion (pour aller plus loin de la phase 4).

## Pièges fréquents

- Cartes internes de pfSense sur un mauvais nom de réseau, ou dans le désordre : `em1`, `em2`, `em3` à vérifier avec les adresses MAC.
- `AllowUsers` de `srv` oublié : `srv` refuse le bastion. Réparer par la console VirtualBox.
- Deux routes par défaut sur `gw` (NAT encore branché) : sortie imprévisible.
- Mot de passe `admin` / `pfsense` laissé par défaut.
- 4 VM ne démarrent pas : mémoire insuffisante, fermer le reste du poste.

## Kit de rattrapage

Les adresses et le bloc `AllowUsers` ci-dessus ; si pfSense est en retard, faire l'assistant en démonstration à l'écran.

# Phase 4 — La politique dans pfSense

## Corrigé

Alias : `PORTS_WEB` = 80, 443 ; `BASTION` = `10.42.20.10`.

| Interface | Ordre | Action | Source | Destination | Port | Journal |
|---|---|---|---|---|---|---|
| LAN | — | anti-lockout (automatique) | | | | |
| LAN | 1 | pass | LAN net | any | TCP `PORTS_WEB` | |
| LAN | 2 | pass | LAN net | LAN address | TCP/UDP 53 | |
| LAN | 3 | pass | LAN net | any | ICMP echo request | |
| LAN | 4 | block | any | any | any | ✔ |
| DMZ | 1 | pass | `BASTION` | DMZ address | TCP 443 | |
| DMZ | 2 | pass | `BASTION` | LAN net | TCP 22 | |
| DMZ | 3 | pass | `BASTION` | SERVEURS net | TCP 22 | |
| DMZ | 4 | block | DMZ net | LAN net | any | ✔ |
| DMZ | 5 | block | DMZ net | SERVEURS net | any | ✔ |
| DMZ | 6 | pass | DMZ net | any | TCP `PORTS_WEB` | |
| DMZ | 7 | pass | DMZ net | DMZ address | TCP/UDP 53 | |
| DMZ | 8 | block | any | any | any | ✔ |
| SERVEURS | 1 | block | SERVEURS net | LAN net | any | ✔ |
| SERVEURS | 2 | pass | SERVEURS net | any | TCP `PORTS_WEB` | |
| SERVEURS | 3 | pass | SERVEURS net | SERVEURS address | TCP/UDP 53 | |
| SERVEURS | 4 | block | any | any | any | ✔ |

Règles « Default allow LAN to any » (IPv4 et IPv6) **désactivées**. DNS de `client` passé à `10.42.10.1`. Après test de `ssh -N -L 8443:10.42.20.1:443 gw` : carte `lan` de `gw` décochée et adresse retirée de son netplan.

```bash
# config.xml : du poste vers srv, par le bastion
scp config-pfsense.xml srv:/tmp/ && ssh srv 'sudo install -m 600 /tmp/config-pfsense.xml /root/ && rm /tmp/config-pfsense.xml'
# TP bonus fait : /root est déjà dans sauvegarde.service, config.xml sera sauvegardé
```

## Réponses attendues

- **Bastion → `srv` dans les états** : oui, désormais. Le bastion (DMZ) et `srv` (SERVEURS) sont dans deux zones : la connexion traverse pfSense, qui la filtre (règle DMZ n° 3) et la journalise. Au TP3, `web` et le bastion seront **dans la même zone** : leur trafic ne passera **pas** par pfSense. Un pare-feu ne filtre que ce qui le traverse : à l'intérieur d'une zone, il faut un filtrage local (nftables sur chaque serveur, comme sur `gw`).
- **`config.xml`** : toute la configuration, dont les empreintes des mots de passe, les clés privées des certificats et d'éventuels secrets (VPN). On le chiffre (option de chiffrement à l'export), droits `600`, jamais dans un dépôt de code ; il fait partie de ce qu'on sauvegarde.

**Équivalences nftables / pfSense** :

| nftables | pfSense |
|---|---|
| `policy drop` | refus implicite en fin de liste de chaque interface |
| `ct state established,related accept` | table d'états : toute règle `pass` crée un état, les réponses passent automatiquement |
| `masquerade` | NAT sortant automatique sur le WAN (*Firewall › NAT › Outbound*) |
| `iifname` | onglet de l'interface : une règle s'applique au trafic **entrant** par cette interface |
| `log prefix …` | case « Log packets » de la règle, *Status › System Logs › Firewall* |

**Ordre d'évaluation** : la **première règle qui correspond l'emporte**, de haut en bas, par interface. D'où les règles du bastion **avant** les blocages DMZ → zones internes, et ces blocages **avant** les sorties autorisées.

## Pièges fréquents

- Règle par défaut IPv6 « allow LAN to any » oubliée : le LAN reste ouvert en IPv6.
- Tests faussés par les **états existants** : réinitialiser les états après chaque changement.
- Règles du bastion placées après le blocage DMZ → SERVEURS : le bastion ne joint plus `srv`.
- Patte LAN de `gw` retirée **avant** d'avoir testé la règle d'administration DMZ : plus d'accès à l'interface web (console pfSense : option 8, `pfctl -d` pour désactiver le filtrage le temps de réparer).
- DNS de `client` resté sur `9.9.9.9` : refusé par la nouvelle politique, plus aucune résolution.
- Règle créée sur la mauvaise interface : la règle doit être sur l'interface **par laquelle le trafic entre**.

## Kit de rattrapage

Le tableau de règles ci-dessus, à reproduire dans l'interface.

# Historique des versions

| Version | Date | Modifications |
|--------|----------|--------------------------------------------------------------|
| 1.0 | 02/12/2026 | Première version. |

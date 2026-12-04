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
- Mémoire : **jamais plus de deux VM allumées** : `gw` et `client` en phases 1-2, `pfsense` et `client` en phases 3-4. `srv` ne sert pas dans ce TP.
- pfSense a **trois cartes** : WAN (NAT), ADMIN (host-only, `192.168.56.2`), POSTES (réseau interne `lan`, `10.42.10.1`). Il reprend l'adresse LAN de `gw`, qui doit donc être **éteinte**.
- Choix de conception : l'interface « LAN » native de pfSense, celle de l'anti-lockout, est branchée sur le réseau d'administration. L'interface web s'ouvre directement depuis le poste, sans tunnel ni bastion. La séparation en zones (DMZ, SERVEURS) et le bastion en DMZ sont reportés au TP3. **Attention pour le TP3** : WAN, ADMIN, POSTES, DMZ et SERVEURS feraient 5 cartes, une de plus que ce que propose l'interface de VirtualBox ; à trancher (5e carte avec `VBoxManage`, ou administration repassant par le bastion).
- Le **point de reprise** de fin de TP2 correspond au jalon J5 (fin de la phase 4) : `gw` (snapshot `passerelle-nftables`), `pfsense`, `client`.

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
| 2 | `input` sans `ct state established,related accept` | les **réponses** aux connexions de `gw` lui-même sont jetées : `apt update`, résolution DNS de `gw` échouent. SSH entrant marche quand même, car chaque paquet vise le port 22 | `sudo apt update` sur `gw` : bloqué | `ct state established,related accept` en tête de `input` (et de `forward`) |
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
- **Les deux constats** (le client va sur Internet, SSH fonctionne) ne vérifient que ce qui doit **passer**. Un pare-feu se teste surtout sur ce qui doit être **refusé** : chaque ligne « refusé » de la politique mérite un test, depuis chaque zone, en IPv4 et en IPv6, et le refus doit apparaître dans le journal.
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

# Phase 3 — pfSense remplace la passerelle

## Corrigé

- VM `pfsense` : type BSD / FreeBSD (64-bit) dès la création, I/O APIC activé, EFI désactivé, 1 Go, disque dynamique de 60 Go, cartes 1 **Réseau NAT** (`NatNetwork`, DHCP actif), 2 host-only (même adaptateur que les autres VM), 3 réseau interne `lan`, toutes en Intel PRO/1000.
- **WAN en Réseau NAT plutôt qu'en NAT** : au test du formateur (décembre 2026), le WAN de pfSense n'obtenait pas d'adresse en mode NAT simple ; en Réseau NAT, si. Cause non identifiée : à revoir. Conséquences : adresse WAN en `10.0.2.x` (souvent `.4`, le début de la plage DHCP du Réseau NAT), passerelle `10.0.2.1` ; au TP3, les redirections de port se règlent **sur le Réseau NAT** (*Gestionnaire de réseau › Réseaux NAT › Redirection de ports*), plus sur la carte de la VM.
- L'installateur de pfSense CE **télécharge pfSense pendant l'installation** (vérifié par le formateur, décembre 2026) : le WAN doit avoir Internet dès cette étape. En salle, prévoir que 15 à 20 installations simultanées chargent le réseau de l'école : lancer l'installation tôt, ou la donner à faire à l'avance.
- Console, option 1 : WAN `em0`, LAN `em1`, OPT1 `em2`, pas de VLAN. Option 2 : LAN `192.168.56.2/24`, OPT1 `10.42.10.1/24`, sans passerelle amont, sans IPv6, sans serveur DHCP ; ne pas repasser l'interface web en HTTP.
- Assistant : nom `pfsense`, domaine `valtorine.lan`, fuseau `Europe/Paris`, WAN en DHCP, « Block RFC1918 Private Networks » **décoché** (le WAN `10.0.2.15` est privé ; laissé coché, il bloquerait plus tard tout ce qui arrive du NAT de VirtualBox, redirections de port comprises). Mot de passe `admin` changé.
- Interfaces : LAN décrite `ADMIN`, OPT1 décrite `POSTES` (activée par l'option 2).

## Réponses attendues

- **`client` ne sort plus** : sans règle, une interface pfSense bloque tout ce qui y **entre** (refus implicite, journalisé par défaut : *Default deny rule*). Seule l'interface « LAN » native reçoit à l'installation des règles « Default allow LAN to any » : ici c'est ADMIN. POSTES (ancienne OPT1) n'a rien. Même le ping vers `10.42.10.1` échoue. Avec `gw`, la phase 2 avait écrit les autorisations ; ici, il faut les réécrire.
- **Règles de l'onglet ADMIN** : l'anti-lockout (interface web et SSH de pfSense toujours accessibles depuis cette interface) et « Default allow LAN to any » en IPv4 et IPv6 : depuis le poste, tout est permis, y compris traverser pfSense vers Internet ou vers le LAN des postes. Anti-lockout : empêche de s'enfermer dehors par une mauvaise règle ; risque : tout ce qui est sur le réseau d'administration peut tenter d'administrer le pare-feu. Ici, le réseau d'administration ne contient que les postes des étudiants (et des VM) : acceptable, à restreindre en « pour aller plus loin ».
- **NAT sortant** : mode automatique ; les réseaux internes (`10.42.10.0/24`, et aussi `192.168.56.0/24`) sont traduits vers l'adresse du WAN (`10.0.2.x`, celle qu'affiche la console). C'est le `masquerade` du `nftables.conf`.

## Pièges fréquents

- **Type de VM 32 bits** ou autre que FreeBSD (64-bit) : « CPU doesn't support long mode » au démarrage de l'ISO. Corriger : `VBoxManage modifyvm pfsense --ostype FreeBSD_64`.
- **I/O APIC désactivé** : `panic: running without device atpic requires a local APIC`. Corriger : `--ioapic on`.
- **ISO laissée dans le lecteur** : la VM redémarre sur l'installateur.
- **Clavier QWERTY à la console** : adresses mal saisies (chiffres sans `Maj` sur AZERTY). Relire l'écran d'accueil de la console.
- **WAN sans adresse** : carte 1 en NAT simple, ou Réseau NAT sans DHCP. Symptôme à l'installation : le téléchargement échoue.
- **`gw` encore allumée** : deux machines en `10.42.10.1` sur le réseau `lan` ; conflit d'adresses, comportement aléatoire.
- **Cartes dans le désordre** (`em1` / `em2` inversées) : l'interface web n'est pas sur le réseau host-only. Vérifier avec les adresses MAC.
- **Serveur DHCP de pfSense laissé actif sur ADMIN** : concurrence avec celui de VirtualBox sur le réseau host-only, les autres VM peuvent recevoir une adresse de pfSense.
- Réseau host-only différent de `192.168.56.0/24` sur le poste : adapter l'adresse d'ADMIN.
- Mot de passe `admin` / `pfsense` laissé par défaut.

## Kit de rattrapage

Les réglages de console et de l'assistant ci-dessus ; si pfSense est en retard, faire l'installation en démonstration à l'écran.

# Phase 4 — La politique dans pfSense

## Corrigé

Alias : `PORTS_WEB` = 80, 443.

| Interface | Ordre | Action | Source | Destination | Port | Journal |
|---|---|---|---|---|---|---|
| ADMIN | — | anti-lockout (automatique) | | | | |
| ADMIN | — | « Default allow LAN to any » IPv4 et IPv6 | | | | **désactivées** |
| ADMIN | 1 | block | any | any | any | ✔ |
| POSTES | 1 | pass | POSTES net | any | TCP `PORTS_WEB` | |
| POSTES | 2 | pass | POSTES net | POSTES address | TCP/UDP 53 | |
| POSTES | 3 | pass | POSTES net | any | ICMP echo request | |
| POSTES | 4 | block | any | any | any | ✔ |

`client` : `nameservers: addresses: [10.42.10.1]` dans son netplan.

Résultats attendus de 4.3 : web, ping et DNS par pfSense autorisés ; DNS direct vers `9.9.9.9` et SSH vers Internet refusés (délai dépassé) ; l'interface web répond toujours depuis le poste (anti-lockout).

## Réponses attendues

- **DNS par pfSense** : un seul point de résolution, que l'on contrôle et journalise ; un poste ne peut plus contourner le DNS de l'entreprise (filtrage, journalisation) ni s'en servir pour faire sortir des données (tunnel DNS vers un serveur extérieur).
- **Trafic à l'intérieur d'un réseau** : deux postes du LAN se parlent **directement**, sans passer par pfSense, qui ne voit que ce qui le traverse. Pour filtrer à l'intérieur d'une zone, il faut un pare-feu **local** sur chaque machine (nftables, ufw), ou découper en plusieurs zones (TP3).
- **`config.xml`** : toute la configuration, dont les empreintes des mots de passe, les clés privées des certificats et d'éventuels secrets (VPN). Chiffré à l'export, il peut être stocké ou sauvegardé sans exposer ces secrets ; jamais dans un dépôt de code ni un dossier partagé.
- **Interface ou fichier** : l'interface guide, évite les erreurs de syntaxe, montre journaux et états au même endroit, convient à une équipe moins spécialiste. Le fichier texte se relit d'un coup, se compare (`diff`), se versionne (`git`), se déploie sur cent machines (Ansible) ; pfSense le permet aussi, mais par `config.xml` ou son API.

**Équivalences nftables / pfSense** :

| nftables | pfSense |
|---|---|
| `policy drop` | refus implicite en fin de liste de chaque interface |
| `ct state established,related accept` | table d'états : toute règle `pass` crée un état, les réponses passent automatiquement |
| `masquerade` | NAT sortant automatique sur le WAN (*Firewall › NAT › Outbound*) |
| `iifname` | onglet de l'interface : une règle s'applique au trafic **entrant** par cette interface |
| `log prefix …` | case « Log packets » de la règle, *Status › System Logs › Firewall* |

**Ordre d'évaluation** : la **première règle qui correspond l'emporte**, de haut en bas, par interface. D'où les autorisations avant la règle de blocage finale.

## Pièges fréquents

- **Règles par défaut d'ADMIN désactivées avant d'avoir vérifié l'anti-lockout** : normalement sans risque (l'anti-lockout passe avant), mais si l'anti-lockout a été désactivée, plus d'accès à l'interface web. Réparation : console pfSense, option 8, `pfctl -d` le temps de corriger, puis `pfctl -e`.
- Règle IPv6 « Default allow LAN to any » oubliée : ADMIN reste ouvert en IPv6.
- Tests faussés par les **états existants** : réinitialiser les états après chaque changement.
- DNS de `client` resté sur `9.9.9.9` : refusé par la nouvelle politique, plus aucune résolution.
- Règle créée sur la mauvaise interface : la règle doit être sur l'interface **par laquelle le trafic entre** (POSTES pour ce qui vient de `client`).

## Kit de rattrapage

Le tableau de règles ci-dessus, à reproduire dans l'interface.

# Historique des versions

| Version | Date | Modifications |
|--------|----------|--------------------------------------------------------------|
| 1.0 | 02/12/2026 | Première version. |

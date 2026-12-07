---
title: "Mémo VirtualBox"
sous-titre: "À garder ouvert pendant les TP"
module: "Linux 1 · Linux 2"
client: "ESIEA"
client-logo: "logo/Logo_ESIEA_2020.png"
client-logo-sans-cadre: true
annee: "2026-2027"
numerotation: false
droits-titulaire: "ELIDEN — Renan DARCEL"
droits-court: "ELIDEN"
droits-mention: "Document remis aux étudiants de l'ESIEA pour leur usage personnel dans le cadre des modules Linux 1 et Linux 2. Toute reproduction, diffusion ou mise en ligne, même partielle, sans autorisation écrite est interdite (art. L.122-4 du Code de la propriété intellectuelle)."
---

::: attention
**Trois réflexes** avant toute modification réseau ou de pare-feu : un **snapshot** de la VM, la **console VirtualBox** ouverte (votre accès de secours si SSH coupe), et `sudo netplan try` plutôt que `netplan apply`.
:::

# Les modes réseau

Chaque VM a jusqu'à 4 cartes réseau (*Configuration › Réseau*), chacune branchée sur un mode :

| Mode | VM → Internet | Poste → VM | VM ↔ VM | Dans le module |
|----------------------|---------|----------------------|------------------------|--------------------------------------|
| **NAT** | oui | redirection de port | non | accès Internet des VM Ubuntu |
| **Réseau NAT** | oui | redirection de port (réglée sur le réseau) | même réseau NAT | WAN de pfSense (`NatNetwork`, `10.0.2.0/24`) |
| **Réseau privé hôte** (host-only) | non | oui | oui | réseau d'administration `192.168.56.0/24` |
| **Réseau interne** | non | non | si **même nom** | `lan`, `dmz`, `serveurs` |
| **Accès par pont** | oui | oui | **tout le réseau de l'école** | **jamais** : VM exposées à tous |

Repères :

- **NAT** : la VM reçoit `10.0.2.15`, sa passerelle est `10.0.2.2`, son DNS `10.0.2.3`. Chaque VM a son propre NAT isolé : deux VM en NAT ne se voient pas.
- **Réseau privé hôte** : votre poste a l'adresse `192.168.56.1` sur ce réseau. S'il n'existe pas : *Fichier › Outils › Gestionnaire de réseau*, onglet des réseaux privés hôte, *Créer*.
- **Réseau interne** : c'est un câble virtuel entre les VM qui portent le même nom de réseau, sans DHCP ni passerelle. C'est à vous de tout configurer.

# Les cartes au fil des TP

Les adresses sont **fixes** (netplan), sauf la carte NAT, configurée en DHCP.

| VM | Carte | TP1 | TP2, phases 1-2 (nftables) | TP2, phases 3-4 (pfSense) |
|------|----|----------------|-------------------------------|-------------------------------|
| `gw` | 1 | NAT | NAT | *éteinte* (snapshot `passerelle-nftables`) |
| | 2 | host-only `.10` | host-only `.10` | |
| | 3 | — | interne `lan` `10.42.10.1` | |
| `srv` | 1-2 | NAT, host-only `.20` | *éteint* | *éteint* |
| `client` | 1 | NAT | interne `lan` `10.42.10.30` | interne `lan` `10.42.10.30` |
| | 2 | host-only `.30` | désactivée | désactivée |
| `pfsense` | 1 | — | — | **Réseau NAT** `NatNetwork` (WAN) |
| | 2 | — | — | host-only `192.168.56.2` (ADMIN) |
| | 3 | — | — | interne `lan` `10.42.10.1` (POSTES) |

Au TP2, **jamais plus de deux VM allumées**. La séparation en zones (DMZ, SERVEURS) et la VM `web` arrivent au TP3.

**Carte et interface** : sous Ubuntu, carte 1 = `enp0s3`, carte 2 = `enp0s8`, carte 3 = `enp0s9`, carte 4 = `enp0s10` ; sous pfSense, `em0`, `em1`, `em2`… En cas de doute, comparez l'adresse MAC affichée par VirtualBox (*Réseau › Avancé*) avec `ip -br link`.

# Redirections de ports

Une carte en NAT n'est pas joignable depuis votre poste. Une **redirection de port** (*Réseau › Carte 1 › Avancé › Redirection de ports*) ouvre un passage :

| Nom | Protocole | IP hôte | Port hôte | IP invité | Port invité |
|---|---|---|---|---|---|
| site | TCP | `127.0.0.1` | `8080` | *(vide)* | `8080` |
| vpn | UDP | `127.0.0.1` | `51820` | *(vide)* | `51820` |

Toujours `127.0.0.1` comme IP hôte : avec une IP hôte vide, le port est ouvert à **tout le réseau** de l'école.

Le trajet d'une requête vers le site vitrine (TP3) :

```text
navigateur → 127.0.0.1:8080 (votre poste)
           → moteur NAT de VirtualBox          (source réécrite en 10.0.2.2)
           → pfSense, WAN 10.0.2.15:8080       (redirection de port pfSense)
           → web, en DMZ, port 80             (nginx)
```

# Snapshots, export, clonage

- **Snapshot** (*Machine › Prendre un instantané*) : photo de la VM à un instant. Restaurer ramène la VM **et** son disque à cet état. Prenez-en un avant chaque TP et avant chaque changement risqué. Ce n'est **pas** une sauvegarde : il vit sur le même disque que la VM.
- **Export** (*Fichier › Exporter un appareil virtuel*) : un fichier `.ova` qui contient les VM sélectionnées, à copier sur un support externe. Obligatoire avant les vacances. Libérez d'abord la place inutilisée (section suivante) : l'export sera beaucoup plus léger.
- **Import** (*Fichier › Importer un appareil virtuel*) : choisissez « Générer de nouvelles adresses MAC » si une autre copie de la même VM peut tourner en même temps.
- **Clone** : un *clone lié* partage le disque de l'original (rapide, léger, mais dépendant) ; un *clone intégral* est une copie indépendante.

# Disques : récupérer la place des fichiers supprimés

Un disque **dynamiquement alloué** (le choix par défaut) grossit au fur et à mesure que la VM écrit, mais **ne rétrécit jamais tout seul** : supprimer des fichiers dans la VM ne rend aucune place sur votre poste. Les snapshots gardent aussi l'ancien état du disque : supprimez ceux qui ne servent plus.

**Méthode automatique (recommandée)** : déclarer le disque comme SSD avec *discard*, une fois pour toutes, VM éteinte. Le fichier `.vdi` rétrécit ensuite à chaque `fstrim` de la VM.

```bash
# sur le poste : nom du contrôleur et chemin du disque
VBoxManage showvminfo srv | grep -i -E "storage controller name|\.vdi"
VBoxManage storageattach srv --storagectl "SATA" --port 0 --device 0 \
    --type hdd --medium "<chemin>/srv.vdi" --nonrotational on --discard on
```

```bash
# dans la VM : signaler les blocs libres (Ubuntu le fait aussi chaque semaine : fstrim.timer)
sudo fstrim -av
```

**Méthode manuelle** : remplir l'espace libre de zéros dans la VM, puis compacter le disque depuis le poste, VM éteinte.

```bash
# dans la VM (le disque est plein quelques secondes : à faire VM au repos)
sudo dd if=/dev/zero of=/zero bs=1M status=progress; sudo rm -f /zero; sync
sudo poweroff
```

```bash
# sur le poste
VBoxManage modifymedium disk "<chemin>/srv.vdi" --compact
```

Ces deux méthodes ne fonctionnent qu'avec le format **VDI** (format par défaut de VirtualBox).

# En ligne de commande

`VBoxManage` pilote VirtualBox sans interface. Sous Windows, il se trouve dans `C:\Program Files\Oracle\VirtualBox\` (absent du `PATH` par défaut).

```bash
VBoxManage list vms                                   # toutes les VM
VBoxManage list runningvms                            # celles qui tournent
VBoxManage startvm srv --type headless                # démarrer sans fenêtre
VBoxManage controlvm srv acpipowerbutton              # arrêt propre
VBoxManage snapshot srv take "avant-tp2"              # snapshot
VBoxManage snapshot srv restore "avant-tp2"           # VM éteinte
VBoxManage showvminfo srv | grep -i nic               # état des cartes
VBoxManage modifyvm pfsense --natpf1 "site,tcp,127.0.0.1,8080,,8080"
VBoxManage export gw client pfsense -o valtorine-tp2.ova
```

# Pièges fréquents

| Symptôme | Cause probable |
|---|---|
| Deux VM en réseau interne ne se voient pas | noms de réseau différents (`lan` ≠ `Lan`), ou carte non activée |
| Plus de réseau sur une carte pourtant configurée | case « Câble branché » décochée (*Réseau › Avancé*) |
| La VM sort mal ou par le mauvais chemin | deux routes par défaut : `ip route`, une seule ligne `default` attendue |
| Votre poste ne joint pas `192.168.56.x` | réseau privé hôte absent ou différent : *Gestionnaire de réseau* |
| VM très lente, icône de tortue | Hyper-V ou WSL2 actif sous Windows : VirtualBox fonctionne, mais lentement |
| « VT-x/AMD-V not available » | virtualisation désactivée dans le BIOS/UEFI du poste |
| Clavier en QWERTY dans la console | `sudo loadkeys fr` ; durablement : `sudo dpkg-reconfigure keyboard-configuration` |
| La souris reste prisonnière de la console | touche hôte : **Ctrl droit** par défaut |
| pfSense : « CPU doesn't support long mode » | VM créée avec un autre type que **BSD / FreeBSD (64-bit)** : `VBoxManage modifyvm pfsense --ostype FreeBSD_64` |
| pfSense : `atpic requires a local APIC` | I/O APIC désactivé : *Système › Carte mère*, ou `VBoxManage modifyvm pfsense --ioapic on` |
| pfSense : le WAN n'obtient pas d'adresse | carte 1 en NAT simple : passez-la en **Réseau NAT** (`NatNetwork`, DHCP actif) |
| Mac à puce Apple | VirtualBox n'y fait tourner que des systèmes ARM : pfSense (x86) impossible. Voir le formateur dès le jour 1 |
| Impossible d'importer ou de démarrer les 4 VM | mémoire insuffisante : 4 VM × 1 Go, plus le système du poste ; fermez le reste |
| Le fichier `.vdi` ne diminue pas après avoir supprimé des fichiers | disque dynamique : `fstrim` avec *discard*, ou zéros puis `--compact` (section « Disques ») ; vieux snapshots à supprimer |

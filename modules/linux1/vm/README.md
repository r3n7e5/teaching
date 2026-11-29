# Préparer les VM du TP1 (formateur)

Quatre scripts, à garder **hors** des VM distribuées :

| Script | Où | Rôle |
|---|---|---|
| `creer-vms.sh` | poste du formateur (Linux, macOS, Git Bash) | clone la VM de base en `gw`, `srv`, `client` ; exporte l'`.ova` |
| `prepare-vm.sh` | dans chaque clone, en root | nom, réseau, paquets, compte `valtorine`, SSH, identité unique, nettoyage |
| `prepare-srv.sh` | appelé par `prepare-vm.sh srv` | traces de l'ancien prestataire (T1 à T7) |
| `verifier-vm.sh` | dans chaque VM préparée, en root | contrôle OK / KO de tout ce qui précède (`--ssh` : test de `sshd_config.d`) |

## 1. La VM de base (à la main, une seule fois)

ISO : **Ubuntu Server 26.04 LTS**, amd64 (`ubuntu-26.04-live-server-amd64.iso`, sur ubuntu.com/download/server).

### Dans VirtualBox

| Réglage | Valeur |
|---|---|
| Nom | `valtorine-base` |
| ISO | l'ISO ci-dessus, en cochant **« Ignorer l'installation automatisée »** : sinon VirtualBox installe lui-même, avec son propre compte |
| Mémoire, processeurs | **2 Go**, 2 processeurs pendant l'installation (les clones passent à 1 Go et 1 processeur) |
| Disque | VDI, dynamiquement alloué, **60 Go** (seule la place réellement écrite est consommée) |
| Réseau | carte 1 **NAT** ; carte 2 **Réseau privé hôte**, adaptateur en `192.168.56.1` |

### Dans l'installateur Ubuntu

| Écran | Choix |
|---|---|
| Langue | **English** : messages et journaux en anglais, comme en production (plus simple aussi pour chercher une erreur) |
| Mise à jour de l'installateur | *Continue without updating* |
| Clavier | **French**, variante **French** (AZERTY) |
| Type d'installation | **Ubuntu Server**, pas *(minimized)* : la version minimisée retire les pages `man` |
| Réseau | laisser par défaut : `enp0s3` en `10.0.2.15`, `enp0s8` en `192.168.56.10x` (DHCP) |
| Proxy, miroir | par défaut |
| Stockage | *Use an entire disk*, **LVM coché** (défaut). Ne pas agrandir `ubuntu-lv` (environ la moitié du disque) : la place libre du groupe sert au TP bonus |
| Profil | *Your name* : `Valtorine` · *Server name* : `valtorine-base` · *Username* : **`valtorine`** · *Password* : voir ci-dessous |
| Ubuntu Pro | *Skip for now* |
| SSH | **Install OpenSSH server** coché ; *Allow password authentication over SSH* coché si la case existe ; **pas** d'import de clé |
| Snaps proposés | aucun |

Une fois l'installation terminée : *Reboot now*, puis Entrée si l'installateur demande de retirer le support d'installation.

**Le compte de base est `valtorine`** : c'est le compte partagé du scénario, le point de départ du TP1. Ne pas créer d'autre compte (ni `alice`, ni `formateur`) : les étudiants créeront les comptes nominatifs eux-mêmes. Choisir un mot de passe simple, qui « circule par messagerie », par exemple `Valtorine2026` : il est donné aux étudiants en séance. Toutes les VM ont le même, puisqu'elles sont clonées.

### Avant de cloner

```bash
sudo apt update && sudo apt full-upgrade -y     # les clones partent à jour
sudo poweroff
```

Inutile d'installer les additions invité de VirtualBox.

## 2. Les clones

```bash
./creer-vms.sh cloner <nom-de-la-vm-de-base>          # gw, srv et client
./creer-vms.sh cloner <nom-de-la-vm-de-base> srv      # une seule
./creer-vms.sh supprimer srv                          # pour la refaire : supprime la VM et son disque (confirmation)
```

## 3. Chaque clone, un à la fois

```bash
# dans la console de la VM : adresse provisoire, donnée par le DHCP host-only (192.168.56.10x)
ip -br address

# sur le poste
scp -r vm valtorine@192.168.56.10x:/tmp/
ssh valtorine@192.168.56.10x
unset HISTFILE; sudo bash /tmp/vm/prepare-vm.sh srv      # gw | srv | client
```

La VM redémarre sur son adresse définitive : `gw` `.10`, `srv` `.20`, `client` `.30`. Le dossier `/tmp/vm` et les journaux de la préparation sont effacés, pour que l'enquête ne tombe pas sur `prepare-srv.sh`.

## 4. Vérifier, puis exporter

Le contrôle laisse des traces (historique, lignes `sudo` du journal) où les étudiants liraient les réponses : on le fait entre un snapshot et sa restauration.

```bash
V="/mnt/c/Program Files/Oracle/VirtualBox/VBoxManage.exe"
"$V" snapshot srv take prete
scp vm/verifier-vm.sh valtorine@192.168.56.20:/tmp/       # ce script seul
ssh valtorine@192.168.56.20
unset HISTFILE; sudo bash /tmp/verifier-vm.sh srv --ssh   # OK / KO par point ; --ssh teste sshd_config.d
```

`--ssh` vérifie le point incertain de la 26.04 : un fichier ajouté dans `sshd_config.d/` est-il pris en compte par `systemctl reload ssh` (socket `ssh.socket`) ? Si le script répond « restart oui », corriger l'étape 2.2 du TP1. Côté `srv`, il contrôle aussi que `sudo-rs` applique bien `sudoers.d/99-support` et que les traces T1 à T7 sont en place.

Ensuite : éteindre, `"$V" snapshot srv restore prete`, redémarrer, se connecter 3 ou 4 fois depuis le poste (`ssh valtorine@192.168.56.20`, puis `exit`) pour remplir `last`, éteindre. Même chose pour `gw` (et `client`).

Éteindre les VM, puis exporter **un fichier par VM** (`valtorine-gw.ova`, `valtorine-srv.ova`, `valtorine-client.ova`) :

```bash
./creer-vms.sh exporter /mnt/c/Users/<moi>/valtorine        # les trois (sous WSL : un dossier du disque Windows)
./creer-vms.sh exporter /mnt/c/Users/<moi>/valtorine srv    # une seule, après une correction
```

Copier les `.ova` sur des clés USB : un téléchargement par le wifi de l'école à 20 en même temps ne passe pas. Un fichier par VM reste sous la limite de 4 Go des clés en FAT32, et permet de ne distribuer `client` qu'au TP2.

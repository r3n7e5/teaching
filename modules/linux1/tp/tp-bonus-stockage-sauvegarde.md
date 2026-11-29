---
title: "TP bonus — Stockage et sauvegarde"
sous-titre: "Travaux pratiques · bonus"
numerotation: false
---

::: objectifs
- Ajouter du stockage avec LVM et agrandir un système de fichiers sans interruption de service.
- Monter un volume de façon fiable au démarrage.
- Mettre en place une sauvegarde chiffrée, planifiée, avec rétention.
- **Prouver** que l'on sait restaurer.
:::

::: prerequis
TP1 terminé (jalons J1 à J3) : accès à `srv` par le bastion avec `alice`, page d'état `pme-status` et timer `controle` en service. Faisable avant ou après le TP2.
:::

# Contexte

Après l'incident du TP1, la direction pose une question simple : « si `srv` tombe demain, qu'est-ce qu'on perd ? » La seule sauvegarde existante est celle du prestataire. Votre mission : un stockage dédié aux sauvegardes, une vraie politique de sauvegarde, et la preuve qu'on sait restaurer.

::: info
Comme au TP1 : journal de bord, questions ❓ à y noter, conservation des preuves dans `/root/preuves` avant de retirer quoi que ce soit.
:::

# Phase 1 — Stockage avec LVM [1h30]{.points}

## 1.1 État des lieux

Sur `srv` :

```bash
lsblk -f
df -hT
findmnt --real
sudo pvs; sudo vgs; sudo lvs
ls -l /var/backups/
```

❓ Le système de `srv` utilise-t-il déjà LVM ? Reste-t-il de l'espace libre dans son groupe de volumes ?

❓ Critiquez la sauvegarde du prestataire (`/usr/local/bin/sauvegarde.sh` et ce qu'elle produit dans `/var/backups/`) : où sont les copies, qui peut les lire, que contiennent-elles, combien en garde-t-on, a-t-on déjà testé une restauration ?

## 1.2 Ajouter un disque

VM `srv` **éteinte**, dans VirtualBox : *Configuration › Stockage › contrôleur SATA › Ajouter un disque dur › Créer*, format VDI, dynamique, **5 Go**, nommé `srv-donnees`. Redémarrez `srv` et identifiez le nouveau disque avec `lsblk`.

::: attention
Vérifiez **trois fois** le nom du disque avant toute commande qui écrit dessus. Une commande LVM ou `mkfs` lancée sur le disque système détruit `srv`.
:::

## 1.3 Créer un volume logique

Sur le nouveau disque, créez :

- un volume physique, puis un groupe de volumes `donnees` ;
- un volume logique `sauvegardes` de **2 Go** (laissez le reste libre) ;
- un système de fichiers ext4, monté sur `/srv/sauvegardes`.

Rendez le montage permanent dans `/etc/fstab`, **par UUID**. Avant de redémarrer, vérifiez votre ligne :

```bash
sudo findmnt --verify
sudo systemctl daemon-reload
sudo mount -a && findmnt /srv/sauvegardes
```

Redémarrez `srv` et vérifiez que le volume est monté.

❓ Pourquoi un UUID plutôt que `/dev/sdb` ? Que se passe-t-il au démarrage si une ligne de `fstab` est fausse, ou si le disque a disparu ? À quoi sert l'option `nofail` ?

## 1.4 Agrandir à chaud

Simulez un volume presque plein, puis relancez votre contrôle du TP1 :

```bash
sudo fallocate -l 1700M /srv/sauvegardes/remplissage
sudo systemctl start controle.service
```

Consultez la page d'état (tunnel du TP1) : l'alerte disque doit apparaître. **Sans démonter le volume**, agrandissez-le de 2 Go, système de fichiers compris, puis relancez le contrôle : l'alerte doit disparaître. Supprimez enfin `remplissage`.

❓ Que fait l'option `-r` de `lvextend` ? Peut-on réduire un volume ext4 à chaud ? Et un volume XFS ?

::: astuce
**Pour aller plus loin** : avant une opération risquée, prenez un **instantané LVM** (`lvcreate -s`), faites une bêtise dans le volume, puis revenez en arrière avec `lvconvert --merge`. Un instantané est-il une sauvegarde ?
:::

# Phase 2 — Sauvegarder et restaurer [1h30]{.points}

## 2.1 Ce qu'on attend d'une sauvegarde

::: info
**Règle 3-2-1** : 3 copies des données, sur 2 supports différents, dont 1 hors site. Une sauvegarde doit aussi être **chiffrée**, **conservée selon une politique de rétention**, et **testée** : une sauvegarde jamais restaurée n'est qu'un espoir.

**RPO** (*Recovery Point Objective*) : quantité de données qu'on accepte de perdre, en temps. **RTO** (*Recovery Time Objective*) : durée maximale acceptable pour revenir en service.
:::

❓ Listez ce qu'il faut sauvegarder sur `srv`, et ce qu'il est inutile de sauvegarder. Justifiez.

## 2.2 Un dépôt restic

Installez `restic`. Travaillez en root (`sudo -i`) pour cette partie et créez le mot de passe du dépôt :

```bash
apt install restic
openssl rand -base64 32 > /root/.restic-pass
chmod 600 /root/.restic-pass
export RESTIC_REPOSITORY=/srv/sauvegardes/restic
export RESTIC_PASSWORD_FILE=/root/.restic-pass
restic init
```

❓ Que deviennent les sauvegardes si `/root/.restic-pass` est perdu ? Où conserver ce mot de passe en entreprise ?

## 2.3 Premières sauvegardes

Sauvegardez `/etc`, `/home`, `/root`, `/usr/local` et `/var/lib/controle` (en excluant `/root/restauration`), puis :

```bash
restic snapshots
```

Modifiez un fichier de `/etc`, relancez la sauvegarde, et comparez les deux instantanés avec `restic diff`.

❓ Pourquoi la deuxième sauvegarde est-elle beaucoup plus rapide et presque gratuite en place ?

## 2.4 Le vrai test : restaurer

Simulez un incident : supprimez **votre script de contrôle** du TP1.

```bash
rm /usr/local/bin/controle.sh
systemctl start controle.service
systemctl status controle.service
```

Restaurez-le **depuis la sauvegarde** dans `/root/restauration` (option `--include` de `restic restore`), vérifiez son contenu, remettez-le en place avec les bons droits, et vérifiez que la page d'état est de nouveau à jour.

❓ Combien de temps a pris la restauration (votre RTO) ? Qu'auriez-vous perdu si le script avait été modifié après la dernière sauvegarde (votre RPO) ?

## 2.5 Automatiser

Écrivez `sauvegarde.service` (type `oneshot`) et `sauvegarde.timer`, qui :

- sauvegardent chaque nuit à 1h30, avec rattrapage si la machine était éteinte ;
- appliquent une **rétention** : 7 sauvegardes quotidiennes et 4 hebdomadaires (`restic forget … --prune`) ;
- **ne s'exécutent pas** si `/srv/sauvegardes` n'est pas monté (cherchez la directive `RequiresMountsFor`).

Lancez une sauvegarde immédiate avec `systemctl start sauvegarde.service` et consultez son journal.

Enfin, remplacez la sauvegarde du prestataire : conservez sa tâche cron et ses archives dans `/root/preuves`, puis retirez-les.

❓ Que se passerait-il, sans `RequiresMountsFor`, un jour où le volume n'est pas monté (pensez à `nofail`) ?

❓ La sauvegarde tourne en root. Pourquoi ici ? Un attaquant devenu root sur `srv`, comme le prestataire, que pourrait-il faire de vos sauvegardes ? Que manque-t-il pour respecter la règle 3-2-1 ?

::: encadre
**Jalon bonus · Stockage et sauvegarde**

- volume `donnees/sauvegardes` monté sur `/srv/sauvegardes` au démarrage (par UUID), agrandi au-delà de 2 Go ;
- dépôt restic dans `/srv/sauvegardes/restic`, au moins deux instantanés ;
- `sauvegarde.timer` actif, rétention configurée ;
- `controle.sh` restauré depuis la sauvegarde (présent dans `/root/restauration`) et de nouveau en service ;
- la tâche cron et les archives du prestataire retirées.
:::

::: astuce
**Pour aller plus loin** : créez une **copie hors site** sur `gw` par SFTP, avec un compte dédié enfermé (`ForceCommand internal-sftp`, `ChrootDirectory`). Vérifiez l'intégrité du dépôt (`restic check --read-data-subset 10%`). Ajoutez à `controle.sh` une alerte si la dernière sauvegarde a plus de 26 heures.
:::

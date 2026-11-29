---
title: "TP bonus — Stockage et sauvegarde · Corrigé"
sous-titre: "Corrigé formateur"
numerotation: false
---

::: attention
Document formateur : ne pas distribuer. Les **kits de rattrapage** se donnent au point de synchronisation suivant aux étudiants bloqués.
:::

# Phase 1 — Stockage avec LVM

## Corrigé

```bash
lsblk                                          # le nouveau disque : sdb, 5G, sans partition
sudo pvcreate /dev/sdb
sudo vgcreate donnees /dev/sdb
sudo lvcreate -n sauvegardes -L 2G donnees
sudo mkfs.ext4 -L sauvegardes /dev/donnees/sauvegardes
sudo mkdir -p /srv/sauvegardes
sudo blkid -s UUID -o value /dev/donnees/sauvegardes
```

```text
# /etc/fstab
UUID=<uuid-du-volume>  /srv/sauvegardes  ext4  defaults,nofail  0  2
```

```bash
sudo findmnt --verify
sudo systemctl daemon-reload
sudo mount -a && findmnt /srv/sauvegardes

# 1.4
sudo fallocate -l 1700M /srv/sauvegardes/remplissage
sudo systemctl start controle.service          # ALERTE /srv/sauvegardes ~ 90 %
sudo lvextend -r -L +2G donnees/sauvegardes
sudo systemctl start controle.service          # alerte disparue
sudo rm /srv/sauvegardes/remplissage
```

## Réponses attendues

- **LVM sur `srv`** : l'installateur Ubuntu Server crée `ubuntu-vg/ubuntu-lv` ; selon la taille du disque, il laisse souvent de l'espace libre dans le groupe (`vgs`, colonne `VFree`).
- **Sauvegarde du prestataire** : copies sur le **même disque** que les données (panne disque ou attaquant root = tout perdu) ; archives créées avec l'umask 022, donc **lisibles par tous**, et elles contiennent `/etc/shadow` : n'importe quel utilisateur local récupère les empreintes des mots de passe (`tar -xzf … etc/shadow -O`) ; pas de chiffrement, pas de rétention (le disque finit par se remplir), seulement `/etc`, jamais testée.
- **UUID** : le nom `sdX` dépend de l'ordre de détection des disques et peut changer d'un démarrage à l'autre ; l'UUID est attaché au système de fichiers. (`/dev/donnees/sauvegardes` est stable aussi ; l'UUID reste la convention générale.)
- **Ligne fausse dans `fstab`** : par défaut, le démarrage s'arrête en **mode urgence** (console seulement). `nofail` laisse le système démarrer si le volume est absent : utile pour un disque de données, jamais pour `/`.
- **`lvextend -r`** : agrandit le volume **et** le système de fichiers (`resize2fs`) dans la foulée, à chaud. ext4 ne se réduit que **démonté** (`e2fsck`, `resize2fs`, puis `lvreduce`) ; XFS **ne se réduit pas** du tout.
- **Instantané LVM** (pour aller plus loin) : ce n'est **pas** une sauvegarde : il vit sur les mêmes disques, et disparaît avec eux.

## Pièges fréquents

- `pvcreate` sur le mauvais disque : toujours `lsblk` juste avant.
- Point de montage créé après `mount -a` : erreur « mount point does not exist ».
- `fstab` modifié sans `systemctl daemon-reload` : systemd avertit et peut monter l'ancienne configuration.
- `lvextend` sans `-r` : le volume grandit mais `df` ne change pas (il faut alors `resize2fs`).

## Kit de rattrapage

Le bloc « Corrigé » ci-dessus, avec l'UUID à recopier depuis `blkid`.

# Phase 2 — Sauvegarder et restaurer

## Corrigé

```bash
sudo -i
apt install restic
openssl rand -base64 32 > /root/.restic-pass && chmod 600 /root/.restic-pass
export RESTIC_REPOSITORY=/srv/sauvegardes/restic RESTIC_PASSWORD_FILE=/root/.restic-pass
restic init
restic backup /etc /home /root /usr/local /var/lib/controle --exclude /root/restauration
restic snapshots
restic diff <id1> <id2>

# 2.4
rm /usr/local/bin/controle.sh
restic restore latest --target /root/restauration --include /usr/local/bin/controle.sh
install -m 0755 /root/restauration/usr/local/bin/controle.sh /usr/local/bin/controle.sh
systemctl start controle.service
```

```ini
# /etc/systemd/system/sauvegarde.service
[Unit]
Description=Sauvegarde restic de srv
RequiresMountsFor=/srv/sauvegardes

[Service]
Type=oneshot
Environment=RESTIC_REPOSITORY=/srv/sauvegardes/restic
Environment=RESTIC_PASSWORD_FILE=/root/.restic-pass
ExecStart=/usr/bin/restic backup /etc /home /root /usr/local /var/lib/controle --exclude /root/restauration
ExecStartPost=/usr/bin/restic forget --keep-daily 7 --keep-weekly 4 --prune
```

```ini
# /etc/systemd/system/sauvegarde.timer
[Unit]
Description=Sauvegarde quotidienne

[Timer]
OnCalendar=*-*-* 01:30
Persistent=true
RandomizedDelaySec=15min

[Install]
WantedBy=timers.target
```

```bash
systemctl daemon-reload
systemctl enable --now sauvegarde.timer
systemctl start sauvegarde.service && journalctl -u sauvegarde -n 30

# retrait de la sauvegarde du prestataire
cp -a /etc/cron.d/sauvegarde /var/backups/etc-*.tar.gz /root/preuves/
chmod 600 /root/preuves/etc-*.tar.gz
rm /etc/cron.d/sauvegarde /var/backups/etc-*.tar.gz
```

## Réponses attendues

- **Quoi sauvegarder** : configuration (`/etc`), données et scripts (`/home`, `/root`, `/usr/local`, `/var/lib/…` des services), et l'**inventaire** permettant de reconstruire (liste des paquets : `dpkg --get-selections`). Inutile : `/proc`, `/sys`, `/run`, `/tmp`, les caches, le système lui-même (réinstallable), le dépôt de sauvegarde lui-même.
- **Mot de passe perdu** : le dépôt est chiffré, les sauvegardes sont **définitivement illisibles**. On le conserve hors de la machine, dans un coffre ou un gestionnaire de secrets d'équipe, avec une procédure de récupération.
- **Déduplication** : restic découpe les fichiers en blocs et ne stocke que les blocs nouveaux ; un instantané qui ne change presque rien ne coûte presque rien.
- **RTO / RPO** : RTO = le temps mesuré pour la restauration (quelques minutes ici, mais il faut savoir où chercher). RPO = jusqu'à 24 h avec une sauvegarde quotidienne : toute modification postérieure à la dernière sauvegarde est perdue.
- **Sans `RequiresMountsFor`** : avec `nofail`, `srv` démarre sans le volume ; restic écrit alors dans `/srv/sauvegardes` **sur le disque système** (ou échoue sur un dépôt absent), et la sauvegarde suivante peut remplir `/`. La directive fait échouer proprement le service, visible dans `systemctl --failed` et donc dans la page d'état.
- **Root** : il faut lire tous les fichiers (`/etc/shadow`, `/root`). Un attaquant root peut lire le mot de passe du dépôt, **supprimer ou chiffrer les sauvegardes** (scénario rançongiciel). Il manque une copie **hors de la machine**, idéalement en **ajout seul** (`rest-server --append-only`, stockage immuable) que `srv` ne peut pas effacer.

## Pièges fréquents

- `sudo restic …` sans les variables : `sudo` ne transmet pas l'environnement. Travailler en `sudo -i`, ou passer `-r` et `--password-file`.
- `restic restore latest --target /` : restaure **par-dessus** le système. Toujours restaurer dans un répertoire à part, comparer, puis remettre en place.
- Rétention sans `--prune` : les instantanés disparaissent de la liste, mais la place n'est pas libérée.
- Archives du prestataire copiées dans `/root/preuves` en gardant leurs droits `644` : elles ne sont protégées que parce que `/root` est en `700`. Le réflexe `chmod 600` est attendu.

## Kit de rattrapage

Le bloc de commandes `restic` et les deux unités ci-dessus.

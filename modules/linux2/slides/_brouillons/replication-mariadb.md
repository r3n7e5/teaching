---
marp: true
theme: eliden
paginate: true
title: "Brouillon — réplication MariaDB retardée"
lang: fr-FR
---

<!--
Diapos retirées de l'introduction (décembre 2026) : à replacer dans le deck du TP3 (docker compose) ou d'un chapitre sauvegarde.
-->

## mariadb -e "SHOW DATABASES"

<div class="colonnes d-1-2">
<div>

**Réplication** : une seconde base, qui rejoue en continu chaque écriture de la première.

- le serveur primaire tombe : la **réplique** prend le relais en quelques minutes
- mais un `DROP DATABASE` est rejoué… **en quelques millisecondes**

</div>
<div class="pile">
<div>Application</div>
<div>Primaire : lectures et écritures</div>
<div>Réplique : copie en continu</div>
</div>
</div>

<div class="question">La réplication remplace-t-elle la sauvegarde ?</div>

<!--
Réponse : non. La réplication protège de la PANNE (disponibilité, RTO court). La sauvegarde protège de la PERTE (erreur humaine, rançongiciel, corruption) : la réplique copie fidèlement les erreurs.
Vocabulaire : MariaDB parle encore de master / slave dans ses commandes (CHANGE MASTER TO, SHOW SLAVE STATUS) ; on dit aujourd'hui primaire / réplique. Les alias REPLICA existent depuis MariaDB 10.5.
-->

---

## docker compose up -d

```yaml
services:
  primaire:
    image: mariadb:11.4
    command: --server-id=1 --log-bin=binlog
    environment:
      MARIADB_ROOT_PASSWORD: demo-primaire
  replique:
    image: mariadb:11.4
    command: --server-id=2 --read-only=1
    environment:
      MARIADB_ROOT_PASSWORD: demo-replique
```

Deux serveurs MariaDB en une commande : de quoi **tester** avant la production.

<!--
Démonstration formateur : Docker n'est vu qu'au TP2, ne pas demander aux étudiants de le reproduire maintenant. On le refera ensemble au TP3 (compose).
--log-bin : le primaire journalise chaque écriture (binlog), c'est ce que lit la réplique. server-id : identifiant unique de chaque serveur. read-only : personne n'écrit par erreur sur la réplique (sauf root).
Avant la démo : créer sur le primaire le compte de réplication (CREATE USER 'repl'@'%' IDENTIFIED BY '…'; GRANT REPLICATION SLAVE ON *.* TO 'repl'@'%';) et une base de test avec quelques lignes.
À VÉRIFIER : version 11.4 (LTS) disponible sur Docker Hub ; mots de passe de démonstration uniquement, jamais en clair dans un compose de production (secrets, TP3).
-->

---

## docker compose exec replique mariadb -p

```sql
CHANGE MASTER TO
  MASTER_HOST = 'primaire',
  MASTER_USER = 'repl',
  MASTER_PASSWORD = 'demo-repl',
  MASTER_USE_GTID = slave_pos,
  MASTER_DELAY = 3600;        -- une heure de retard
START SLAVE;
SHOW SLAVE STATUS\G
```

Une **réplique retardée** rejoue chaque écriture… **une heure plus tard**.

<!--
Dans SHOW SLAVE STATUS, montrer : Slave_IO_Running et Slave_SQL_Running à Yes, SQL_Delay: 3600, SQL_Remaining_Delay qui décompte après une écriture.
Démo : écrire une ligne sur le primaire, constater qu'elle n'apparaît pas sur la réplique. Pour la démo en direct, prendre MASTER_DELAY = 60 et le dire.
Une base vide au départ des deux côtés suffit ; sur une base existante, il faut d'abord copier les données (mariadb-dump --master-data=1 ou mariabackup).
À VÉRIFIER : syntaxe exacte sur MariaDB 11.4 (alias CHANGE REPLICATION SOURCE / START REPLICA selon la version).
-->

---

## date +%H:%M

| Heure | Primaire | Réplique retardée (+1 h) |
|---|---|---|
| 14:00 | `DROP DATABASE intranet;` 😱 | intranet intact |
| 14:10 | alerte, l'admin comprend | `STOP SLAVE;` avant 15:00 |
| 14:20 | on récupère la base depuis la réplique | rejouée jusqu'à 13:59, puis exportée |

| Protège de… | Panne du serveur | Erreur humaine | Rançongiciel |
|---|---|---|---|
| Réplique en temps réel | **oui** | non | non |
| Réplique retardée | oui | **oui**, si on réagit à temps | non |
| Sauvegarde hors ligne | lentement | oui | **oui** |

<!--
Message : aucun mécanisme ne couvre tout, on les combine. La réplique retardée est une « machine à remonter le temps » d'une heure, pas une sauvegarde : elle est en ligne, un attaquant qui a la main sur le réseau peut la chiffrer aussi.
Récupération : STOP SLAVE sur la réplique, puis START SLAVE UNTIL juste avant l'événement fautif (position dans le binlog, repérée avec mariadb-binlog), puis export de la base et réimport sur le primaire.
Lien avec le TP : RPO de la sauvegarde nocturne = jusqu'à 24 h de perte ; avec une réplique retardée, l'erreur de 14:00 ne coûte que quelques minutes.
-->

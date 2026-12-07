---
title: "TP 1 — Le serveur d'application"
sous-titre: "Travaux pratiques"
numerotation: false
---

::: objectifs
- Installer un serveur Linux, lui donner une adresse fixe et un accès d'administration sûr.
- Servir plusieurs sites avec Apache, et ne rien montrer de plus que nécessaire.
- Mettre en place HTTPS avec l'autorité de certification de l'entreprise.
- Installer une application PHP et sa base de données au moindre privilège.
- Administrer la base sans l'exposer au réseau, par tunnel SSH.
- Sauvegarder une application **et prouver qu'on sait la restaurer**.
- Remplacer FTP par un dépôt SFTP enfermé pour un partenaire.
:::

::: prerequis
Notions supposées connues, rappelées au fil du TP : comptes et `sudo`, SSH par clé et tunnel `-L`, systemd (unités, timers). VirtualBox installé, avec un réseau privé hôte en `192.168.56.1`. L'ISO **Ubuntu Server 26.04 LTS** (environ 3 Go) téléchargée **avant la séance** : le wifi de l'école ne permet pas de la télécharger à vingt en même temps.
:::

# Contexte

**Valtorine**, PME de 40 salariés qui distribue du matériel outdoor, a remis de l'ordre dans son informatique. La direction veut maintenant ses propres services :

- un **site vitrine**, `www.valtorine.internal` ;
- un **intranet** pour les 40 salariés (actualités, procédures), `intranet.valtorine.internal` ;
- un **dépôt de fichiers** pour le transporteur **Transalp**, qui envoie chaque jour ses bons de livraison. Il les envoie aujourd'hui par FTP, sur un vieux serveur que personne n'ose éteindre.

Votre mission dans ce TP : **construire le serveur d'application** `app`, qui portera ces services. Comme tout nouveau serveur, il est d'abord monté sur un **réseau de préproduction**, en accès direct depuis votre poste ; il rejoindra la zone des serveurs, derrière le pare-feu, une fois validé.

| Machine | Rôle | Adresse (réseau host-only) |
|---|---|---|
| votre poste | poste d'administration | `192.168.56.1` |
| `app` | serveur d'application : web, base de données, SFTP | `192.168.56.50` |

Vous installez `app` vous-même, en phase 1. Elle aura deux cartes : NAT (accès Internet) et host-only (`192.168.56.0/24`). Le DNS interne viendra au TP2 : d'ici là, les noms se résolvent par le fichier `hosts` de votre poste.

::: attention
**Gardez toujours une session ouverte** quand vous modifiez la configuration SSH ou Apache : c'est elle qui vous sauvera si vous vous enfermez dehors. **Testez toujours une configuration avant de l'appliquer** (`sshd -t`, `apache2ctl configtest`).
:::

::: info
**Conseil** : tenez un **journal de bord** (commandes passées, réponses aux questions ❓, ce que l'IA vous a proposé).

**IA** : essayez d'abord par vous-même, comprenez avant d'exécuter, ne donnez jamais la main à un agent sur vos VM, ne confiez rien de sensible (ni clé, ni mot de passe, ni fichier de configuration réel).
:::

# Phase 1 — Installer le serveur [1h]{.points}

## 1.1 La machine virtuelle

Dans VirtualBox, créez la VM `app` :

| Réglage | Valeur |
|---|---|
| ISO | Ubuntu Server 26.04 LTS, en cochant **« Ignorer l'installation automatisée »** : sinon VirtualBox installe à votre place, avec ses propres choix |
| Mémoire, processeurs | 2 Go et 2 processeurs **pendant l'installation** ; vous passerez à 1 Go et 1 processeur ensuite |
| Disque | VDI dynamiquement alloué, 25 Go (seule la place réellement écrite est consommée) |
| Réseau | carte 1 **NAT** (Internet) ; carte 2 **réseau privé hôte** (*host-only*), adaptateur en `192.168.56.1` |

::: attention
**Mac à puce Apple (M1 à M4)** : l'ISO `amd64` ne démarre pas. Prenez l'ISO **`arm64`** d'Ubuntu Server 26.04, et repérez le nom de vos cartes réseau (`ip -br link`) : il diffère de celui du sujet (`enp0s8`). Signalez-vous au formateur.
:::

## 1.2 L'installation

| Écran | Choix | Pourquoi |
|---|---|---|
| Langue | **English** | messages et journaux en anglais, comme en production : une erreur se cherche plus facilement |
| Clavier | **French**, variante **French** (AZERTY) | |
| Type | **Ubuntu Server**, pas *(minimized)* | la version minimisée retire les pages `man` |
| Réseau | laisser par défaut (DHCP sur les deux cartes) | l'adresse fixe se règle après, en 1.3 |
| Stockage | *Use an entire disk*, **LVM coché** | ❓ à expliquer plus bas |
| Profil | nom du serveur **`app`**, utilisateur **`alice`**, un mot de passe solide | `alice` sera votre compte d'administration, avec `sudo` |
| Ubuntu Pro | *Skip for now* | |
| SSH | **Install OpenSSH server** coché, sans import de clé | on installera la vôtre en 1.4 |
| Snaps proposés | aucun | un serveur n'installe que ce dont il a besoin |

À la fin, *Reboot now*. Éteignez la VM, passez-la à **1 Go et 1 processeur**, redémarrez-la et connectez-vous **dans la console** de VirtualBox.

```bash
lsb_release -a; hostnamectl
sudo lvs; df -h /
ip -br address
```

❓ Pourquoi LVM sur un serveur ? Quelle place l'installateur a-t-il laissée libre dans le groupe de volumes (`sudo vgs`), et à quoi peut-elle servir ?

## 1.3 Une adresse fixe

Un serveur ne change pas d'adresse : les clients, le DNS et les règles de pare-feu en dépendent. La carte host-only (`enp0s8`) a reçu une adresse par DHCP ; donnez-lui l'adresse fixe **`192.168.56.50/24`**.

La configuration réseau d'Ubuntu Server est décrite par **netplan**, en YAML, dans `/etc/netplan/`. Modifiez le fichier existant pour que `enp0s8` n'utilise plus DHCP et porte l'adresse fixe, puis appliquez **avec filet** :

```bash
sudo netplan try        # applique, et annule tout seul sans confirmation sous 120 s
ip -br address
```

❓ Pourquoi faire ce changement depuis la console de VirtualBox, et pas en SSH ? Que fait `netplan try` de plus que `netplan apply` ?

❓ La carte NAT, elle, reste en DHCP : pourquoi n'est-ce pas gênant ?

❓ En entreprise, la plupart des serveurs reçoivent plutôt une **adresse réservée par le serveur DHCP** (toujours la même, attribuée selon l'adresse MAC). Quel avantage par rapport à une adresse statique écrite sur chaque serveur ? Quels serveurs doivent quand même rester en statique ?

## 1.4 L'accès d'administration

Le serveur répond sur son adresse fixe : on sécurise maintenant l'accès d'administration. Désormais, vous travaillez **depuis votre poste**, en SSH, et plus dans la console de VirtualBox. Sur votre poste :

```bash
ssh-keygen -t ed25519 -C "alice@valtorine"          # si vous n'avez pas déjà une clé
ssh-copy-id -i ~/.ssh/id_ed25519.pub alice@192.168.56.50
```

```powershell
# Windows (PowerShell) : ssh-copy-id n'existe pas
Get-Content $env:USERPROFILE\.ssh\id_ed25519.pub | ssh alice@192.168.56.50 "umask 077; mkdir -p ~/.ssh; cat >> ~/.ssh/authorized_keys"
```

Ajoutez à votre `~/.ssh/config` (sous Windows : `%USERPROFILE%\.ssh\config`) une entrée pour que `ssh app` suffise :

```text
Host app
    HostName 192.168.56.50
    User alice
```

Sur `app`, créez `/etc/ssh/sshd_config.d/10-durcissement.conf` qui interdit la connexion de `root` (`PermitRootLogin`) et l'authentification par mot de passe et par clavier interactif (`PasswordAuthentication`, `KbdInteractiveAuthentication`). Puis :

```bash
sudo sshd -t && sudo sshd -T | grep -Ei 'permitrootlogin|passwordauthentication|kbdinteractive'
sudo systemctl reload ssh
ssh -o PubkeyAuthentication=no app        # depuis le poste : doit être refusé
```


## 1.5 Un point de retour

Éteignez `app` et prenez un **instantané** (*snapshot*) nommé `installation-propre`. Il vous servira de filet de sécurité pendant tout le module, et de modèle pour le second serveur du TP2.

::: astuce
**Pour aller plus loin, tout au long du module** : chaque phase se termine par une piste **Ansible**. Le TP3 vous apprendra à écrire des playbooks ; ceux qui en écrivent dès maintenant arriveront au TP3 avec de l'avance. La règle de l'IA reste la même : relisez chaque tâche avant de l'exécuter.
:::


# Phase 2 — Apache et virtual hosts [1h30]{.points}

## 2.1 Premiers pas

Installez le paquet `apache2`, puis observez :

```bash
sudo ss -tlnp | grep apache
curl -I http://192.168.56.50
ls /etc/apache2/ /etc/apache2/sites-available/ /etc/apache2/sites-enabled/
apache2ctl -S        # les virtual hosts chargés
apache2ctl -M        # les modules chargés
```

❓ Quel est le rôle de chacun de ces dossiers : `sites-available`, `sites-enabled`, `mods-enabled`, `conf-enabled` ? Que font `a2ensite`, `a2dissite`, `a2enmod` et `a2enconf`, concrètement, sur le disque ?

❓ Au fil du TP, complétez dans votre journal le tableau des codes HTTP, avec une situation où vous avez rencontré chacun d'eux :

| Code | Signification | Rencontré quand… |
|---|---|---|
| 200, 301, 302 | … | … |
| 401, 403, 404 | … | … |
| 500, 502, 503 | … | … |

## 2.2 Les noms

En attendant le DNS du TP2, ajoutez au fichier `hosts` de votre poste :

```text
192.168.56.50   www.valtorine.internal intranet.valtorine.internal
```

Sous Windows, ce fichier est `C:\Windows\System32\drivers\etc\hosts` : ouvrez le Bloc-notes **en tant qu'administrateur**. Sous Linux et macOS : `/etc/hosts`.

❓ Pourquoi un domaine en `.internal` plutôt qu'en `.lan` ou en `.local` ? Cherchez ce que l'ICANN a décidé en 2024, et ce que `.local` déclenche sur un réseau.

## 2.3 Le site vitrine

Créez le site `www.valtorine.internal` :

- ses fichiers dans `/var/www/www.valtorine.internal/`, avec une page `index.html` de votre choix ;
- sa configuration dans `/etc/apache2/sites-available/www.valtorine.internal.conf` : nom du site (`ServerName`), racine (`DocumentRoot`), et **ses propres journaux** (`ErrorLog`, `CustomLog`) dans `/var/log/apache2/` ;
- activez-le, testez la configuration, rechargez Apache.

```bash
sudo apache2ctl configtest
sudo systemctl reload apache2
curl -I http://www.valtorine.internal
```

❓ Comment Apache sait-il quel site servir, alors que tous les sites partagent la même adresse IP et le même port ? Prouvez-le avec `curl -H "Host: …" http://192.168.56.50`.

## 2.4 Le site par défaut

Ouvrez `http://192.168.56.50` dans votre navigateur, par l'adresse IP et non plus par le nom.

❓ Quel site répond ? Qu'apprend un robot qui balaie Internet par adresse IP sur votre serveur, sa distribution et son métier ?

Remplacez le site par défaut (`000-default`) par un site qui **refuse** toute requête dont le nom n'est pas connu, avec une racine vide et un `Require all denied`. Vérifiez que `www.valtorine.internal` répond toujours.

## 2.5 Montrer le moins possible

Créez `/var/www/www.valtorine.internal/docs/` avec deux fichiers PDF ou texte, **sans** `index.html`, et ouvrez `http://www.valtorine.internal/docs/`.

Puis réduisez ce que le serveur révèle :

- plus de **listage des répertoires** (`Options -Indexes`) ;
- plus de **version** dans l'en-tête `Server` ni dans les pages d'erreur (`ServerTokens`, `ServerSignature`, dans `/etc/apache2/conf-available/security.conf`) ;
- la méthode **TRACE** désactivée.

```bash
curl -I http://www.valtorine.internal/n-existe-pas
curl -X TRACE -I http://www.valtorine.internal
```

❓ Avant et après : que donnait l'en-tête `Server`, et que donne-t-il maintenant ? Pourquoi est-ce utile, même si un attaquant déterminé finira par identifier Apache ?

## 2.6 Une zone protégée

L'équipe commerciale veut une page `/tarifs/` réservée, sur le site vitrine. Protégez-la par **authentification HTTP Basic** :

- fichier de mots de passe créé avec `htpasswd`, **hors** de la racine du site ;
- protection écrite **dans le fichier du virtual host** (bloc `<Directory>` ou `<Location>`), pas dans un `.htaccess`.

❓ Pourquoi Ubuntu désactive-t-il les `.htaccess` par défaut (`AllowOverride None`) ? Donnez un argument de performance et un argument de sécurité.

Maintenant, sur `app`, écoutez le trafic pendant que vous vous connectez à `/tarifs/` depuis votre poste :

```bash
sudo tcpdump -i enp0s8 -A -l port 80 | grep -i authorization
```

❓ Retrouvez le mot de passe à partir de ce que vous voyez (`base64 -d`). Qui, sur un vrai réseau, pourrait en faire autant ?

::: astuce
**Pour aller plus loin** : écrivez un playbook Ansible qui installe Apache, dépose `www.valtorine.internal.conf` et la page d'accueil, et recharge Apache **seulement si** la configuration a changé (*handler*). Le poste de contrôle Ansible sera `proxy`, au TP2 ; d'ici là, Ansible peut tourner sur `app` elle-même (`ansible-playbook -c local`).
:::

# Phase 3 — HTTPS avec l'autorité de Valtorine [1h30]{.points}

Les sites de Valtorine sont internes : un certificat public (Let's Encrypt) est impossible pour un nom en `.internal`. Valtorine aura donc **sa propre autorité de certification** (CA), à laquelle les postes de l'entreprise feront confiance.

## 3.1 L'autorité de certification

Travaillez en root dans `/root/pki`, un dossier que personne d'autre ne peut lire :

```bash
sudo -i
mkdir -m 700 /root/pki && cd /root/pki

# la clé privée de la CA : le bien le plus précieux de la PKI
openssl genpkey -algorithm EC -pkeyopt ec_paramgen_curve:P-256 -out ca.key
chmod 400 ca.key

# le certificat racine, autosigné, valable 10 ans
openssl req -x509 -new -key ca.key -sha256 -days 3650 \
    -subj "/O=Valtorine/CN=Valtorine - CA racine" -out ca.crt

openssl x509 -in ca.crt -noout -text | less
```

❓ Dans le certificat : qui est l'émetteur (`Issuer`), qui est le sujet (`Subject`) ? Quelle extension fait de ce certificat une **autorité**, capable d'en signer d'autres ?

❓ La clé de la CA est ici sur un serveur web. Que pourrait faire un attaquant qui la vole ? En entreprise, où la garderiez-vous ?

## 3.2 Le certificat du serveur

Produisez pour `app` :

- une clé privée `app.key` ;
- une demande de certificat (CSR) dont l'extension **`subjectAltName`** contient les deux noms `www.valtorine.internal` **et** `intranet.valtorine.internal` ;
- le certificat `app.crt`, **signé par votre CA**, valable **397 jours** au plus, et qui garde l'extension `subjectAltName` de la demande.

Installez la clé dans `/etc/ssl/private/` (lisible par root seulement) et le certificat dans `/etc/ssl/certs/`. Vérifiez la chaîne :

```bash
openssl verify -CAfile ca.crt app.crt
openssl x509 -in app.crt -noout -ext subjectAltName -dates
```

❓ Les navigateurs ignorent le champ `CN` et ne regardent que le `subjectAltName`. Pourquoi ?

❓ Les certificats publics sont limités à 200 jours depuis mars 2026, et le seront à 47 jours en 2029. Pourquoi raccourcir autant leur durée ? Qu'est-ce que cela impose aux administrateurs ?

## 3.3 Apache en HTTPS

- activez les modules `ssl` et `headers` ;
- passez `www.valtorine.internal` en HTTPS (port 443) avec votre certificat ;
- sur le port 80, ne gardez qu'une **redirection permanente** vers `https://` ;
- n'autorisez que **TLS 1.2 et 1.3** : appuyez-vous sur le générateur de configuration de Mozilla ([ssl-config.mozilla.org](https://ssl-config.mozilla.org/), profil *Intermediate*), et comprenez chaque ligne avant de la copier.

```bash
curl -I http://www.valtorine.internal          # quel code ?
curl -I https://www.valtorine.internal         # quelle erreur ? pourquoi ?
```

## 3.4 Faire confiance à la CA

Le navigateur et `curl` refusent votre certificat : ils ne connaissent pas votre CA. Distribuez-la :

- **votre poste** : récupérez `ca.crt` (`scp`, après l'avoir copié dans un dossier lisible par `alice`), puis importez-le dans le magasin des autorités racines de confiance (sous Windows : double clic sur le fichier, *Installer le certificat*, *Utilisateur actuel*, magasin *Autorités de certification racines de confiance*). Firefox a son propre magasin : *Paramètres*, *Vie privée et sécurité*, *Certificats*.
- **`app`** elle-même : copiez `ca.crt` dans `/usr/local/share/ca-certificates/valtorine-ca.crt`, puis `sudo update-ca-certificates`.

```bash
# sur app, sans toucher à /etc/hosts : --resolve force l'adresse d'un nom
curl -I --resolve www.valtorine.internal:443:127.0.0.1 https://www.valtorine.internal
openssl s_client -connect 192.168.56.50:443 -servername www.valtorine.internal </dev/null
```

❓ À quoi sert l'option `-servername` (**SNI**) ? Que se passe-t-il sans elle quand un serveur héberge plusieurs sites en HTTPS ?

❓ Relancez la capture `tcpdump` de la phase 2, cette fois sur le port 443, pendant une connexion à `/tarifs/`. Que voyez-vous ?

❓ Vous venez d'ajouter une CA racine sur votre poste. Pour quels sites cette CA peut-elle désormais produire des certificats que votre navigateur acceptera ? Quel risque cela représente-t-il, et pour qui ?

::: encadre
**Jalon J1 · HTTPS** — à valider avec le formateur

- `https://www.valtorine.internal` s'ouvre sans alerte dans le navigateur du poste ;
- le certificat est signé par la CA de Valtorine, avec les deux noms en `subjectAltName` ;
- `http://` redirige vers `https://` (code 301) ;
- seuls TLS 1.2 et 1.3 sont proposés (`nmap --script ssl-enum-ciphers -p 443 www.valtorine.internal`, depuis `app` après `apt install nmap`) ;
- en-tête `Server` sans version, pas de listage de répertoire, site par défaut qui refuse ;
- `/tarifs/` protégé par mot de passe.
:::

::: astuce
**Pour aller plus loin** : recréez une CA avec l'extension **Name Constraints** (`permitted;DNS:.valtorine.internal`). Signez avec elle un certificat pour `www.google.com` et montrez que `curl` le refuse, même avec la CA installée. Cela répond-il à la dernière question ? Côté Ansible : le module `community.crypto.x509_certificate` sait produire clés, demandes et certificats.
:::

# Phase 4 — L'intranet [1h30]{.points}

L'intranet sera un **WordPress**, l'outil le plus répandu pour ce type de site : il lui faut PHP et une base de données.

## 4.1 La base de données

Installez `mariadb-server`, puis :

```bash
sudo ss -tlnp | grep 3306
sudo mariadb
```

```sql
SELECT user, host FROM mysql.user;
SHOW CREATE USER 'root'@'localhost';
```

❓ Sur quelle adresse écoute MariaDB, et pourquoi est-ce une bonne valeur par défaut ? Comment le compte `root` de MariaDB est-il authentifié ? Pourquoi `sudo mariadb` ne demande-t-il aucun mot de passe ?

Créez pour l'intranet :

- une base `intranet` ;
- un compte `wp_intranet`, connecté **depuis la machine locale seulement**, avec un mot de passe robuste ;
- qui n'a de droits **que sur la base `intranet`**.

Vérifiez avec `SHOW GRANTS FOR …`, puis connectez-vous avec ce compte et essayez `SHOW DATABASES;`.

## 4.2 PHP

Ubuntu propose deux façons de faire tourner PHP avec Apache : le module `mod_php`, chargé dans Apache, ou **PHP-FPM**, un service séparé à qui Apache transmet les requêtes. Installez la seconde :

```bash
sudo apt install php-fpm php-mysql php-xml php-mbstring php-curl php-zip php-gd php-intl
ls /etc/apache2/conf-available/ | grep fpm      # le nom exact dépend de la version de PHP
sudo a2enmod proxy_fcgi setenvif
sudo a2enconf php…-fpm                          # à compléter
sudo systemctl reload apache2
```

Créez `info.php` contenant `<?php phpinfo();` à la racine du site vitrine, ouvrez-la, puis **supprimez-la**.

❓ Quelle version de PHP, et quelle *Server API* indique la page ? Sous quel compte tournent les processus `php-fpm` (`ps -o user,cmd -C php-fpm…`) ? Pourquoi supprimer `info.php` tout de suite ?

❓ Quel avantage a PHP-FPM sur `mod_php` quand plusieurs applications partagent un serveur ?

## 4.3 WordPress

Téléchargez WordPress depuis le site officiel et **vérifiez son intégrité** avant de l'installer :

```bash
cd /tmp
wget https://wordpress.org/latest.tar.gz https://wordpress.org/latest.tar.gz.sha1
echo "$(cat latest.tar.gz.sha1)  latest.tar.gz" | sha1sum -c
```

Installez-le dans `/var/www/intranet.valtorine.internal/`, avec ces droits :

- les fichiers appartiennent à **root**, et `www-data` ne peut que les lire ;
- `www-data` peut écrire **uniquement** dans `wp-content/uploads/` (les images de l'intranet), et **aucun script PHP** ne peut s'exécuter depuis ce dossier ;
- `wp-config.php`, créé à partir de `wp-config-sample.php` avec les paramètres de la base et des clés uniques (`https://api.wordpress.org/secret-key/1.1/salt/`), n'est lisible que par root et le groupe `www-data`.

Créez le virtual host `intranet.valtorine.internal`, directement en HTTPS (le certificat de la phase 3 couvre déjà ce nom), avec la même redirection depuis le port 80.

Terminez l'installation dans le navigateur. Le compte administrateur de WordPress ne s'appelle **pas** `admin`. Publiez une page « Qui sommes-nous ? » et un article « Bienvenue sur l'intranet ».

❓ La plupart des tutoriels font `chown -R www-data:www-data` sur tout le site. Quel est le risque si l'application a une faille ? Quel est le prix de votre choix (essayez d'installer une extension depuis l'interface) ?

❓ Pourquoi interdire l'exécution de PHP dans `uploads/` ? Imaginez ce que dépose un attaquant qui trouve une faille dans le formulaire d'envoi d'images.

## 4.4 phpMyAdmin, sans l'exposer

Installez le paquet `phpmyadmin` : choisissez `apache2` (barre d'espace), et acceptez la configuration de la base avec `dbconfig-common`.

Ouvrez maintenant `https://www.valtorine.internal/phpmyadmin`.

❓ Que constatez-vous ? Quel fichier a provoqué cela (regardez dans `conf-enabled/`) ? Pourquoi est-ce grave, pour un outil qui a connu de nombreuses failles ?

Faites en sorte que phpMyAdmin ne soit plus servi **que sur `127.0.0.1`, port 8081** :

- désactivez la configuration globale installée par le paquet ;
- créez un virtual host dédié, qui écoute seulement sur `127.0.0.1:8081` et reprend la configuration de phpMyAdmin (`Include`).

Depuis votre poste, ouvrez un tunnel, puis `http://localhost:8081/phpmyadmin` :

```bash
ssh -N -L 8081:127.0.0.1:8081 app
```

Connectez-vous avec `wp_intranet`.

❓ Quelles bases voyez-vous ? Pourquoi ne pouvez-vous pas vous connecter avec `root` ? Est-ce un problème ?

❓ Le tunnel passe en HTTP sur le port 8081 : le mot de passe circule-t-il en clair sur le réseau ?

::: encadre
**Jalon J2 · Intranet** — à valider avec le formateur

- `https://intranet.valtorine.internal` affiche la page et l'article demandés ;
- la base `intranet` et le compte `wp_intranet` existent, limités à cette base ;
- les fichiers de WordPress appartiennent à root ; `www-data` n'écrit que dans `wp-content/uploads/`, où un fichier `.php` déposé n'est pas exécuté ;
- `/phpmyadmin` ne répond plus sur les sites publics ; rien n'écoute sur `192.168.56.50:8081` ; phpMyAdmin fonctionne par le tunnel.
:::

::: astuce
**Pour aller plus loin** : installez **WP-CLI** et créez un article en ligne de commande. Protégez `wp-login.php` des attaques par force brute avec une prison fail2ban. Côté Ansible : les modules `community.mysql.mysql_db` et `community.mysql.mysql_user` créent base et compte.
:::

# Phase 5 — Sauvegarder, restaurer, échanger [1h30]{.points}

## 5.1 Le script de sauvegarde

L'intranet est fait de **deux** choses : la base de données, et les fichiers déposés (`wp-content/uploads/`) avec la configuration (`wp-config.php`). Écrivez `/usr/local/sbin/sauvegarde-intranet.sh`, qui sauvegarde les deux dans `/var/backups/intranet/` et ne garde que les 7 derniers jours.

Point de départ :

```bash
#!/usr/bin/env bash
# sauvegarde-intranet.sh — sauvegarde la base et les fichiers de l'intranet
set -euo pipefail
umask 077                                   # sauvegardes lisibles par root seul

DEST=/var/backups/intranet
SITE=/var/www/intranet.valtorine.internal
HORODATAGE=$(date +%F-%H%M)

mkdir -p "$DEST"

# 1. la base : un export cohérent, compressé        À compléter (mariadb-dump)
# 2. les fichiers : uploads et wp-config.php         À compléter (tar)
# 3. la rétention : supprimer ce qui a plus de 7 jours   À compléter (find)

echo "Sauvegarde ${HORODATAGE} terminée"
```

❓ À quoi sert l'option `--single-transaction` de `mariadb-dump` ? Le script tourne en root : pourquoi n'a-t-il besoin d'**aucun mot de passe** pour la base, et pourquoi est-ce mieux qu'un mot de passe écrit dans le script ?

Faites-le lancer chaque nuit à 2h par un **timer systemd** (`sauvegarde-intranet.service` de type `oneshot`, et `sauvegarde-intranet.timer`), qui rattrape une exécution manquée. Lancez une première sauvegarde à la main avec `systemctl start`.

## 5.2 Prouver la restauration

**Une sauvegarde qu'on n'a jamais restaurée n'est pas une sauvegarde.** Faites l'exercice :

1. publiez un article « Test de restauration » avec une image ;
2. lancez une sauvegarde ;
3. provoquez la catastrophe : supprimez la base (`DROP DATABASE intranet;`) et le dossier `uploads/` ;
4. constatez les dégâts dans le navigateur ;
5. **restaurez**, puis vérifiez que l'article et son image sont revenus.

Chronométrez l'étape 5, et notez dans votre journal la procédure exacte : c'est elle qu'on suivra, sous stress, le jour d'un vrai incident.

❓ Combien de temps a duré la restauration ? Si la panne survient à 18h, quelles données sont perdues ? (On parle de **RTO** et de **RPO** : cherchez ces deux termes.)

❓ Vos sauvegardes sont sur le même disque que l'intranet. Citez deux incidents qui détruiraient à la fois l'intranet et ses sauvegardes. Que dit la règle du **3-2-1** ?

## 5.3 Un dépôt SFTP pour Transalp

Le transporteur Transalp dépose ses bons de livraison par **FTP**.

❓ Rappelez-vous la capture de la phase 2 : qu'est-ce qu'un FTP classique laisse passer en clair ? Pourquoi est-il aussi pénible à faire traverser un pare-feu ?

Remplacez-le par un **SFTP** (le transfert de fichiers de SSH) avec ces contraintes :

- un compte `transalp`, sans shell, membre d'un groupe `sftp-partenaires` ;
- les membres de ce groupe sont **enfermés** (`ChrootDirectory`) dans `/srv/sftp/<compte>/` et ne voient rien d'autre du serveur ;
- ils ne peuvent **que** transférer des fichiers (`ForceCommand internal-sftp`) : pas de shell, pas de tunnel ;
- Transalp écrit dans un sous-dossier `depot/` et y arrive directement à la connexion ;
- authentification **par clé** : générez sur votre poste une paire de clés « Transalp » qui joue le rôle du partenaire. Sa clé publique est déposée par l'administrateur dans `/etc/ssh/authorized_keys/transalp` (directive `AuthorizedKeysFile` du bloc `Match`) : le partenaire ne peut pas la modifier.

Écrivez tout cela dans `/etc/ssh/sshd_config.d/30-sftp-partenaires.conf`, dans un bloc `Match Group sftp-partenaires`. Puis, depuis votre poste :

```bash
sftp -i ~/.ssh/transalp transalp@192.168.56.50     # put, ls, cd ..
ssh  -i ~/.ssh/transalp transalp@192.168.56.50     # doit être refusé
```

❓ `sshd` refuse le chroot tant que `/srv/sftp/transalp` n'appartient pas à root et n'est modifiable que par lui. Pourquoi cette exigence ? Que pourrait faire le partenaire sinon ?

❓ Pourquoi la clé de Transalp n'est-elle pas dans `~transalp/.ssh/authorized_keys`, comme pour `alice` ?

::: encadre
**Jalon J3 · Sauvegarde et SFTP** — à valider avec le formateur

- `sauvegarde-intranet.timer` actif ; sauvegardes présentes dans `/var/backups/intranet/`, lisibles par root seul ;
- la restauration a été faite et la procédure est écrite dans le journal de bord ;
- `transalp` dépose un fichier en SFTP dans `depot/`, ne voit pas le reste du serveur, et n'obtient pas de shell.
:::

::: astuce
**Pour aller plus loin** : envoyez chaque sauvegarde **hors du serveur** (vers `proxy` au TP2, avec `rsync` ou `restic`), chiffrée. Faites lire les dépôts de Transalp à un groupe `logistique` (le service qui les traite) sans donner de droit d'écriture au partenaire sur leurs fichiers (bit `setgid`, ACL). Côté Ansible : créez les comptes SFTP des partenaires à partir d'une liste (boucle `loop`).
:::

# Annexe — Indices {.saut-page}

N'ouvrez un indice qu'après 10 minutes de recherche, et toujours dans l'ordre. Notez dans votre journal ceux que vous avez utilisés.

## 1.3 · netplan

1. `ls /etc/netplan/` : l'installateur y a écrit un fichier qui active DHCP sur chaque carte. En YAML, l'indentation compte, et les tabulations sont interdites.
2. Pour `enp0s8` : `dhcp4: false` et une liste `addresses:`. Pas de `routes` ni de passerelle sur cette carte : la sortie vers Internet passe par la carte NAT.
3. ```yaml
       enp0s8:
         dhcp4: false
         addresses: [192.168.56.50/24]
   ```
   Si `netplan try` se plaint des droits du fichier : `sudo chmod 600 /etc/netplan/*.yaml`.

## 2.4 · Un site par défaut qui refuse

1. Apache sert les requêtes dont le nom ne correspond à aucun `ServerName` avec le **premier** virtual host chargé, par ordre alphabétique.
2. D'où le nom `000-default.conf`. Gardez ce fichier, mais changez sa racine et son contrôle d'accès.
3. `DocumentRoot /var/www/vide` et un bloc `<Directory /var/www/vide> Require all denied </Directory>`.

## 3.2 · Le certificat du serveur

1. Trois étapes : `openssl genpkey` (la clé), `openssl req -new` (la demande), `openssl x509 -req` (la signature par la CA).
2. `openssl req` accepte `-addext "subjectAltName=DNS:…,DNS:…"`. À la signature, `openssl x509` **ne recopie pas** les extensions de la demande, sauf avec une option : cherchez dans `man openssl-x509` le mot `copy_extensions`.
3. `openssl x509 -req -in app.csr -CA ca.crt -CAkey ca.key -CAcreateserial -days 397 -sha256 -copy_extensions copy -out app.crt`

## 4.3 · Les droits de WordPress

1. Commencez par tout donner à root, puis ouvrez seulement ce qui est nécessaire.
2. `chown -R root:root`, puis `chown -R www-data` sur `uploads/` seulement (créez-le s'il n'existe pas). Pour `wp-config.php` : `chown root:www-data` et `chmod 640`.
3. Si l'installation dans le navigateur dit qu'elle ne peut pas écrire `wp-config.php` : c'est normal, et c'est pour cela qu'on l'a créé à la main. Pour `uploads/` : un bloc `<Directory …/wp-content/uploads>` contenant `<FilesMatch "\.php$">` et `Require all denied`.

## 4.4 · Un virtual host sur 127.0.0.1

1. Un virtual host n'écoute que sur les ports déclarés par une directive `Listen`.
2. `Listen 127.0.0.1:8081` peut se placer en tête du fichier du site, puis `<VirtualHost 127.0.0.1:8081>`.
3. Dans ce virtual host : `Include /etc/phpmyadmin/apache.conf`. Et `sudo a2disconf phpmyadmin`.

## 5.3 · Le chroot SFTP

1. `/srv/sftp/transalp` : `root:root`, droits `755`. `depot/` : propriétaire `transalp`.
2. `internal-sftp` accepte l'option `-d` pour choisir le dossier de départ, relatif au chroot.
3. Les erreurs de `sshd` sont dans `journalctl -u ssh` : « bad ownership or modes for chroot directory » veut dire que l'étape 1 n'est pas respectée. Pour voir la configuration appliquée à un compte précis : `sudo sshd -T -C user=transalp,host=poste,addr=192.168.56.1` ; vérifiez aussi qu'`alice` n'est pas touchée (`user=alice`).

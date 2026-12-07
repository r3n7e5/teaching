---
title: "TP 1 — Le serveur d'application · Corrigé"
sous-titre: "Corrigé formateur"
numerotation: false
---

::: attention
Document formateur : ne pas distribuer. Les **kits de rattrapage** de chaque phase se donnent au point de synchronisation suivant aux étudiants bloqués (ils perdent le jalon, pas la suite du TP).
:::

# Avant le jour 1

Aucune VM à préparer pour les TP : chaque étudiant installe `app` en phase 1, puis clone `proxy` au TP2. À annoncer **une semaine avant** :

- télécharger l'**ISO Ubuntu Server 26.04 LTS** (`amd64`, ou `arm64` sur Mac à puce Apple) : environ 3 Go, impossible à vingt sur le wifi de l'école. Prévoir 2 ou 3 clés USB de secours avec les deux ISO ;
- VirtualBox à jour, avec un réseau privé hôte en `192.168.56.1` (`vboxnet0` / *VirtualBox Host-Only Ethernet Adapter*) ;
- environ 30 Go libres sur le disque.

Les VM de l'**épreuve**, elles, restent fournies (à préparer à partir des scripts de `modules/linux1/vm/`, adaptés).

# Phase 1 — Installer le serveur

## Corrigé

Réglages VirtualBox et écrans de l'installateur : ceux du sujet. Après l'installation, VM passée à 1 Go et 1 processeur.

```yaml
# /etc/netplan/50-cloud-init.yaml (nom à vérifier sur l'image 26.04)
network:
  version: 2
  ethernets:
    enp0s3:
      dhcp4: true
    enp0s8:
      dhcp4: false
      addresses: [192.168.56.50/24]
```

```bash
sudo netplan try          # Entrée pour confirmer avant 120 s
ip -br address            # enp0s8 en 192.168.56.50/24
```

```bash
# 1.4 — sur le poste, puis sur app
ssh-copy-id -i ~/.ssh/id_ed25519.pub alice@192.168.56.50     # ou la variante PowerShell du sujet
```

```text
# ~/.ssh/config
Host app
    HostName 192.168.56.50
    User alice
```

```bash
# app : /etc/ssh/sshd_config.d/10-durcissement.conf
PermitRootLogin no
PasswordAuthentication no
KbdInteractiveAuthentication no
```

```text
# ~/.ssh/config
Host app
    HostName 192.168.56.50
    User alice
```

À VÉRIFIER sur l'image 26.04 : nom du fichier netplan écrit par l'installateur, et désactivation par l'installateur de la configuration réseau de `cloud-init` (sinon, au redémarrage, `cloud-init` peut réécrire le fichier : créer `/etc/cloud/cloud.cfg.d/99-disable-network-config.cfg` avec `network: {config: disabled}`). Mémoire minimale de l'installateur (2 Go conseillés, comme pour Linux 1).

## Réponses attendues

- **LVM** : les volumes logiques s'agrandissent à chaud (`lvextend -r`), se répartissent sur plusieurs disques, permettent des instantanés (sauvegarde cohérente). L'installateur d'Ubuntu ne donne à `ubuntu-lv` qu'**environ la moitié** du groupe (`sudo vgs`, colonne `VFree`) : la réserve sert à agrandir `/` le jour où il se remplit, ou à créer un volume dédié (`/var/lib/mysql`, `/var/backups`), sans arrêter le serveur.
- **Console plutôt que SSH** : changer l'adresse de la carte par laquelle on est connecté coupe la session ; si la configuration est fausse, on ne peut plus revenir. **`netplan try`** applique, puis attend une confirmation : sans confirmation (parce qu'on a perdu la main), il **revient tout seul** à l'ancienne configuration après 120 s.
- **NAT en DHCP** : c'est la carte de sortie vers Internet ; personne ne vient joindre la VM par elle, et VirtualBox lui donne toujours la même adresse (`10.0.2.15`).
- **Réservation DHCP** : toutes les adresses sont gérées **à un seul endroit** (le serveur DHCP, souvent couplé à l'outil de gestion des adresses, IPAM) : changer une adresse, le DNS ou la passerelle d'un serveur ne demande pas de s'y connecter, et on évite les doublons. C'est aussi le fonctionnement du cloud. Restent en **statique** les serveurs dont dépend le réseau : le serveur DHCP lui-même, les DNS, les passerelles et pare-feu, souvent les contrôleurs de domaine. Ils ne peuvent pas attendre un bail d'un service qu'ils rendent, ou qui dépend d'eux. Dans le module, on garde le DHCP de VirtualBox et une adresse statique pour `app`, qui sera aussi le DNS de Valtorine.

## Pièges fréquents

- Installation automatisée de VirtualBox non désactivée : compte `vboxuser`, mauvais clavier, pas d'OpenSSH.
- Variante *minimized* choisie : pas de `man`, pas de `vim`.
- Indentation YAML faite avec des tabulations, ou `addresses` sans le masque `/24`.
- Passerelle (`routes`, `gateway4`) ajoutée sur `enp0s8` : deux routes par défaut, Internet ne répond plus.
- Mac à puce Apple : ISO `amd64` qui ne démarre pas ; cartes nommées autrement (`enp0s1`, `enp0s2`…).

## Kit de rattrapage

Le fichier netplan ci-dessus. Pour un étudiant dont l'installation a échoué : une VM installée de secours (`.ova`) sur clé USB.

# Phase 2 — Apache et virtual hosts

## Corrigé

```bash
# 2.1 à 2.3
sudo apt install apache2
sudo mkdir -p /var/www/www.valtorine.internal
echo '<h1>Valtorine — matériel outdoor</h1>' | sudo tee /var/www/www.valtorine.internal/index.html
sudo a2ensite www.valtorine.internal
sudo apache2ctl configtest && sudo systemctl reload apache2
```

```apache
# /etc/apache2/sites-available/www.valtorine.internal.conf — état de fin de phase 2
<VirtualHost *:80>
    ServerName www.valtorine.internal
    DocumentRoot /var/www/www.valtorine.internal
    ErrorLog ${APACHE_LOG_DIR}/www.valtorine.internal-error.log
    CustomLog ${APACHE_LOG_DIR}/www.valtorine.internal-access.log combined

    <Directory /var/www/www.valtorine.internal>
        Options -Indexes
    </Directory>

    <Location /tarifs/>
        AuthType Basic
        AuthName "Valtorine - espace commercial"
        AuthUserFile /etc/apache2/htpasswd-valtorine
        Require valid-user
    </Location>
</VirtualHost>
```

```apache
# /etc/apache2/sites-available/000-default.conf — 2.4
<VirtualHost *:80>
    DocumentRoot /var/www/vide
    <Directory /var/www/vide>
        Require all denied
    </Directory>
    ErrorLog ${APACHE_LOG_DIR}/error.log
    CustomLog ${APACHE_LOG_DIR}/access.log combined
</VirtualHost>
```

```bash
sudo mkdir -p /var/www/vide
# 2.5 — /etc/apache2/conf-available/security.conf (déjà activé) : modifier les valeurs
#   ServerTokens Prod
#   ServerSignature Off
#   TraceEnable Off
# 2.6
sudo htpasswd -c /etc/apache2/htpasswd-valtorine commercial
sudo chown root:www-data /etc/apache2/htpasswd-valtorine && sudo chmod 640 /etc/apache2/htpasswd-valtorine
sudo mkdir /var/www/www.valtorine.internal/tarifs
```

## Réponses attendues

- **Dossiers** : `*-available` contient tout ce qui *peut* être chargé, `*-enabled` des **liens symboliques** vers ce qui l'est. `a2ensite`, `a2enmod`, `a2enconf` créent ces liens, `a2dis*` les retirent : rien n'est modifié dans le contenu, on active et désactive sans perdre la configuration.
- **Codes HTTP** : 200 page servie · 301 redirection HTTP vers HTTPS (phase 3) · 302 `wp-admin` vers la page de connexion de WordPress · 401 `/tarifs/` sans mot de passe · 403 site par défaut, `docs/` sans listage · 404 `/n-existe-pas` · 500 erreur PHP ou directive invalide dans la configuration · 502 et 503 : backend absent (503 quand `php-fpm` est arrêté, 502 côté nginx au TP2).
- **`.internal`** : réservé par l'ICANN en 2024 pour les usages privés, il ne sera jamais délégué sur Internet. `.lan` n'est réservé par personne. `.local` est réservé au **mDNS** (Bonjour, Avahi) : le poste interroge le réseau local en multicast au lieu du DNS, d'où des résolutions lentes ou fausses. En entreprise, on prend aussi un sous-domaine d'un domaine qu'on possède (`corp.valtorine.fr`).
- **Virtual hosts par nom** : le navigateur envoie le nom demandé dans l'en-tête `Host` ; Apache le compare aux `ServerName` / `ServerAlias`. `curl -H "Host: www.valtorine.internal" http://192.168.56.50` renvoie le site vitrine.
- **Site par défaut** : la page « Apache2 Default Page » d'Ubuntu révèle le serveur, la distribution et l'arborescence de configuration. Les robots balaient par adresse IP : ils ne doivent rien obtenir.
- **En-tête `Server`** : `Apache/2.4.x (Ubuntu)` avant, `Apache` après. Masquer la version ne corrige aucune faille, mais retire au balayage automatique le moyen de cibler une version vulnérable : on n'aide pas l'attaquant.
- **`.htaccess`** : performance, car Apache doit chercher un `.htaccess` dans chaque dossier du chemin, à chaque requête. Sécurité : quiconque peut écrire dans la racine du site (une application vulnérable, un dépôt de fichiers) peut modifier la configuration du serveur. La configuration doit rester dans `/etc/apache2`, sous le contrôle de root.
- **Basic en clair** : l'en-tête `Authorization: Basic Y29tbWVyY2lhbDp…` est un simple encodage base64 de `identifiant:motdepasse`. N'importe qui sur le chemin (wifi public, poste compromis du même réseau, équipement intermédiaire) le lit.

## Pièges fréquents

- Fichier de site sans l'extension `.conf` : `a2ensite` ne le trouve pas.
- `reload` sans `configtest` : une faute de frappe arrête Apache au prochain `restart`.
- Fichier `hosts` du poste enregistré en `hosts.txt` par le Bloc-notes, ou édité sans les droits d'administrateur.
- `Options -Indexes` placé dans le mauvais bloc `<Directory>` : `apache2.conf` d'Ubuntu contient `Options Indexes FollowSymLinks` pour `/var/www/` ; le bloc du site, plus précis, l'emporte.
- `htpasswd -c` relancé pour un deuxième compte : `-c` **écrase** le fichier.

## Kit de rattrapage

Le fichier du site et `000-default.conf` ci-dessus, et les trois lignes de `security.conf`.

# Phase 3 — HTTPS avec l'autorité de Valtorine

## Corrigé

```bash
sudo -i
mkdir -m 700 /root/pki && cd /root/pki
openssl genpkey -algorithm EC -pkeyopt ec_paramgen_curve:P-256 -out ca.key && chmod 400 ca.key
openssl req -x509 -new -key ca.key -sha256 -days 3650 \
    -subj "/O=Valtorine/CN=Valtorine - CA racine" -out ca.crt

# 3.2 — le serveur
openssl genpkey -algorithm EC -pkeyopt ec_paramgen_curve:P-256 -out app.key
openssl req -new -key app.key -subj "/O=Valtorine/CN=www.valtorine.internal" \
    -addext "subjectAltName=DNS:www.valtorine.internal,DNS:intranet.valtorine.internal" -out app.csr
openssl x509 -req -in app.csr -CA ca.crt -CAkey ca.key -CAcreateserial \
    -days 397 -sha256 -copy_extensions copy -out app.crt
openssl verify -CAfile ca.crt app.crt
install -o root -g root -m 600 app.key /etc/ssl/private/app.key
install -o root -g root -m 644 app.crt /etc/ssl/certs/app.crt

# 3.4 — app fait confiance à sa CA ; copie pour scp vers le poste
install -m 644 ca.crt /usr/local/share/ca-certificates/valtorine-ca.crt && update-ca-certificates
install -o alice -m 644 ca.crt /home/alice/valtorine-ca.crt
```

```apache
# /etc/apache2/conf-available/tls-valtorine.conf — a2enconf tls-valtorine
# Profil « Intermediate » de ssl-config.mozilla.org
SSLProtocol             -all +TLSv1.2 +TLSv1.3
SSLCipherSuite          ECDHE-ECDSA-AES128-GCM-SHA256:ECDHE-RSA-AES128-GCM-SHA256:ECDHE-ECDSA-AES256-GCM-SHA384:ECDHE-RSA-AES256-GCM-SHA384:ECDHE-ECDSA-CHACHA20-POLY1305:ECDHE-RSA-CHACHA20-POLY1305
SSLHonorCipherOrder     off
SSLSessionTickets       off
```

```apache
# /etc/apache2/sites-available/www.valtorine.internal.conf — état final
<VirtualHost *:80>
    ServerName www.valtorine.internal
    Redirect permanent / https://www.valtorine.internal/
</VirtualHost>

<VirtualHost *:443>
    ServerName www.valtorine.internal
    DocumentRoot /var/www/www.valtorine.internal
    ErrorLog ${APACHE_LOG_DIR}/www.valtorine.internal-error.log
    CustomLog ${APACHE_LOG_DIR}/www.valtorine.internal-access.log combined

    SSLEngine on
    SSLCertificateFile    /etc/ssl/certs/app.crt
    SSLCertificateKeyFile /etc/ssl/private/app.key
    Header always set Strict-Transport-Security "max-age=63072000"

    <Directory /var/www/www.valtorine.internal>
        Options -Indexes
    </Directory>

    <Location /tarifs/>
        AuthType Basic
        AuthName "Valtorine - espace commercial"
        AuthUserFile /etc/apache2/htpasswd-valtorine
        Require valid-user
    </Location>
</VirtualHost>
```

```bash
sudo a2enmod ssl headers && sudo a2enconf tls-valtorine
sudo apache2ctl configtest && sudo systemctl reload apache2
```

À VÉRIFIER sur l'image 26.04 : `openssl req -x509` ajoute bien les extensions `v3_ca` d'`/etc/ssl/openssl.cnf` (`basicConstraints = critical, CA:true`), et `openssl x509 -copy_extensions` est disponible (OpenSSL ≥ 3.0).

## Réponses attendues

- **Émetteur et sujet** : identiques, puisque le certificat est autosigné. Ce qui en fait une autorité : `X509v3 Basic Constraints: critical, CA:TRUE`, avec `Key Usage: Certificate Sign, CRL Sign` le cas échéant.
- **Vol de la clé de la CA** : l'attaquant fabrique un certificat valide pour **n'importe quel nom**, accepté par tous les postes de Valtorine : faux intranet, interception du trafic (homme du milieu). En entreprise, la CA racine est **hors ligne** (machine éteinte, coffre, HSM) et ne signe que des CA intermédiaires ; les certificats de serveurs sont émis par l'intermédiaire, souvent par une CA d'entreprise (AD CS, step-ca, Vault).
- **CN ignoré** : le CN est un champ libre, ambigu (un seul nom, pas de type). Le `subjectAltName` liste des noms typés (DNS, IP) : c'est la norme depuis 2000 (RFC 2818), et les navigateurs n'acceptent plus que lui depuis 2017.
- **Durées raccourcies** (CA/Browser Forum, vote SC-081 de 2025 : 200 jours en mars 2026, 100 en 2027, 47 en 2029) : la révocation fonctionne mal en pratique, donc une durée courte limite la fenêtre d'usage d'une clé volée ou d'un certificat mal émis. Conséquence : **impossible de renouveler à la main**, tout doit être automatisé (ACME, certbot, Ansible). La CA interne n'est pas soumise à ces règles, mais la bonne pratique s'applique.
- **SNI** : le nom du site est envoyé **en clair** au début de la poignée de main TLS, avant tout échange HTTP. Sans lui, le serveur ne sait pas quel certificat présenter : il donne celui du premier virtual host en `:443`, et le navigateur alerte si le nom ne correspond pas. Ici, les deux noms sont dans le même certificat, donc la différence se voit surtout dans `apache2ctl -S`.
- **Capture sur 443** : les données sont illisibles, mais le **nom du site** reste visible dans le *ClientHello* (SNI). C'est ce que filtrent les pare-feu « de nouvelle génération » ; ECH (*Encrypted Client Hello*) commence à le chiffrer.
- **Confiance dans la CA** : sans contrainte, **tous les sites, y compris `google.com`** et la banque de l'étudiant. Le risque est celui du vol de la clé (voir plus haut), mais aussi de l'usage légitime : les proxys d'entreprise qui inspectent le HTTPS reposent exactement sur ce mécanisme. Parade : l'extension **Name Constraints** (piste « pour aller plus loin »).

## Pièges fréquents

- `chmod 400 ca.key` oublié, ou `/root/pki` créé sans `-m 700`.
- Signature sans `-copy_extensions copy` : le certificat n'a pas de SAN, le navigateur le refuse alors que `openssl verify` dit `OK`.
- Certificat importé dans le magasin *Personnel* de Windows au lieu des *Autorités racines de confiance* ; Firefox, qui a son propre magasin, alerte toujours.
- La redirection 80 → 443 oubliée sur l'un des deux sites, ou le bloc `<Location /tarifs/>` laissé dans le virtual host `:80`.
- Test de TLS 1.1 avec `openssl s_client -tls1_1` : OpenSSL 3 le refuse côté client, quel que soit le serveur. D'où `nmap --script ssl-enum-ciphers`.

## Kit de rattrapage

Les commandes `openssl` et les deux fichiers Apache ci-dessus.

# Phase 4 — L'intranet

## Corrigé

```bash
sudo apt install mariadb-server
sudo mariadb
```

```sql
CREATE DATABASE intranet CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER 'wp_intranet'@'localhost' IDENTIFIED BY 'Un-mot-de-passe-long-et-unique';
GRANT ALL PRIVILEGES ON intranet.* TO 'wp_intranet'@'localhost';
SHOW GRANTS FOR 'wp_intranet'@'localhost';
```

```bash
# 4.2 — PHP-FPM (version de PHP de la 26.04 : À VÉRIFIER, d'où les jokers)
sudo apt install php-fpm php-mysql php-xml php-mbstring php-curl php-zip php-gd php-intl
sudo a2enmod proxy_fcgi setenvif
sudo a2enconf "$(basename /etc/apache2/conf-available/php*-fpm.conf .conf)"
sudo systemctl reload apache2

# 4.3 — WordPress
cd /tmp
wget https://wordpress.org/latest.tar.gz https://wordpress.org/latest.tar.gz.sha1
echo "$(cat latest.tar.gz.sha1)  latest.tar.gz" | sha1sum -c
tar -xzf latest.tar.gz
sudo mv wordpress /var/www/intranet.valtorine.internal
cd /var/www/intranet.valtorine.internal
sudo chown -R root:root .
sudo find . -type d -exec chmod 755 {} + && sudo find . -type f -exec chmod 644 {} +
sudo mkdir -p wp-content/uploads && sudo chown -R www-data:www-data wp-content/uploads
sudo cp wp-config-sample.php wp-config.php
sudo chown root:www-data wp-config.php && sudo chmod 640 wp-config.php
sudo vim wp-config.php      # DB_NAME, DB_USER, DB_PASSWORD, DB_HOST=localhost, clés uniques,
                            # et define('DISALLOW_FILE_EDIT', true);
sudo a2ensite intranet.valtorine.internal && sudo apache2ctl configtest && sudo systemctl reload apache2
```

```apache
# /etc/apache2/sites-available/intranet.valtorine.internal.conf
<VirtualHost *:80>
    ServerName intranet.valtorine.internal
    Redirect permanent / https://intranet.valtorine.internal/
</VirtualHost>

<VirtualHost *:443>
    ServerName intranet.valtorine.internal
    DocumentRoot /var/www/intranet.valtorine.internal
    ErrorLog ${APACHE_LOG_DIR}/intranet.valtorine.internal-error.log
    CustomLog ${APACHE_LOG_DIR}/intranet.valtorine.internal-access.log combined

    SSLEngine on
    SSLCertificateFile    /etc/ssl/certs/app.crt
    SSLCertificateKeyFile /etc/ssl/private/app.key
    Header always set Strict-Transport-Security "max-age=63072000"

    <Directory /var/www/intranet.valtorine.internal>
        Options -Indexes +FollowSymLinks
        FallbackResource /index.php        # « jolis » permaliens sans .htaccess
    </Directory>

    <Directory /var/www/intranet.valtorine.internal/wp-content/uploads>
        <FilesMatch "\.php$">
            Require all denied
        </FilesMatch>
    </Directory>
</VirtualHost>
```

```bash
# 4.4 — phpMyAdmin
sudo apt install phpmyadmin          # apache2 (espace), dbconfig-common : oui
sudo a2disconf phpmyadmin
```

```apache
# /etc/apache2/sites-available/phpmyadmin-local.conf — a2ensite phpmyadmin-local
Listen 127.0.0.1:8081

<VirtualHost 127.0.0.1:8081>
    Include /etc/phpmyadmin/apache.conf
    ErrorLog ${APACHE_LOG_DIR}/phpmyadmin-error.log
    CustomLog ${APACHE_LOG_DIR}/phpmyadmin-access.log combined
</VirtualHost>
```

```bash
sudo ss -tlnp | grep 8081            # 127.0.0.1:8081 seulement
ssh -N -L 8081:127.0.0.1:8081 app    # sur le poste
```

## Réponses attendues

- **MariaDB** écoute sur `127.0.0.1:3306` (`bind-address` dans `/etc/mysql/mariadb.conf.d/50-server.cnf`) : la base n'est joignable que depuis le serveur, ce qui suffit à une application installée sur la même machine. On ouvrira le réseau seulement si l'application est ailleurs, et pour elle seule.
- **Compte `root` de MariaDB** : `IDENTIFIED VIA mysql_native_password USING 'invalid' OR unix_socket`. Le mot de passe est invalide ; seule l'authentification **par socket Unix** fonctionne : MariaDB demande au noyau quel utilisateur système se connecte, et accepte s'il s'appelle `root`. D'où `sudo mariadb` sans mot de passe, et aucun mot de passe d'administration à stocker ni à voler.
- **`SHOW DATABASES`** avec `wp_intranet` : `information_schema` et `intranet` seulement.
- **`phpinfo()`** : version de PHP (8.x, À VÉRIFIER sur la 26.04), *Server API* : `FPM/FastCGI`. Processus `php-fpm` : le maître en root, les *workers* en `www-data` (pool `www`). La page révèle versions, chemins, modules et variables d'environnement : une mine pour un attaquant, à ne jamais laisser en ligne.
- **FPM contre `mod_php`** : PHP tourne hors d'Apache, ce qui permet le MPM `event`, plus économe ; surtout, **un pool par application, chacun sous son propre compte** : une application compromise ne lit pas les fichiers de l'autre. On peut aussi redémarrer ou limiter PHP sans toucher à Apache.
- **`chown -R www-data`** : une faille de l'application (extension vulnérable, envoi de fichier) permet alors de **réécrire le code** du site, d'y cacher une porte dérobée persistante, de modifier `wp-config.php`. Le prix : WordPress ne peut plus s'installer d'extension ni se mettre à jour seul. Les mises à jour passent par l'administrateur (WP-CLI, Ansible) : c'est le modèle normal en production.
- **Pas de PHP dans `uploads/`** : un attaquant qui contourne le filtre d'envoi dépose `photo.php` (un *webshell*) puis l'appelle par son URL : exécution de code sur le serveur. Interdire l'exécution dans le seul dossier où `www-data` peut écrire casse cette chaîne : **on n'est jamais à la fois inscriptible et exécutable**.
- **phpMyAdmin** : `/etc/apache2/conf-enabled/phpmyadmin.conf` déclare un `Alias /phpmyadmin` **global**, donc présent sur tous les virtual hosts, y compris en HTTP. phpMyAdmin a un long historique de failles (CVE) et attire les robots : il ne doit pas être exposé.
- **Bases visibles** : `information_schema` et `intranet`. **`root` refusé** : phpMyAdmin se connecte par le socket sous le compte `www-data`, et `unix_socket` refuse puisque ce n'est pas `root`. Ce n'est pas un problème, c'est voulu : aucun accès super-administrateur à la base par le web.
- **Le tunnel** : le trafic entre le poste et `app` est chiffré par SSH ; seul le dernier tronçon, sur la boucle locale de `app`, est en HTTP, et il ne sort pas de la machine.

## Pièges fréquents

- `apt install php` : le métapaquet installe **`libapache2-mod-php`** et repasse Apache en MPM `prefork`. Vérifier `apache2ctl -M | grep -E 'php|mpm'`.
- Base créée avec `'wp_intranet'@'%'` : connexion autorisée depuis n'importe où, si un jour MariaDB écoute sur le réseau.
- `wp-config.php` lisible par tous (`644`) : le mot de passe de la base est lisible par n'importe quel compte du serveur.
- Permaliens en erreur 404 : `AllowOverride None` empêche le `.htaccess` de WordPress ; `FallbackResource /index.php` le remplace.
- `Listen 127.0.0.1:8081` placé dans `ports.conf` **et** dans le site : Apache refuse de démarrer (« Address already in use »).

## Kit de rattrapage

Les requêtes SQL, les commandes et les deux fichiers Apache ci-dessus.

# Phase 5 — Sauvegarder, restaurer, échanger

## Corrigé

```bash
#!/usr/bin/env bash
# /usr/local/sbin/sauvegarde-intranet.sh — chmod 750, root:root
set -euo pipefail
umask 077

DEST=/var/backups/intranet
SITE=/var/www/intranet.valtorine.internal
HORODATAGE=$(date +%F-%H%M)

mkdir -p "$DEST"

mariadb-dump --single-transaction --routines --triggers intranet \
    | gzip > "$DEST/intranet-base-$HORODATAGE.sql.gz"
tar -czf "$DEST/intranet-fichiers-$HORODATAGE.tar.gz" -C "$SITE" wp-content/uploads wp-config.php
find "$DEST" -type f -mtime +7 -delete

echo "Sauvegarde ${HORODATAGE} terminée"
```

```ini
# /etc/systemd/system/sauvegarde-intranet.service
[Unit]
Description=Sauvegarde de l'intranet (base et fichiers)

[Service]
Type=oneshot
ExecStart=/usr/local/sbin/sauvegarde-intranet.sh
```

```ini
# /etc/systemd/system/sauvegarde-intranet.timer
[Unit]
Description=Sauvegarde quotidienne de l'intranet

[Timer]
OnCalendar=*-*-* 02:00:00
Persistent=true

[Install]
WantedBy=timers.target
```

```bash
sudo systemctl daemon-reload
sudo systemctl enable --now sauvegarde-intranet.timer
sudo systemctl start sauvegarde-intranet.service
ls -l /var/backups/intranet/

# 5.2 — restauration
sudo mariadb -e "CREATE DATABASE intranet CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
zcat /var/backups/intranet/intranet-base-<horodatage>.sql.gz | sudo mariadb intranet
sudo tar -xzf /var/backups/intranet/intranet-fichiers-<horodatage>.tar.gz \
     -C /var/www/intranet.valtorine.internal
```

```bash
# 5.3 — SFTP pour Transalp
sudo groupadd sftp-partenaires
sudo useradd --no-create-home --home-dir /srv/sftp/transalp --shell /usr/sbin/nologin \
     -G sftp-partenaires transalp
sudo mkdir -p /srv/sftp/transalp/depot
sudo chown root:root /srv/sftp /srv/sftp/transalp && sudo chmod 755 /srv/sftp /srv/sftp/transalp
sudo chown transalp:transalp /srv/sftp/transalp/depot && sudo chmod 750 /srv/sftp/transalp/depot
sudo mkdir -p /etc/ssh/authorized_keys
sudo install -o root -g root -m 644 /tmp/transalp.pub /etc/ssh/authorized_keys/transalp
```

```text
# /etc/ssh/sshd_config.d/30-sftp-partenaires.conf
Match Group sftp-partenaires
    ChrootDirectory /srv/sftp/%u
    ForceCommand internal-sftp -d /depot
    AuthorizedKeysFile /etc/ssh/authorized_keys/%u
    AllowTcpForwarding no
    AllowAgentForwarding no
    X11Forwarding no
    PermitTTY no
```

```bash
sudo sshd -t
sudo sshd -T -C user=transalp,host=poste,addr=192.168.56.1 | grep -Ei 'chroot|forcecommand|authorizedkeys'
sudo sshd -T -C user=alice,host=poste,addr=192.168.56.1    | grep -Ei 'chroot|forcecommand'   # rien
sudo systemctl reload ssh
```

À VÉRIFIER sur l'image 26.04 : `sshd_config` d'Ubuntu inclut `sshd_config.d/*.conf` **en tête de fichier**. Vérifier qu'un bloc `Match` dans un fichier inclus s'arrête bien à la fin de ce fichier et n'absorbe pas les directives qui suivent (`sshd -t` signalerait par exemple « Directive 'UsePAM' is not allowed within a Match block »). Sinon, placer le bloc à la fin de `/etc/ssh/sshd_config` et corriger le sujet.

## Réponses attendues

- **`--single-transaction`** : l'export se fait dans une seule transaction, donc une image **cohérente** de la base à un instant donné, sans verrouiller les tables (InnoDB) : l'intranet reste utilisable pendant la sauvegarde.
- **Aucun mot de passe** : le script tourne en root, et `mariadb-dump` s'authentifie par `unix_socket`. Un mot de passe dans le script ou dans un `~/.my.cnf` serait lisible par quiconque lit le fichier (sauvegarde du dossier `/usr/local`, erreur de droits, dépôt git) et devrait être changé partout à chaque rotation.
- **RTO** (*Recovery Time Objective*) : la durée de la restauration mesurée, quelques minutes ici. **RPO** (*Recovery Point Objective*) : les données perdues. Avec une sauvegarde à 2h et une panne à 18h, on perd **16 heures** de travail. Si c'est trop, on sauvegarde plus souvent, ou on réplique la base.
- **Même disque** : panne du disque ou du serveur, rançongiciel (qui chiffre aussi `/var/backups`), erreur humaine (`rm -rf`, VM supprimée), compromission (l'attaquant efface les sauvegardes avant d'agir). **3-2-1** : 3 copies des données, sur 2 supports différents, dont 1 hors site. On ajoute aujourd'hui 1 copie hors ligne ou immuable et 0 erreur à la restauration testée (3-2-1-1-0).
- **FTP** : identifiants **et** fichiers en clair (comme le Basic de la phase 2). Deux connexions, contrôle sur le port 21 et données sur un port négocié (mode actif ou passif) : le pare-feu doit ouvrir une plage de ports ou comprendre le protocole. SFTP passe dans la seule connexion SSH, chiffrée, sur le port 22.
- **Chroot appartenant à root** : un utilisateur qui peut écrire à la racine de sa prison peut y créer un faux `/etc` ou des liens vers des programmes `setuid`, et tromper un programme lancé en root dans la prison : c'est la technique classique d'évasion de chroot. `sshd` refuse donc de démarrer la session si le chemin n'est pas à root et non modifiable par d'autres (« bad ownership or modes for chroot directory »).
- **Clé hors du compte** : si la clé était dans un dossier que le partenaire peut atteindre, il pourrait ajouter des clés (pour un tiers, pour un sous-traitant) sans que Valtorine le sache. Avec `/etc/ssh/authorized_keys/%u` à root, **seul l'administrateur décide** qui entre, et retirer un partenaire revient à supprimer un fichier.

## Pièges fréquents

- `zcat … | mariadb intranet` alors que la base n'existe plus : « Unknown database ». Il faut la recréer d'abord. Les droits de `wp_intranet` survivent au `DROP DATABASE` (ils sont attachés au nom de la base).
- Restauration des fichiers sous un compte autre que root : propriétaires perdus, `uploads/` n'est plus modifiable par `www-data`.
- `find -mtime +7 -delete` lancé dans le mauvais dossier (variable vide) : `set -u` protège de ce cas.
- `/srv/sftp` créé par `mkdir -p` avec un `umask` restrictif ou par `alice` : `sshd` refuse le chroot.
- `useradd -m` : crée un dossier personnel, qui n'a rien à faire là.
- Le compte `transalp` a un mot de passe verrouillé (`!`) : avec `UsePAM yes` (Ubuntu), l'authentification par clé fonctionne quand même. Ne pas lui donner de mot de passe.

## Kit de rattrapage

Le script, les deux unités et la configuration SFTP ci-dessus.

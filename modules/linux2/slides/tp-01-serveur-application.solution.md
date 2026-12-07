---
marp: true
theme: eliden
paginate: true
title: "TP 1 — Le serveur d'application : correction"
lang: fr-FR
---

<!-- _class: titre -->
<!-- _paginate: skip -->

### Correction

# TP 1 — Le serveur d'application

**Renan DARCEL**

<!--
Deck formateur, à projeter : jamais distribué (suffixe .solution, exclu de l'archive étudiant).
Une partie par phase, à projeter au point de synchronisation suivant. Le détail complet est dans tp-01-serveur-application.solution.md.
-->

---

<!-- _class: chapitre -->

### 01

# Installer le serveur

---

## cat /etc/netplan/50-cloud-init.yaml

```yaml
network:
  version: 2
  ethernets:
    enp0s3:
      dhcp4: true          # NAT : sortie vers Internet
    enp0s8:
      dhcp4: false
      addresses: [192.168.56.50/24]   # pas de passerelle ici
```

```bash
sudo netplan try        # Entrée pour confirmer avant 120 s
ip -br address
```

<!--
Nom du fichier : à vérifier sur l'image 26.04.
Si cloud-init réécrit le fichier au redémarrage : /etc/cloud/cloud.cfg.d/99-disable-network-config.cfg avec network: {config: disabled}.
-->

---

## sudo vgs

| Question | Réponse |
|---|---|
| Pourquoi LVM ? | agrandir `/` **à chaud**, ajouter un volume dédié ; l'installateur laisse ~50 % libre dans le groupe |
| Pourquoi la console ? | changer l'adresse de sa propre connexion coupe la session |
| `netplan try` ? | **revient tout seul** à l'ancienne configuration sans confirmation |
| NAT en DHCP ? | carte de sortie, personne ne vient par elle ; toujours `10.0.2.15` |
| Réservation DHCP ? | tout géré **à un seul endroit** ; restent statiques : DHCP, DNS, passerelles |

---

## sudo sshd -T | grep -i password

```text
PermitRootLogin no
PasswordAuthentication no
KbdInteractiveAuthentication no
```

```bash
sudo sshd -t && sudo systemctl reload ssh
ssh -o PubkeyAuthentication=no app      # Permission denied (publickey)
```

**Pièges** : installation automatisée de VirtualBox (compte `vboxuser`, QWERTY, pas d'OpenSSH) · variante *minimized* · tabulations dans le YAML · passerelle sur `enp0s8`.

---

<!-- _class: chapitre -->

### 02

# Apache et virtual hosts

---

## ls -l /etc/apache2/sites-enabled/

- `*-available` : tout ce qui **peut** être chargé
- `*-enabled` : des **liens symboliques** vers ce qui l'est
- `a2ensite`, `a2enmod`, `a2enconf` créent les liens ; `a2dis*` les retirent

```bash
sudo a2ensite www.valtorine.internal
sudo apache2ctl configtest && sudo systemctl reload apache2
curl -H "Host: www.valtorine.internal" http://192.168.56.50
```

<!--
Virtual hosts par nom : le navigateur envoie le nom dans l'en-tête Host, Apache le compare aux ServerName.
Piège : fichier sans l'extension .conf, a2ensite ne le trouve pas.
-->

---

## a2ensite www.valtorine.internal

```apache
<VirtualHost *:80>
    ServerName www.valtorine.internal
    DocumentRoot /var/www/www.valtorine.internal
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

<!--
Plus les journaux propres au site : ErrorLog ${APACHE_LOG_DIR}/www.valtorine.internal-error.log et CustomLog …-access.log combined.
Piège : Options -Indexes dans le mauvais bloc ; apache2.conf contient Options Indexes pour /var/www/, le bloc du site, plus précis, l'emporte.
-->

---

## cat sites-available/000-default.conf

```apache
<VirtualHost *:80>
    DocumentRoot /var/www/vide
    <Directory /var/www/vide>
        Require all denied
    </Directory>
</VirtualHost>
```

```text
# /etc/apache2/conf-available/security.conf
ServerTokens Prod
ServerSignature Off
TraceEnable Off
```

Le **premier** virtual host chargé répond aux noms inconnus : d'où `000-`.

<!--
En-tête Server : Apache/2.4.x (Ubuntu) avant, Apache après.
Masquer la version ne corrige aucune faille : on retire au balayage automatique le moyen de cibler une version vulnérable.
-->

---

## sudo tcpdump -i enp0s8 -A -l port 80

```text
Authorization: Basic Y29tbWVyY2lhbDpUYXJpZnMyMDI2
```

```bash
echo Y29tbWVyY2lhbDpUYXJpZnMyMDI2 | base64 -d     # commercial:Tarifs2026
```

- Basic = **encodage**, pas chiffrement : quiconque est sur le chemin le lit
- `.htaccess` désactivés (`AllowOverride None`) : **performance** (cherchés à chaque requête) et **sécurité** (qui écrit dans la racine du site modifie la configuration)

<!--
Exemple de valeur fictif : utiliser celle capturée par un étudiant en direct, c'est plus parlant.
Pièges : htpasswd -c relancé pour un second compte écrase le fichier ; fichier de mots de passe dans la racine du site.
-->

---

## tail /var/log/apache2/access.log

| Code | Rencontré quand… |
|---|---|
| **200** | page servie |
| **301** / **302** | HTTP → HTTPS (phase 3) / `wp-admin` → page de connexion |
| **401** | `/tarifs/` sans mot de passe |
| **403** | site par défaut, `docs/` sans listage |
| **404** | `/n-existe-pas` |
| **500** | erreur PHP, directive invalide |
| **502** / **503** | backend absent : nginx (TP2) / `php-fpm` arrêté |

---

<!-- _class: chapitre -->

### 03

# HTTPS avec l'autorité de Valtorine

---

## openssl req -x509 -new -key ca.key -out ca.crt

```bash
sudo -i
mkdir -m 700 /root/pki && cd /root/pki
openssl genpkey -algorithm EC -pkeyopt ec_paramgen_curve:P-256 -out ca.key
chmod 400 ca.key
openssl req -x509 -new -key ca.key -sha256 -days 3650 \
    -subj "/O=Valtorine/CN=Valtorine - CA racine" -out ca.crt
openssl x509 -in ca.crt -noout -text | grep -A1 "Basic Constraints"
#   CA:TRUE
```

- Émetteur = sujet : certificat **autosigné**
- `Basic Constraints: CA:TRUE` : il peut en signer d'autres

---

## openssl verify -CAfile ca.crt app.crt

```bash
openssl genpkey -algorithm EC -pkeyopt ec_paramgen_curve:P-256 -out app.key
openssl req -new -key app.key -subj "/O=Valtorine/CN=www.valtorine.internal" \
  -addext "subjectAltName=DNS:www.valtorine.internal,DNS:intranet.valtorine.internal" \
  -out app.csr
openssl x509 -req -in app.csr -CA ca.crt -CAkey ca.key -CAcreateserial \
  -days 397 -sha256 -copy_extensions copy -out app.crt
openssl verify -CAfile ca.crt app.crt
install -m 600 app.key /etc/ssl/private/app.key
install -m 644 app.crt /etc/ssl/certs/app.crt
```

**Piège n° 1** : sans `-copy_extensions copy`, pas de SAN. `openssl verify` dit `OK`… et le navigateur refuse.

---

## a2enmod ssl headers

```apache
<VirtualHost *:80>
    ServerName www.valtorine.internal
    Redirect permanent / https://www.valtorine.internal/
</VirtualHost>

<VirtualHost *:443>
    ServerName www.valtorine.internal
    DocumentRoot /var/www/www.valtorine.internal
    SSLEngine on
    SSLCertificateFile    /etc/ssl/certs/app.crt
    SSLCertificateKeyFile /etc/ssl/private/app.key
    Header always set Strict-Transport-Security "max-age=63072000"
</VirtualHost>
```

<!--
Le reste du virtual host :443 reprend la phase 2 : journaux, <Directory>, <Location /tarifs/>.
Commandes : a2enmod ssl headers, puis a2enconf tls-valtorine (diapo suivante).
Piège : le bloc /tarifs/ laissé dans le virtual host :80.
-->

---

## a2enconf tls-valtorine

```apache
# Profil « Intermediate » de ssl-config.mozilla.org
SSLProtocol         -all +TLSv1.2 +TLSv1.3
SSLCipherSuite      ECDHE-ECDSA-AES128-GCM-SHA256:ECDHE-RSA-AES128-GCM-SHA256:…
SSLHonorCipherOrder off
SSLSessionTickets   off
```

```bash
nmap --script ssl-enum-ciphers -p 443 www.valtorine.internal
```

- **Pas** `openssl s_client -tls1_1` pour tester : OpenSSL 3 refuse TLS 1.1 côté client, quel que soit le serveur

---

## openssl s_client -servername www app:443

| Question | Réponse |
|---|---|
| Clé de la CA volée ? | certificats valides pour **n'importe quel nom** : faux intranet, interception |
| Où la garder ? | **hors ligne** (coffre, HSM) ; elle ne signe que des CA intermédiaires |
| CN ignoré ? | champ ambigu ; seul le **SAN** compte (RFC 2818, navigateurs depuis 2017) |
| Durées raccourcies ? | révocation inefficace → fenêtre courte ; impose **l'automatisation** |
| SNI ? | le nom part **en clair** avant le chiffrement, pour choisir le certificat |
| Capture sur 443 ? | contenu illisible, mais le **nom du site** reste visible |
| CA sur le poste ? | signe pour **tous les sites** ; parade : Name Constraints |

<!--
Durées : 200 jours depuis mars 2026, 100 en 2027, 47 en 2029 (CA/Browser Forum, vote SC-081).
Pièges : certificat importé dans le magasin Personnel de Windows ; Firefox a son propre magasin.
-->

---

<!-- _class: chapitre -->

### 04

# L'intranet

---

## sudo mariadb

```sql
SHOW CREATE USER 'root'@'localhost';
-- IDENTIFIED VIA mysql_native_password USING 'invalid' OR unix_socket

CREATE DATABASE intranet CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER 'wp_intranet'@'localhost' IDENTIFIED BY '…';
GRANT ALL PRIVILEGES ON intranet.* TO 'wp_intranet'@'localhost';
SHOW GRANTS FOR 'wp_intranet'@'localhost';
```

- MariaDB écoute sur `127.0.0.1:3306` : l'application est sur la même machine
- `root` par **socket Unix** : le noyau dit qui se connecte, aucun mot de passe à voler

<!--
Piège : 'wp_intranet'@'%' (connexion depuis n'importe où si un jour MariaDB écoute sur le réseau).
-->

---

## ps -o user,cmd -C php-fpm8.4

```bash
sudo apt install php-fpm php-mysql php-xml php-mbstring php-curl php-zip php-gd php-intl
sudo a2enmod proxy_fcgi setenvif
sudo a2enconf "$(basename /etc/apache2/conf-available/php*-fpm.conf .conf)"
```

- *Server API* : `FPM/FastCGI` ; maître en root, *workers* en `www-data`
- FPM : **un pool par application**, chacun sous son compte ; MPM `event`
- `info.php` supprimé : versions, chemins, modules, variables… une mine

**Piège** : `apt install php` installe `mod_php` et repasse Apache en `prefork`.

<!--
Version de PHP de la 26.04 à vérifier (le titre suppose 8.4).
-->

---

## sudo chown -R root:root .

```bash
cd /var/www/intranet.valtorine.internal
sudo chown -R root:root .
sudo find . -type d -exec chmod 755 {} + && sudo find . -type f -exec chmod 644 {} +
sudo mkdir -p wp-content/uploads && sudo chown -R www-data:www-data wp-content/uploads
sudo cp wp-config-sample.php wp-config.php
sudo chown root:www-data wp-config.php && sudo chmod 640 wp-config.php
```

```apache
<Directory /var/www/intranet.valtorine.internal/wp-content/uploads>
    <FilesMatch "\.php$">
        Require all denied
    </FilesMatch>
</Directory>
```

---

## ls -ld wp-content/uploads

| Choix | Ce qu'il empêche |
|---|---|
| fichiers à **root** | une faille de l'application ne réécrit pas le code (porte dérobée) |
| `uploads/` sans PHP | le **webshell** déposé n'est pas exécuté |
| `wp-config.php` en `640` | les autres comptes ne lisent pas le mot de passe de la base |

**Le prix** : WordPress ne s'installe plus d'extension seul ; les mises à jour passent par l'admin (WP-CLI, Ansible).

> Jamais **inscriptible et exécutable** à la fois.

<!--
Permaliens en 404 : AllowOverride None empêche le .htaccess de WordPress ; FallbackResource /index.php dans le <Directory> le remplace.
-->

---

## a2ensite phpmyadmin-local

```apache
Listen 127.0.0.1:8081

<VirtualHost 127.0.0.1:8081>
    Include /etc/phpmyadmin/apache.conf
</VirtualHost>
```

```bash
sudo a2disconf phpmyadmin && sudo a2ensite phpmyadmin-local
sudo ss -tlnp | grep 8081                  # 127.0.0.1:8081 seulement
ssh -N -L 8081:127.0.0.1:8081 app           # sur le poste
```

- Le paquet déclarait un `Alias /phpmyadmin` **global** : sur tous les sites
- `root` refusé (`unix_socket`, phpMyAdmin tourne en `www-data`) : **voulu**

<!--
Le tunnel est chiffré ; seul le dernier tronçon, sur la boucle locale d'app, est en clair, et il ne sort pas de la machine.
Piège : Listen 127.0.0.1:8081 à la fois dans ports.conf et dans le site : Address already in use.
-->

---

<!-- _class: chapitre -->

### 05

# Sauvegarder, restaurer, échanger

---

## cat /usr/local/sbin/sauvegarde-intranet.sh

```bash
#!/usr/bin/env bash
set -euo pipefail
umask 077
DEST=/var/backups/intranet
SITE=/var/www/intranet.valtorine.internal
HORODATAGE=$(date +%F-%H%M)
mkdir -p "$DEST"
mariadb-dump --single-transaction --routines --triggers intranet \
    | gzip > "$DEST/intranet-base-$HORODATAGE.sql.gz"
tar -czf "$DEST/intranet-fichiers-$HORODATAGE.tar.gz" -C "$SITE" \
    wp-content/uploads wp-config.php
find "$DEST" -type f -mtime +7 -delete
```

<!--
--single-transaction : une image cohérente de la base, sans verrouiller les tables : l'intranet reste utilisable.
Aucun mot de passe : root s'authentifie par unix_socket ; un mot de passe dans le script ou ~/.my.cnf fuirait avec le fichier.
set -u protège du find -delete lancé dans un dossier vide de nom.
-->

---

## systemctl list-timers 'sauvegarde*'

<div class="colonnes">
<div>

```ini
# sauvegarde-intranet.service
[Service]
Type=oneshot
ExecStart=/usr/local/sbin/sauvegarde-intranet.sh
```

</div>
<div>

```ini
# sauvegarde-intranet.timer
[Timer]
OnCalendar=*-*-* 02:00:00
Persistent=true

[Install]
WantedBy=timers.target
```

</div>
</div>

`Persistent=true` : rattrape l'exécution manquée si la machine était éteinte.

<!--
sudo systemctl daemon-reload && sudo systemctl enable --now sauvegarde-intranet.timer, puis systemctl start sauvegarde-intranet.service pour une première sauvegarde.
-->

---

## zcat base.sql.gz | sudo mariadb intranet

```bash
sudo mariadb -e "CREATE DATABASE intranet CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
zcat /var/backups/intranet/intranet-base-<horodatage>.sql.gz | sudo mariadb intranet
sudo tar -xzf /var/backups/intranet/intranet-fichiers-<horodatage>.tar.gz \
     -C /var/www/intranet.valtorine.internal
```

| | Réponse |
|---|---|
| **RTO** | la durée mesurée : quelques minutes |
| **RPO** | sauvegarde à 2 h, panne à 18 h : **16 h** de travail perdues |
| Même disque | panne, rançongiciel, `rm -rf`, attaquant : tout part ensemble → **3-2-1** |

<!--
Pièges : restaurer dans une base qui n'existe plus (Unknown database) ; les droits de wp_intranet survivent au DROP DATABASE ; tar extrait sous un autre compte que root perd les propriétaires.
-->

---

## sftp transalp@app

```bash
sudo groupadd sftp-partenaires
sudo useradd --no-create-home --home-dir /srv/sftp/transalp \
     --shell /usr/sbin/nologin -G sftp-partenaires transalp
sudo mkdir -p /srv/sftp/transalp/depot
sudo chown root:root /srv/sftp /srv/sftp/transalp
sudo chmod 755 /srv/sftp /srv/sftp/transalp
sudo chown transalp:transalp /srv/sftp/transalp/depot
sudo mkdir -p /etc/ssh/authorized_keys
sudo install -m 644 transalp.pub /etc/ssh/authorized_keys/transalp
```

---

## sudo sshd -t

```text
Match Group sftp-partenaires
    ChrootDirectory /srv/sftp/%u
    ForceCommand internal-sftp -d /depot
    AuthorizedKeysFile /etc/ssh/authorized_keys/%u
    AllowTcpForwarding no
    AllowAgentForwarding no
    X11Forwarding no
    PermitTTY no
```

- **Chroot à root** : sinon, faux `/etc` et liens vers des programmes setuid → évasion
- **Clé hors du compte** : seul l'administrateur décide qui entre
- **FTP** : identifiants et fichiers en clair, deux connexions, une plage de ports

<!--
Erreur typique : « bad ownership or modes for chroot directory » dans journalctl -u ssh.
À VÉRIFIER sur l'image : un bloc Match dans sshd_config.d n'absorbe pas les directives qui suivent (sshd -t). Sinon, le placer à la fin de /etc/ssh/sshd_config.
-->

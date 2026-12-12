---
title: "TP 2 — Services d'infrastructure · Corrigé"
sous-titre: "Corrigé formateur"
numerotation: false
---

::: attention
Document formateur : ne pas distribuer. Les **kits de rattrapage** se donnent au point de synchronisation suivant aux étudiants bloqués.
:::

# Préparation

Aucune VM à préparer : `proxy` est un clone de l'instantané `installation-propre` de `app` (TP1, phase 1), et les étudiants installent Mailpit eux-mêmes (phase 4).

**Fichier fourni** : `assets/tp-02/mail-suspect.eml`, distribué avec le sujet (`archive.py` l'embarque dans `tp/fichiers/tp-02/`). Le mail est **construit pour l'exercice** (ce n'est pas un vrai phishing) : les en-têtes sont plausibles mais écrits à la main. Tous les noms et adresses sont réservés à la documentation (`.example`, RFC 2606 ; `192.0.2.0/24`, `198.51.100.0/24`, `203.0.113.0/24`, RFC 5737).

**Réseau de la salle** : `dig +trace` (3.1) et les requêtes vers des domaines réels (4.5) passent par le DNS de la carte NAT (`10.0.2.3`), qui relaie celui du poste : elles fonctionnent même si la salle bloque le port 53 vers l'extérieur, **sauf** `dig +trace`, qui interroge directement les serveurs racine. S'il échoue, le montrer au vidéoprojecteur.

# Phase 1 — Le frontal

## Corrigé du clonage (1.1)

VirtualBox : vue *Instantanés* de `app`, sélectionner `installation-propre`, *Cloner* ; nom `proxy`, politique d'adresses MAC *Générer de nouvelles adresses MAC pour toutes les cartes*, clone intégral. `app` éteinte pendant la personnalisation.

```bash
# console de proxy
sudo hostnamectl set-hostname proxy
sudo sed -i 's/^127\.0\.1\.1.*/127.0.1.1 proxy/' /etc/hosts
sudo sed -i 's#192.168.56.50/24#192.168.56.40/24#' /etc/netplan/*.yaml && sudo netplan try
cat /etc/machine-id                                   # identique à celui d'app
sudo rm /etc/machine-id && sudo systemd-machine-id-setup
ssh-keygen -lf /etc/ssh/ssh_host_ed25519_key.pub      # empreinte avant
sudo rm /etc/ssh/ssh_host_* && sudo ssh-keygen -A
ssh-keygen -lf /etc/ssh/ssh_host_ed25519_key.pub      # empreinte après : différente
sudo reboot
```

À VÉRIFIER sur l'image 26.04 : `/var/lib/dbus/machine-id` est un lien vers `/etc/machine-id` (sinon le supprimer aussi) ; `ssh-keygen -A` recrée les clés manquantes, puis `systemctl restart ssh`.

## Réponses attendues (clonage)

- **Clé déjà acceptée** : l'instantané a été pris après la phase 1 du TP1 : `authorized_keys` d'`alice` et `10-durcissement.conf` font partie de l'image. C'est tout l'intérêt d'une image de base : chaque nouveau serveur naît déjà durci.
- **Clés d'hôte en double** : la clé d'hôte prouve au client qu'il parle au bon serveur. Avec la même clé partout, la voler sur un serveur permet d'**usurper tous les autres** (homme du milieu) sans le moindre avertissement de SSH. Le client ne peut plus distinguer les machines.
- **`machine-id` en double** : systemd-networkd en dérive l'identifiant client DHCP (DUID) : deux VM sur le même réseau peuvent recevoir **la même adresse**. Les journaux (`journalctl`) et les outils de supervision les confondent. Les images cloud règlent tout cela au premier démarrage (`cloud-init`, `systemd-firstboot`) ; à la main, on suit une liste de personnalisation, que le TP3 confiera à Ansible.

## Pièges fréquents (clonage)

- `app` allumée pendant la personnalisation : deux machines en `192.168.56.50`, connexions SSH aléatoires.
- Clone sans nouvelles adresses MAC : conflit sur le réseau host-only.
- Sur le poste, `ssh app` alerte ensuite « REMOTE HOST IDENTIFICATION HAS CHANGED » si l'étudiant s'est connecté au clone sous l'adresse `.50` : `ssh-keygen -R 192.168.56.50`, puis vérifier l'empreinte d'`app`.

## Corrigé

```bash
# 1.3 — sur proxy
openssl genpkey -algorithm EC -pkeyopt ec_paramgen_curve:P-256 -out proxy.key
openssl req -new -key proxy.key -subj "/O=Valtorine/CN=www.valtorine.internal" \
    -addext "subjectAltName=DNS:www.valtorine.internal,DNS:intranet.valtorine.internal" -out proxy.csr
scp proxy.csr app:/tmp/
# sur app (sudo -i ; cd /root/pki)
openssl x509 -req -in /tmp/proxy.csr -CA ca.crt -CAkey ca.key -CAcreateserial \
    -days 397 -sha256 -copy_extensions copy -out proxy.crt
cp proxy.crt ca.crt /home/alice/ && chown alice /home/alice/{proxy,ca}.crt
# sur proxy
scp app:proxy.crt app:ca.crt .
sudo install -m 600 proxy.key /etc/ssl/private/proxy.key
sudo install -m 644 proxy.crt /etc/ssl/certs/proxy.crt
sudo install -m 644 ca.crt /usr/local/share/ca-certificates/valtorine-ca.crt && sudo update-ca-certificates
```

```nginx
# /etc/nginx/sites-available/valtorine — ln -s vers sites-enabled/, rm sites-enabled/default
server_tokens off;

server {                                   # tout nom inconnu : on coupe
    listen 80 default_server;
    listen 443 ssl default_server;
    ssl_reject_handshake on;
    return 444;
}

server {
    listen 80;
    server_name www.valtorine.internal intranet.valtorine.internal;
    return 301 https://$host$request_uri;
}

server {
    listen 443 ssl;
    http2 on;
    server_name www.valtorine.internal intranet.valtorine.internal;

    ssl_certificate     /etc/ssl/certs/proxy.crt;
    ssl_certificate_key /etc/ssl/private/proxy.key;
    ssl_protocols       TLSv1.2 TLSv1.3;

    location / {
        proxy_pass https://app.valtorine.internal;     # 192.168.56.50 avant la phase 3
        proxy_ssl_verify on;
        proxy_ssl_trusted_certificate /etc/ssl/certs/ca-certificates.crt;
        proxy_ssl_server_name on;
        proxy_ssl_name $host;

        proxy_set_header Host              $host;
        proxy_set_header X-Real-IP         $remote_addr;
        proxy_set_header X-Forwarded-For   $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

Un seul bloc `server` suffit pour les deux noms ; deux blocs séparés sont tout aussi justes (et plus lisibles si les sites divergent).

```apache
# app : /etc/apache2/conf-available/remoteip.conf — a2enmod remoteip ; a2enconf remoteip
RemoteIPHeader X-Forwarded-For
RemoteIPInternalProxy 192.168.56.40
```

Le format `combined` d'Ubuntu journalise `%h` : avec `mod_remoteip`, `%h` prend l'adresse du client (À VÉRIFIER sur l'image ; sinon remplacer `%h` par `%a` dans un `LogFormat`).

## Réponses attendues

- **Apports du reverse proxy** : un seul point exposé, à durcir et à surveiller ; terminaison TLS et certificats centralisés ; filtrage, limitation de débit, pare-feu applicatif (WAF) en amont de l'application ; journalisation unifiée ; répartition de charge et bascule ; masquage de l'architecture interne ; cache ; maintenance d'`app` sans changer d'adresse publique.
- **CSR** : la clé privée ne circule jamais (ni copie, ni `scp`, ni sauvegarde accidentelle) ; la CA ne voit que la clé publique, et la clé de la CA ne voit jamais la machine du serveur. C'est le modèle de toutes les CA publiques.
- **Sans `Host`** : nginx envoie par défaut le nom de l'amont (`app.valtorine.internal` ou l'adresse IP) ; Apache sert alors le premier virtual host, ou le site par défaut qui refuse (403), et WordPress, qui vérifie son nom, redirige en boucle.
- **HTTP vers `app`** : le trafic interne passe en clair (mots de passe de l'intranet, cookies de session) ; n'importe quelle machine du réseau interne peut le lire, et `app` ne peut plus vérifier qui lui parle. On l'accepte quand le proxy et l'application sont sur la même machine ou sur un lien dédié (même hôte, réseau de conteneurs), ou pour des raisons de performance. Ici, garder HTTPS évite aussi à WordPress de croire qu'il est en HTTP (boucles de redirection).
- **Adresse dans les journaux** : `192.168.56.40` pour tout le monde. fail2ban bannirait le proxy (donc tous les utilisateurs), et une enquête ne pourrait identifier personne.
- **`RemoteIPInternalProxy` plutôt que `RemoteIPTrustedProxy`** : `RemoteIPTrustedProxy` est prévu pour des proxys externes (CDN) et **refuse les adresses privées** (`10/8`, `172.16/12`, `192.168/16`, `169.254/16`, `127/8`) comme adresse du client. Or le poste est en `192.168.56.1` : avec lui, Apache garderait l'adresse de `proxy`. `RemoteIPInternalProxy` accepte les adresses privées transmises par un proxy interne.
- **Limiter la confiance à `proxy`** : `X-Forwarded-For` est un en-tête comme un autre, que n'importe quel client peut écrire. Sans restriction, un attaquant choisit l'adresse qui apparaîtra dans les journaux, contourne une liste blanche (`Require ip`) ou fait bannir quelqu'un d'autre. On ne le croit que s'il vient du proxy.

## Pièges fréquents

- `proxy_ssl_verify on` sans `proxy_ssl_name` : nginx attend le nom de l'amont (`192.168.56.50`), absent du certificat d'`app` (« upstream SSL certificate does not match »).
- Fichier `hosts` du poste non modifié : on teste encore `app` en direct, et tout semble marcher jusqu'au nftables.
- Le bloc `default_server` sur 443 sans certificat : nginx refuse de démarrer, d'où `ssl_reject_handshake on` (nginx ≥ 1.19.4).

## Kit de rattrapage

Le site nginx et `remoteip.conf` ci-dessus.

# Phase 2 — Durcir le frontal

## Corrigé

```bash
# app : /etc/nftables.conf
#!/usr/sbin/nft -f
table inet filtre
delete table inet filtre

table inet filtre {
    chain input {
        type filter hook input priority filter; policy drop;
        iif lo accept
        ct state established,related accept
        ct state invalid drop
        meta l4proto { icmp, ipv6-icmp } accept
        ip saddr 192.168.56.0/24 tcp dport 22 accept
        ip saddr 192.168.56.40 tcp dport { 80, 443 } accept
        ip saddr 192.168.56.0/24 meta l4proto { tcp, udp } th dport 53 accept   # phase 3
        limit rate 5/minute log prefix "nft-refus: "     # le reste est jeté par la politique
    }
}
```

La carte NAT (`enp0s3`) n'a besoin de rien en entrée : les réponses aux connexions sortantes passent par `established`.

```nginx
# proxy : /etc/nginx/conf.d/limites.conf
limit_req_zone $binary_remote_addr zone=connexion:10m rate=10r/m;
```

```nginx
# proxy : dans le bloc server de l'intranet (ou du server commun aux deux noms)
location = /wp-login.php {
    limit_req zone=connexion burst=5 nodelay;
    limit_req_status 429;
    proxy_pass https://app.valtorine.internal;      # mêmes directives que location /
    proxy_ssl_verify on;
    proxy_ssl_trusted_certificate /etc/ssl/certs/ca-certificates.crt;
    proxy_ssl_server_name on;
    proxy_ssl_name $host;
    proxy_set_header Host              $host;
    proxy_set_header X-Real-IP         $remote_addr;
    proxy_set_header X-Forwarded-For   $proxy_add_x_forwarded_for;
    proxy_set_header X-Forwarded-Proto $scheme;
}
```

Les directives `proxy_*` ne se partagent pas entre `location` : les répéter, ou les mettre dans un fichier inclus (`include snippets/vers-app.conf;`), ce qui est plus propre.

```ini
# proxy : /etc/fail2ban/filter.d/nginx-wp-login.conf
[Definition]
failregex = ^<HOST> \S+ \S+ \[[^]]*\] "POST /wp-login\.php[^"]*" (200|429)
ignoreregex =
```

```ini
# proxy : /etc/fail2ban/filter.d/nginx-scan.conf
[Definition]
failregex = ^<HOST> \S+ \S+ \[[^]]*\] "[A-Z]+ [^"]*(/\.env|/\.git/|wp-config\.php[^" ]+|phpmyadmin|/\.aws/|/server-status)[^"]*"
ignoreregex =
```

```ini
# proxy : /etc/fail2ban/jail.d/valtorine.conf
[DEFAULT]
banaction = nftables-multiport
banaction_allports = nftables-allports

[nginx-wp-login]
enabled  = true
port     = http,https
logpath  = /var/log/nginx/access.log
maxretry = 5
findtime = 10m
bantime  = 1h

[nginx-scan]
enabled  = true
port     = http,https
logpath  = /var/log/nginx/access.log
maxretry = 1
findtime = 10m
bantime  = 1h

[nginx-404]
enabled  = true
port     = http,https
filter   = nginx-404
logpath  = /var/log/nginx/access.log
maxretry = 30
findtime = 1m
bantime  = 1h
```

```ini
# proxy : /etc/fail2ban/filter.d/nginx-404.conf — variante « par volume »
[Definition]
failregex = ^<HOST> \S+ \S+ \[[^]]*\] "[A-Z]+ [^"]*" 404
ignoreregex = \.(ico|png|jpg|css|js)
```

```bash
sudo apt install fail2ban
sudo fail2ban-regex /var/log/nginx/access.log /etc/fail2ban/filter.d/nginx-wp-login.conf
sudo systemctl restart fail2ban
sudo fail2ban-client status nginx-wp-login
sudo fail2ban-client set nginx-wp-login unbanip 192.168.56.50
```

Une seule des deux formes de détection de scan (chemins sensibles, ou volume de 404) est demandée ; les deux ensemble sont la bonne réponse.

À VÉRIFIER sur l'image 26.04 :
- fail2ban lit bien `/var/log/nginx/access.log` (backend `auto` ; sous Ubuntu, `jail.d/defaults-debian.conf` peut imposer `backend = systemd` pour `sshd` seulement) ;
- noms des actions `nftables-multiport` / `nftables-allports` dans la version installée ;
- `nmap --script http-enum` passe bien en TLS sur le port 443 sans `-sV` (sinon ajouter `-sV`), et l'option `http.host` envoie le bon nom (sinon nginx répond 444 et rien n'apparaît dans le journal de l'intranet) ;
- WordPress répond 200 à une connexion ratée sans cookie de test (« Cookies are blocked »), ce qui compte quand même comme un échec pour le filtre.

## Réponses attendues

- **Test depuis `app` ou `proxy`** : sur `app`, un paquet vers sa propre adresse passe par l'interface de boucle locale `lo` (`iif lo accept`) ; depuis `proxy`, l'adresse source est justement celle autorisée. Seul le test depuis le poste prouve le filtrage. Si l'accès direct passe quand même depuis le poste : règles non chargées (`nft list ruleset`, `systemctl status nftables`), ou règle trop large (`tcp dport { 22, 80, 443 }` ouvert à tout `192.168.56.0/24`).
- **Apache arrêté** : **502 Bad Gateway** (504 si `app` ne répond pas du tout, par exemple derrière un pare-feu qui jette les paquets).
- **phpMyAdmin et SFTP** : toujours fonctionnels. Le tunnel passe par SSH (port 22 autorisé depuis le réseau host-only) et aboutit sur la boucle locale (`iif lo accept`). SFTP, c'est SSH.
- **WordPress et les échecs** : le cœur de WordPress **ne bloque rien** et ne compte pas les échecs : on peut essayer des mots de passe indéfiniment. Il faut une extension (Limit Login Attempts Reloaded, Wordfence…) ou une protection en amont, comme ici.
- **200 puis 429** : `burst=5 nodelay` laisse passer une rafale de 5 requêtes en plus de celle autorisée, puis le débit est de 10 par minute (une toutes les 6 s) : environ 6 réponses 200, puis des 429. Après une minute d'attente, la réserve s'est reconstituée.
- **Une seule IP pour toute l'entreprise** : une limite trop basse bloquerait les salariés légitimes qui se connectent en même temps. On mesure le trafic normal dans les journaux, on fixe la limite au-dessus, et on peut exclure les adresses de confiance (`geo` / `map` dans nginx). Le compromis est le même pour fail2ban (`ignoreip`).
- **Codes de WordPress** : mot de passe faux, **200** (la page de connexion est réaffichée avec un message d'erreur) ; mot de passe juste, **302** (redirection vers le tableau de bord). WordPress n'utilise pas l'authentification HTTP (401) : il gère sa connexion lui-même, dans un formulaire. D'où un filtre sur « POST `/wp-login.php` → 200 », et pas sur le code d'erreur.
- **limit_req et fail2ban** : nginx **ralentit**, requête par requête, sans mémoire au-delà de la zone, et répond lui-même (429) **avant WordPress**. fail2ban **lit les journaux** après coup, compte les échecs, puis **coupe toute connexion** de l'adresse au niveau du pare-feu, pour tous les services. Les deux se complètent.
- **Bloquer au frontal** : l'attaque n'atteint ni PHP ni la base (pas de charge sur `app`), la protection vaut pour toutes les applications publiées, et elle ne dépend pas d'une extension à maintenir. **Limite** : fail2ban bannit par adresse ; un *botnet* qui essaie un mot de passe par adresse passe sous le seuil. Parades : mots de passe forts et double authentification, listes d'adresses partagées (CrowdSec), détection sur le **compte visé** plutôt que sur l'adresse.
- **Scan** : `http-enum` envoie plusieurs centaines de requêtes en quelques secondes, presque toutes en **404**. Ce qui le trahit : le volume, les chemins demandés (`/admin/`, `/backup/`, `/phpmyadmin/`…) et l'en-tête `User-Agent` (`Nmap Scripting Engine`), facile à changer pour un attaquant : on ne s'y fie pas seul.
- **Faux positif** : une page qui référence beaucoup d'images absentes (thème cassé, migration) fait accumuler des 404 à un salarié ; un développeur qui teste `/phpmyadmin` par habitude. On réduit : ne pas compter les ressources statiques (`ignoreregex`), seuil adapté, `ignoreip` pour le réseau interne d'administration, bannissement court au premier niveau.

## Pièges fréquents

- Tester fail2ban depuis le poste : l'étudiant se bannit lui-même et perd l'accès web à `proxy` (et SSH aussi si la prison utilise l'action `allports`). Récupération par la console de VirtualBox : `fail2ban-client unban --all`.
- `limit_req_zone` placée dans un bloc `server` : nginx refuse (« directive is not allowed here »).
- `location = /wp-login.php` sans `proxy_pass` : nginx cherche le fichier sur `proxy`, 404.
- Filtre écrit pour le format de journal d'Apache, ou sur la mauvaise colonne : `fail2ban-regex` répond « 0 matched ». fail2ban **retire la date** de la ligne avant d'appliquer le filtre : il ne reste que `[]`, d'où `\[[^]]*\]` (avec `+`, rien ne correspond). Toujours le tester avant d'activer la prison.
- Bannissement de `app` oublié : en phase 4, `app` ne peut plus envoyer ses mails à `proxy`.
- `flush ruleset` en tête de `nftables.conf` : sans effet visible ici, mais efface les règles de Docker en phase 5.
- `policy drop` appliqué avant la règle SSH, depuis une session SSH : la session coupe dès qu'une nouvelle connexion est nécessaire. Tester avec `nft -c -f`, garder la console VirtualBox ouverte.

## Kit de rattrapage

`nftables.conf`, `limites.conf`, le `location` de `wp-login.php`, les deux filtres et `valtorine.conf` ci-dessus.

# Phase 3 — Le DNS interne

## Corrigé

```text
// /etc/bind/named.conf.options
acl interne { 127.0.0.0/8; ::1; 192.168.56.0/24; };

options {
    directory "/var/cache/bind";

    recursion yes;
    allow-recursion { interne; };
    allow-query     { interne; };
    allow-transfer  { none; };

    forwarders { 10.0.2.3; };
    forward only;
    dnssec-validation auto;

    version "non communiquée";
    listen-on { 127.0.0.1; 192.168.56.50; };
    listen-on-v6 { ::1; };
};
```

```text
// /etc/bind/named.conf.local
zone "valtorine.internal" {
    type primary;
    file "/etc/bind/zones/db.valtorine.internal";
};

zone "56.168.192.in-addr.arpa" {
    type primary;
    file "/etc/bind/zones/db.192.168.56";
};
```

```dns
; /etc/bind/zones/db.valtorine.internal — état de fin du TP
$TTL 3600
@       IN  SOA ns.valtorine.internal. admins.valtorine.internal. (
                2026120802 ; série AAAAMMJJNN
                3600       ; refresh
                900        ; retry
                604800     ; expire
                300 )      ; TTL négatif
        IN  NS  ns.valtorine.internal.
        IN  MX  10 mail.valtorine.internal.
        IN  TXT "v=spf1 a:mail.valtorine.internal -all"

ns      IN  A   192.168.56.50
app     IN  A   192.168.56.50
proxy   IN  A   192.168.56.40
mail    IN  A   192.168.56.40

www       IN  CNAME proxy
intranet  IN  CNAME proxy

_dmarc  IN  TXT "v=DMARC1; p=reject; rua=mailto:dmarc@valtorine.internal"
```

```dns
; /etc/bind/zones/db.192.168.56
$TTL 3600
@       IN  SOA ns.valtorine.internal. admins.valtorine.internal. (
                2026120801 3600 900 604800 300 )
        IN  NS  ns.valtorine.internal.
40      IN  PTR proxy.valtorine.internal.
50      IN  PTR app.valtorine.internal.
```

```bash
sudo mkdir -p /etc/bind/zones            # fichiers root:bind, 644
sudo named-checkconf
sudo named-checkzone valtorine.internal /etc/bind/zones/db.valtorine.internal
sudo named-checkzone 56.168.192.in-addr.arpa /etc/bind/zones/db.192.168.56
sudo rndc reload
```

```yaml
# proxy : fichier de /etc/netplan/ (nom à vérifier sur l'image), carte host-only
    enp0s8:
      addresses: [192.168.56.40/24]
      nameservers:
        addresses: [192.168.56.50]
        search: [valtorine.internal]
```

À VÉRIFIER : avec `forwarders { 10.0.2.3; }` et `dnssec-validation auto`, le relais DNS de VirtualBox transmet-il correctement les enregistrements DNSSEC ? En cas d'échecs `SERVFAIL` sur des domaines signés, passer `dnssec-validation no` et l'expliquer aux étudiants.

## Réponses attendues

- **Autorité ou résolveur** : un serveur **faisant autorité** connaît la réponse pour *sa* zone et ne répond que sur elle. Un **résolveur** ne connaît rien, mais va chercher la réponse pour le client (racine, puis `.fr`, puis `esiea.fr`) et la garde en cache. Le navigateur interroge un résolveur ; `dig +trace` montre le parcours de délégation de la racine jusqu'au serveur faisant autorité. `app` fait ici les deux (autorité pour `valtorine.internal`, résolveur pour l'interne) : c'est courant dans une PME, mais les grandes structures les séparent.
- **Amplification** : l'attaquant envoie de petites requêtes UDP (par exemple `ANY`) en usurpant l'adresse source de sa victime ; le résolveur répond par de grosses réponses **à la victime**. Facteur d'amplification de 50 ou plus : un déni de service avec la bande passante des autres. Ici, `allow-recursion { interne; }` et `allow-query { interne; }`.
- **TCP** : pour les réponses trop grosses pour UDP (troncature, puis nouvelle tentative en TCP : DNSSEC, nombreux enregistrements) et pour les transferts de zone. Bloquer TCP/53 casse la résolution de façon aléatoire.
- **A ou CNAME** : les deux sont justes. CNAME : une seule adresse à changer si `proxy` change. A : une requête de moins ; et un CNAME ne peut pas coexister avec d'autres enregistrements sur le même nom (ni à l'apex du domaine).
- **Série** : les secondaires comparent la série du SOA pour savoir s'ils doivent recharger la zone. Sans augmentation, ils gardent l'ancienne version ; et sur le primaire, certaines versions de bind refusent un `rndc reload` sans changement de série pour la zone transférée. Convention : `AAAAMMJJNN`.
- **AXFR** : `Transfer failed.` Ouvert, le transfert livre **toute la zone** : la liste des machines, de leurs rôles et de leurs adresses, une cartographie gratuite pour la reconnaissance.
- **Postes** : par DHCP (option 6), ou par la configuration du domaine Active Directory, dont les contrôleurs sont les serveurs DNS.

## Pièges fréquents

- Nom sans point final dans un champ qui en attend un : `NS ns.valtorine.internal` devient `ns.valtorine.internal.valtorine.internal.`.
- Série oubliée après modification : les tests passent sur le primaire (rechargé), mais ce sera faux avec un secondaire.
- Port 53 ouvert en UDP seulement.
- `systemctl restart bind9` : sous Ubuntu 26.04, le service s'appelle `named` (`bind9` est un alias, À VÉRIFIER).
- Fichiers de zone créés avec `umask 077` par root : bind (compte `bind`) ne peut pas les lire.
- netplan : indentation YAML fausse, ou `search` placé hors de `nameservers`.

## Kit de rattrapage

Les quatre fichiers bind et l'extrait netplan ci-dessus (sans les lignes MX, SPF, DMARC, `mail`, ajoutées en phase 4).

# Phase 4 — Le mail

## Corrigé de l'installation de Mailpit (4.1)

Commandes et unité du sujet, puis :

```bash
sudo systemctl daemon-reload && sudo systemctl enable --now mailpit
sudo ss -tlnp | grep mailpit        # 0.0.0.0:1025 (SMTP) et 127.0.0.1:8025 (web)
```

À VÉRIFIER : options de la version de Mailpit au moment du TP (`mailpit --help`), et nom de l'archive `arm64`.

- **`curl … | sudo bash`** : on exécute en root un script téléchargé **sans l'avoir lu**, et dont le contenu peut changer à chaque téléchargement (dépôt compromis, interception). On télécharge, on lit, puis on exécute ; ou on installe le binaire soi-même, comme ici.
- **Ports** : SMTP (1025) ouvert au réseau, puisque `app` doit y envoyer ses mails ; l'interface web (8025) sur la boucle locale seulement, car elle montre tous les mails sans authentification. On y accède par tunnel, comme phpMyAdmin.

## Corrigé

```bash
sudo apt install postfix mailutils     # Satellite system ; relais [mail.valtorine.internal]:1025
```

```ini
# /etc/postfix/main.cf — lignes essentielles
myhostname = app.valtorine.internal
myorigin = /etc/mailname                 # app.valtorine.internal
relayhost = [mail.valtorine.internal]:1025
inet_interfaces = loopback-only
mydestination =
local_transport = error:pas de livraison locale
virtual_alias_maps = hash:/etc/postfix/virtual
```

```text
# /etc/postfix/virtual — puis postmap /etc/postfix/virtual ; systemctl reload postfix
root@app.valtorine.internal      admins@valtorine.internal
root@localhost                   admins@valtorine.internal
```

```ini
# /etc/systemd/system/alerte-mail@.service
[Unit]
Description=Alerte par mail : échec de %i

[Service]
Type=oneshot
ExecStart=/bin/sh -c 'systemctl status --full --lines=30 "%i" | mail -s "[app] échec de %i" admins@valtorine.internal'
```

```ini
# /etc/systemd/system/sauvegarde-intranet.service — ajout
[Unit]
Description=Sauvegarde de l'intranet (base et fichiers)
OnFailure=alerte-mail@%n.service
```

```bash
sudo systemctl daemon-reload
sudo chmod -x /usr/local/sbin/sauvegarde-intranet.sh
sudo systemctl start sauvegarde-intranet.service       # échoue → alerte dans Mailpit
sudo chmod +x /usr/local/sbin/sauvegarde-intranet.sh

# /etc/apt/apt.conf.d/50unattended-upgrades
#   Unattended-Upgrade::Mail "admins@valtorine.internal";
#   Unattended-Upgrade::MailReport "on-change";
```

À VÉRIFIER sur l'image 26.04 : nom de l'unité Postfix (`postfix@-`), contenu proposé par `debconf` en *Satellite system*, et forme des adresses réécrites (`postconf -n`, puis un `mail root` et l'en-tête `To` dans Mailpit).

## Réponses attendues

- **Arrivée dans Mailpit** : destinataire `admins@valtorine.internal` (réécriture par `virtual_alias_maps`) ; l'en-tête `Received` montre le passage par Postfix d'`app` (`from app.valtorine.internal … by proxy`).
- **`loopback-only`, relais ouvert** : Postfix n'écoute que sur `127.0.0.1` : aucune machine du réseau ne peut lui confier un mail. Un **relais ouvert** accepte de transmettre les mails de n'importe qui vers n'importe qui : les spammeurs l'utilisent pour envoyer sous l'identité et avec la réputation du serveur, qui finit sur les listes noires, et l'entreprise ne peut plus envoyer de mail.
- **Alertes utiles** : n'envoyer que ce qui demande une action (échec, seuil dépassé), à une adresse de groupe (`admins@`), pas à une personne (vacances, départ) ; le reste va dans les journaux ou un tableau de bord. `MailReport "on-change"` ou `"only-on-error"` plutôt que `"always"`.
- **4.5** : les valeurs relevées changent avec le temps ; ne pas les fournir dans le corrigé, les vérifier en séance. Attendus : savoir distinguer `-all` (refus) et `~all` (échec « doux », le mail passe marqué) ; trouver `p=` dans le DMARC ; le domaine le mieux protégé est celui en `-all` et `p=reject`. DKIM : `dig +short TXT <s>._domainkey.<d>` renvoie `v=DKIM1; k=rsa; p=…`.

## Analyse du mail suspect

- **M1** : `203.0.113.66`. On lit du bas vers le haut ; le `Received` le plus bas (`by mail.valtorine.example … Exim`, `PC-COMPTA`) est **inventé par l'expéditeur** pour faire croire à un mail interne : aucun serveur de confiance ne l'a ajouté, son fuseau horaire (`+0000`) détonne. Le premier `Received` fiable est celui ajouté par `mx1.messagerie-pro.example`, le fournisseur de Valtorine : il a reçu le mail de `203.0.113.66`, sans nom inverse (`unknown`).
- **M2** : `From` affiché : `valtorine.example`. `Return-Path` (enveloppe, `MAIL FROM`) : `va1torine-rh.example`, avec un **chiffre 1** à la place du **l**. SPF vérifie l'enveloppe, donc le domaine de l'attaquant, qui a évidemment autorisé son propre serveur.
- **M3** : SPF `pass` dit seulement que `203.0.113.66` a le droit d'envoyer pour `va1torine-rh.example`. DMARC exige qu'un mécanisme réussi (SPF ou DKIM) porte sur **le domaine affiché dans le `From`** : c'est l'**alignement**. Ici, SPF passe pour un autre domaine et il n'y a pas de DKIM (`dkim=none`) : DMARC échoue.
- **M4** : `Reply-To` vers un webmail gratuit, différent du `From` ; urgence et menace (salaire suspendu, date butoir) ; lien affiché (`https://www.valtorine.example/…`) différent de la cible réelle (`http://valtorine-paie.example.net/…`, en HTTP, et identifiant du salarié dans l'URL) ; `X-Mailer: PHPMailer` (envoi par script, pas par la messagerie de l'entreprise) ; `Message-ID` du domaine sosie ; demande de coordonnées bancaires par mail, que les RH ne font pas.
- **M5** : avec `p=reject`, le serveur du fournisseur aurait **refusé** le mail : il ne serait jamais arrivé. On commence par `p=none` pour **observer** (rapports `rua`) tous les services qui envoient légitimement au nom du domaine (outil de paie, newsletter, CRM, imprimante qui envoie des scans) et les autoriser dans SPF ou DKIM ; passer directement en `reject` ferait disparaître leurs mails. Puis `quarantine`, puis `reject`. Rester en `p=none` des années, en revanche, ne protège de rien.

## Pièges fréquents

- MX pointant vers un CNAME, ou vers une adresse IP : interdit, le MX désigne un nom qui a un enregistrement A.
- Série du SOA non augmentée après l'ajout du MX.
- `relayhost = mail.valtorine.internal:1025` sans crochets : Postfix cherche le **MX** de ce nom au lieu de son adresse.
- Mail à `root` qui reste dans `mailq` : `proxy` injoignable sur 1025 (Mailpit arrêté), ou nom `mail` non résolu par `app`.
- `OnFailure=` placé dans la section `[Service]` : il doit être dans `[Unit]`.

## Kit de rattrapage

`main.cf`, `virtual`, les deux unités et les lignes de zone ci-dessus.

# Phase 5 — Premiers conteneurs

## Corrigé

```dockerfile
# ~/livraisons/Dockerfile
FROM php:8.4-apache
COPY index.php /var/www/html/index.php
EXPOSE 80
```

```bash
sudo docker build -t valtorine/livraisons:1.0 ~/livraisons
sudo docker run -d --name livraisons --restart unless-stopped \
     -e MESSAGE="Tournée du jour : 14 livraisons, départ 7h30" \
     -p 127.0.0.1:8082:80 valtorine/livraisons:1.0
curl -s http://127.0.0.1:8082
sudo docker rm -f essai
sudo docker run -d --name essai -p 127.0.0.1:8080:80 httpd:2.4     # 5.3
```

À VÉRIFIER : version de PHP disponible en variante `apache` sur Docker Hub au moment du TP (`8.4-apache` existe) ; version de `docker.io` dans Ubuntu 26.04 et sa gestion du pare-feu (iptables-nft par défaut ; un *backend* nftables natif existe depuis Docker 29, en option).

## Réponses attendues

- **Groupe `docker`** : le conteneur monte la racine de l'hôte et lit `/etc/shadow` ; il pourrait tout autant l'écrire, ou ajouter une règle sudoers. Le démon Docker tourne en root : **appartenir au groupe `docker` équivaut à être root**, sans mot de passe et sans trace dans les journaux de sudo. Alternatives : `sudo`, ou Docker *rootless* / Podman.
- **Conteneur ou VM** : distribution Alpine, mais **le noyau d'`app`** (même `uname -r`). Le conteneur partage le noyau ; il a ses propres processus (PID 1 = `sh`), son réseau, son arborescence de fichiers et ses comptes (espaces de noms, *namespaces*), ses limites de ressources (cgroups). Une faille du noyau touche donc l'hôte : l'isolation est plus faible que celle d'une VM.
- **Pare-feu** : Docker a ajouté ses propres tables (règles `DNAT` dans `nat`, chaînes `DOCKER`, `DOCKER-USER` dans `filter`). Le paquet destiné à `192.168.56.50:8080` est traduit **avant le routage** (prérouting) vers l'adresse du conteneur (`172.17.0.x`) : il n'est plus destiné à l'hôte, il traverse la chaîne `forward`, et la chaîne `input` de l'étudiant ne le voit jamais. C'est un piège bien connu (« Docker contourne UFW ») : publier sur `127.0.0.1`, ou filtrer dans la chaîne `DOCKER-USER`.
- **`latest`** : ce n'est pas « la dernière version stable », c'est une étiquette mobile. Deux déploiements le même jour peuvent obtenir des images différentes ; une mise à jour majeure arrive sans prévenir ; impossible de savoir ce qui tourne ni de revenir en arrière. En production : version précise, voire empreinte (`@sha256:…`).
- **Cache** : seules les étapes à partir de la première qui change sont refaites (ici, le `COPY`) ; `FROM` vient du cache. Les instructions qui changent souvent (le code) vont donc à la fin, après celles qui changent rarement et coûtent cher (installation de paquets).
- **Redémarrage** : le conteneur revient grâce à `--restart unless-stopped` (et au service `docker` activé au démarrage).

## Pièges fréquents

- `sudo usermod -aG docker alice` fait par réflexe, avant d'avoir lu 5.1.
- Port `8081` déjà pris par phpMyAdmin : « address already in use ».
- Après `systemctl restart nftables` avec `flush ruleset` : les conteneurs ne sortent plus sur Internet et les ports publiés ne répondent plus, jusqu'à `systemctl restart docker`.
- `docker build` lancé sans chemin de contexte, ou `Dockerfile` mal nommé (`dockerfile.txt` sous un éditeur Windows).
- Mémoire : Apache, MariaDB, bind9 et Docker sur 1 Go. Si `app` manque de mémoire (`free -h`, OOM dans `journalctl -k`), passer la VM à 1,5 Go.

## Kit de rattrapage

Le `Dockerfile` et les commandes `docker` ci-dessus.

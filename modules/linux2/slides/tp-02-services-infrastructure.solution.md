---
marp: true
theme: eliden
paginate: true
title: "TP 2 — Services d'infrastructure : correction"
lang: fr-FR
---

<!-- _class: titre -->
<!-- _paginate: skip -->

### Correction

# TP 2 — Services d'infrastructure

**Renan DARCEL**

<!--
Deck formateur, à projeter : jamais distribué (suffixe .solution, exclu de l'archive étudiant).
Une partie par phase, au point de synchronisation suivant ; la partie 06 clôt la journée (≈ 10 min). Le détail complet est dans tp-02-services-infrastructure.solution.md.
Faire parler les étudiants avant d'afficher un tableau de réponses.
-->

---

<!-- _class: chapitre -->

### 01

# Le frontal

---

## sudo systemd-machine-id-setup

```bash
sudo hostnamectl set-hostname proxy          # + ligne 127.0.1.1 de /etc/hosts
sudo netplan try                             # 192.168.56.40/24
sudo rm /etc/machine-id && sudo systemd-machine-id-setup
sudo rm /etc/ssh/ssh_host_* && sudo ssh-keygen -A
sudo reboot
```

| Question | Réponse |
|---|---|
| Clé déjà acceptée ? | `authorized_keys` et le durcissement **font partie de l'image** |
| Clés d'hôte en double ? | en voler une permet d'**usurper l'autre** serveur, sans alerte SSH |
| `machine-id` en double ? | même identifiant DHCP → **même adresse** possible ; journaux confondus |

<!--
Pièges : app allumée pendant la personnalisation (deux machines en .50) ; clone sans nouvelles adresses MAC.
« REMOTE HOST IDENTIFICATION HAS CHANGED » sur le poste : ssh-keygen -R 192.168.56.50, puis vérifier l'empreinte.
-->

---

## openssl req -new -key proxy.key -out proxy.csr

| Étape | Où | Ce qui circule |
|---|---|---|
| 1. Générer la clé et la demande | `proxy` | — |
| 2. Envoyer la demande | `proxy` → `app` | `proxy.csr` (clé **publique**) |
| 3. Signer avec la CA | `app` | — |
| 4. Rapporter le certificat | `app` → `proxy` | `proxy.crt`, `ca.crt` (publics) |

**Pourquoi c'est mieux qu'au TP1 ?** La clé privée ne quitte **jamais** la machine qui l'utilise.

<!--
C'est le modèle de toutes les CA publiques.
Signature : openssl x509 -req -in proxy.csr -CA ca.crt -CAkey ca.key -CAcreateserial -days 397 -sha256 -copy_extensions copy -out proxy.crt
Piège : -copy_extensions copy oublié, le certificat n'a pas de SAN.
-->

---

## sudo nginx -T

```nginx
location / {
    proxy_pass https://192.168.56.50;       # app.valtorine.internal en phase 3

    proxy_ssl_verify on;
    proxy_ssl_trusted_certificate /etc/ssl/certs/ca-certificates.crt;
    proxy_ssl_server_name on;               # envoie le nom en SNI
    proxy_ssl_name $host;                   # le nom attendu dans le certificat

    proxy_set_header Host              $host;
    proxy_set_header X-Forwarded-For   $proxy_add_x_forwarded_for;
    proxy_set_header X-Forwarded-Proto $scheme;
}
```

**Piège** : sans `proxy_ssl_name`, nginx attend un autre nom → **502**.

<!--
Sans proxy_ssl_name, nginx cherche 192.168.56.50 dans le certificat d'app. Message dans /var/log/nginx/error.log : « upstream SSL certificate does not match ».
Autre piège : le fichier hosts du poste non modifié, on teste encore app en direct.
-->

---

## curl -I https://www.valtorine.internal

| Question | Réponse |
|---|---|
| Apports d'un frontal ? | **un seul point exposé** ; TLS centralisé ; filtrage en amont ; journaux unifiés ; répartition de charge ; maintenance d'`app` invisible |
| Sans l'en-tête `Host` ? | Apache reçoit le nom de l'amont → **site par défaut**, 403 |
| HTTP vers `app` ? | mots de passe et cookies **en clair** sur le réseau interne ; acceptable sur une même machine ou un lien dédié |

---

## sudo a2enconf remoteip

```apache
RemoteIPHeader        X-Forwarded-For
RemoteIPInternalProxy 192.168.56.40
```

| Question | Réponse |
|---|---|
| IP vue avant ? | `192.168.56.40` **pour tout le monde** : fail2ban bannirait le proxy, une enquête n'identifierait personne |
| `RemoteIPTrustedProxy` ? | refuse les **adresses privées** comme client ; or le poste est en `192.168.56.1` |
| Ne croire que `proxy` ? | `X-Forwarded-For` s'écrit à la main : on **falsifierait** les journaux et les listes blanches |

---

<!-- _class: chapitre -->

### 02

# Durcir le frontal

---

## sudo nft list ruleset

```bash
table inet filtre {
    chain input {
        type filter hook input priority filter; policy drop;
        iif lo accept
        ct state established,related accept
        ct state invalid drop
        meta l4proto { icmp, ipv6-icmp } accept
        ip saddr 192.168.56.0/24 tcp dport 22 accept
        ip saddr 192.168.56.40 tcp dport { 80, 443 } accept
        limit rate 5/minute log prefix "nft-refus: "
    }
}
```

Le port 53 s'ajoute en phase 3.

<!--
Ordre de la dernière ligne : limit AVANT log, sinon tout est journalisé sans limite. Pas besoin de drop : la politique s'en charge.
Toujours vérifier avec nft -c -f avant d'appliquer, une session SSH ouverte.
-->

---

## sudo systemctl stop apache2

| Test | Résultat | Pourquoi |
|---|---|---|
| `app` en direct, **depuis le poste** | délai dépassé | paquet jeté : c'est le seul test qui prouve le filtrage |
| … depuis `app` | répond | passe par `lo`, accepté |
| … depuis `proxy` | répond | c'est l'adresse autorisée |
| Apache arrêté | **502** | l'amont refuse la connexion (**504** s'il ne répond pas du tout) |
| phpMyAdmin, SFTP | fonctionnent | tout passe par **SSH**, port 22 |

---

## sudo nginx -t

```nginx
# /etc/nginx/conf.d/limites.conf
limit_req_zone $binary_remote_addr zone=connexion:10m rate=10r/m;

# dans le serveur de l'intranet
location = /wp-login.php {
    limit_req zone=connexion burst=5 nodelay;
    limit_req_status 429;
    include snippets/vers-app.conf;     # proxy_pass et proxy_*
}
```

- **6 réponses 200**, puis 429 : 1 requête + 5 de rafale ; ensuite 1 toutes les 6 s
- WordPress seul **ne bloque rien** : il faut une extension, ou le frontal
- NAT d'entreprise : une limite trop basse bloque **tous** les salariés → mesurer d'abord

<!--
Le fichier snippets/vers-app.conf regroupe les directives proxy_* communes aux deux location ; les répéter est juste aussi.
Pièges : limit_req_zone dans un bloc server ; location sans proxy_pass (404).
-->

---

## fail2ban-regex access.log nginx-wp-login.conf

```ini
# filter.d/nginx-wp-login.conf, section [Definition]
failregex = ^<HOST> \S+ \S+ \[[^]]*\] "POST /wp-login\.php[^"]*" (200|429)
```

```ini
# jail.d/valtorine.conf
[nginx-wp-login]
enabled  = true
port     = http,https
logpath  = /var/log/nginx/access.log
maxretry = 5
findtime = 10m
bantime  = 1h
banaction = nftables-multiport
```

<!--
POINT À DIRE : l'indice distribué contenait une erreur, \[[^]]+\] au lieu de \[[^]]*\]. fail2ban retire la date de la ligne AVANT d'appliquer le filtre : il ne reste que [], et « + » exige au moins un caractère. Résultat : 0 matched. Ceux qui ont testé avec fail2ban-regex l'ont vu : c'est tout l'intérêt de tester.
Corrigé testé avec fail2ban 0.11.2 ; à confirmer avec la version de la 26.04.
-->

---

## sudo fail2ban-client status nginx-wp-login

| Question | Réponse |
|---|---|
| Codes de WordPress ? | faux : **200** (formulaire réaffiché) ; juste : **302**. Pas de 401 : ce n'est pas l'authentification HTTP |
| `limit_req` ou fail2ban ? | nginx **ralentit**, avant WordPress ; fail2ban lit les journaux **après coup** et coupe la connexion |
| Pourquoi au frontal ? | ni PHP ni base sollicités ; protège **toutes** les applications |
| Face à un *botnet* ? | un essai par adresse passe **sous le seuil** → mots de passe forts, double authentification |

<!--
Ne pas oublier : lever le bannissement d'app (fail2ban-client set nginx-wp-login unbanip 192.168.56.50), sinon ses mails n'arrivent pas en phase 4… si l'action bannit tous les ports.
Étudiant banni lui-même : console VirtualBox, fail2ban-client unban --all.
-->

---

## nmap -p 443 --script http-enum 192.168.56.40

```ini
# filter.d/nginx-scan.conf — maxretry = 1
failregex = ^<HOST> \S+ \S+ \[[^]]*\] "[A-Z]+ [^"]*(/\.env|/\.git/|phpmyadmin)[^"]*"

# filter.d/nginx-404.conf — maxretry = 30 en 1 min
failregex = ^<HOST> \S+ \S+ \[[^]]*\] "[A-Z]+ [^"]*" 404
ignoreregex = \.(ico|png|jpg|css|js)
```

- **Ce qui trahit le scan** : le volume, les **404**, les chemins ; le `User-Agent` aussi, mais il se change
- **Faux positif** : un salarié sur une page aux images manquantes → ignorer les fichiers statiques, régler le seuil, `ignoreip`

---

<!-- _class: chapitre -->

### 03

# Le DNS interne

---

## sudo named-checkconf

```text
acl interne { 127.0.0.0/8; ::1; 192.168.56.0/24; };

options {
    recursion yes;
    allow-recursion { interne; };       // pas de résolveur ouvert
    allow-query     { interne; };
    allow-transfer  { none; };          // pas d'AXFR
    forwarders { 10.0.2.3; };           // DNS de la carte NAT
    forward only;
    version "non communiquée";
};
```

Et dans nftables : le port 53 en **UDP et TCP**, depuis `192.168.56.0/24`.

<!--
Règle nftables : ip saddr 192.168.56.0/24 meta l4proto { tcp, udp } th dport 53 accept
Si SERVFAIL sur des domaines signés : le relais DNS de VirtualBox peut mal transmettre DNSSEC (dnssec-validation no, en l'expliquant).
-->

---

## sudo named-checkzone valtorine.internal db

```dns
$TTL 3600
@         IN SOA   ns.valtorine.internal. admins.valtorine.internal. (
                   2026121101 3600 900 604800 300 )
          IN NS    ns.valtorine.internal.
ns        IN A     192.168.56.50
app       IN A     192.168.56.50
proxy     IN A     192.168.56.40
www       IN CNAME proxy
intranet  IN CNAME proxy
```

- **Point final oublié** : `ns.valtorine.internal` → `ns.valtorine.internal.valtorine.internal.`
- **A ou CNAME** : les deux sont justes ; CNAME, une seule adresse à changer

<!--
Zone inverse 56.168.192.in-addr.arpa : 40 IN PTR proxy.valtorine.internal. et 50 IN PTR app.valtorine.internal.
Piège : fichiers de zone illisibles par le compte bind.
-->

---

## dig axfr valtorine.internal @192.168.56.50

| Question | Réponse |
|---|---|
| Autorité ou résolveur ? | l'un **connaît** sa zone ; l'autre **va chercher** pour le client et garde en cache. `app` fait les deux |
| Amplification ? | petite requête, adresse de la victime **usurpée**, grosse réponse envoyée à la victime → `allow-recursion` |
| Pourquoi TCP ? | réponses trop grosses pour UDP, transferts de zone |
| Série du SOA ? | dit aux secondaires de recharger ; `AAAAMMJJNN` |
| AXFR ? | refusé ; ouvert, il livre la **carte du réseau** |
| Les postes ? | par **DHCP**, ou par Active Directory |

---

<!-- _class: chapitre -->

### 04

# Le mail

---

## postconf -n

```ini
relayhost = [mail.valtorine.internal]:1025
inet_interfaces = loopback-only
mydestination =
virtual_alias_maps = hash:/etc/postfix/virtual
```

| Question | Réponse |
|---|---|
| `curl … \| sudo bash` ? | exécuter en root un script **que personne n'a lu** |
| Ports de Mailpit ? | 1025 ouvert à `app` ; 8025 local : il montre **tous les mails**, sans mot de passe |
| Relais ouvert ? | transmet pour **n'importe qui** → spam, puis liste noire |

<!--
virtual : root@app.valtorine.internal admins@valtorine.internal, puis postmap.
Les crochets de relayhost : sans eux, Postfix cherche le MX du nom au lieu de son adresse.
Mail bloqué dans mailq : Mailpit arrêté, nom mail non résolu, ou app encore bannie par fail2ban.
À VÉRIFIER sur la 26.04 : type de table hash: disponible (postconf -m), sinon lmdb:.
-->

---

## systemctl cat alerte-mail@.service

```ini
# alerte-mail@.service
[Service]
Type=oneshot
ExecStart=/bin/sh -c 'systemctl status --full "%i" \
    | mail -s "[app] échec de %i" admins@valtorine.internal'

# sauvegarde-intranet.service
[Unit]
OnFailure=alerte-mail@%n.service
```

**Quoi envoyer, et à qui ?** Seulement ce qui **demande une action**, à une **adresse de groupe** : une personne part en vacances.

<!--
Piège : OnFailure= dans [Service] au lieu de [Unit].
-->

---

## dig +short TXT _dmarc.valtorine.internal

```dns
@       IN MX   10 mail.valtorine.internal.
@       IN TXT  "v=spf1 a:mail.valtorine.internal -all"
_dmarc  IN TXT  "v=DMARC1; p=reject; rua=mailto:dmarc@valtorine.internal"
mail    IN A    192.168.56.40
```

Pour les trois domaines réels, le mieux protégé est celui qui cumule `-all` **et** `p=reject`.

<!--
Les valeurs des domaines réels changent : relancer les dig en direct avec la salle plutôt que de projeter des résultats.
Ne pas oublier d'augmenter la série du SOA.
-->

---

## less mail-suspect.eml

```text
Return-Path: <bounce-7731@va1torine-rh.example>        ← M2 : un 1, pas un l
Received: … by store3.messagerie-pro.example
Received: from … (unknown [203.0.113.66])              ← M1 : le vrai serveur
        by mx1.messagerie-pro.example
Received: from [192.168.1.23] (helo=PC-COMPTA)         ← inventé
        by mail.valtorine.example
From: "Valtorine - Service RH" <rh@valtorine.example>  ← M2 : ce que lit l'humain
```

- **M1** : on lit **de bas en haut**, et on ne croit que les serveurs du destinataire
- **M2** : SPF vérifie l'**enveloppe** (`Return-Path`), pas le `From`

---

## grep -A3 Authentication mail-suspect.eml

| **M3** | Domaine vérifié | Verdict | Aligné avec le `From` ? |
|---|---|---|---|
| SPF | `va1torine-rh.example` | **pass** | non |
| DKIM | aucun | none | non |
| **DMARC** | `valtorine.example` | **fail** | rien ne passe pour **ce** domaine |

L'attaquant a le droit d'envoyer… **pour son propre domaine**. DMARC exige l'**alignement** avec le domaine affiché.

<!--
C'est la diapo clé de la phase : prendre le temps. Faire reformuler par un étudiant : « SPF pass ne veut pas dire que le mail est légitime ».
-->

---

## grep -E "Reply-To|href" mail-suspect.eml

**M4** — les autres indices :

- `Reply-To` vers un webmail gratuit
- urgence et menace : salaire **suspendu**
- lien affiché ≠ lien réel, en HTTP, avec l'identifiant du salarié
- `X-Mailer: PHPMailer` : un script, pas une messagerie

**M5** — `p=reject` : le mail **n'arrive jamais**. On commence par `p=none` pour **recenser** les envois légitimes (paie, newsletter, imprimantes), sinon on les perd. Puis `quarantine`, puis `reject`.

---

<!-- _class: chapitre -->

### 05

# Premiers conteneurs

---

## sudo docker run --rm -v /:/hote alpine ls /hote

Cette commande lit **tout** l'hôte, `/etc/shadow` compris : le groupe `docker` **équivaut à root**.

| | Partagé avec l'hôte | Propre au conteneur |
|---|---|---|
| **Noyau** | ✔ (même `uname -r`) | |
| Processus, réseau, fichiers | | ✔ (*namespaces*) |
| Limites de mémoire et processeur | | ✔ (*cgroups*) |

Une faille du **noyau** touche donc l'hôte : isolation plus faible qu'une VM.

---

## sudo nft list table ip nat

<div class="colonnes d-1-2">
<div>

Pourquoi le port 8080 répond malgré `policy drop` :

- Docker **traduit** l'adresse (DNAT) avant le routage
- le paquet n'est plus destiné à l'hôte
- il passe par `forward` : **`input` ne le voit jamais**

La parade : `-p 127.0.0.1:8080:80`

</div>
<div class="pile">
<div>Paquet vers app:8080</div>
<div>prerouting : DNAT</div>
<div>forward (Docker accepte)</div>
<div>Conteneur 172.17.0.2:80</div>
</div>
</div>

<!--
« Docker contourne le pare-feu » : piège très répandu en production, avec UFW aussi. Autre parade : filtrer dans la chaîne DOCKER-USER.
-->

---

## sudo docker build -t valtorine/livraisons:1.0 .

```dockerfile
FROM php:8.4-apache
COPY index.php /var/www/html/index.php
EXPOSE 80
```

```bash
sudo docker run -d --name livraisons --restart unless-stopped \
     -e MESSAGE="14 livraisons" -p 127.0.0.1:8082:80 valtorine/livraisons:1.0
```

- **`latest`** : une étiquette **mobile** ; on ne sait ni ce qui tourne, ni revenir en arrière
- **Cache** : tout ce qui suit la première étape modifiée est refait → le code **à la fin**
- **Redémarrage** : `--restart unless-stopped`

---

<!-- _class: chapitre -->

### 06

# Bilan

<!--
⏱ Clôture de la journée — 10 min
-->

---

## diff -y matin.txt soir.txt

| Ce matin | Ce soir |
|---|---|
| `app` exposée à tout le monde | un **frontal**, `app` ne parle qu'à lui |
| mots de passe essayés à l'infini | limite de débit, **bannissement**, scans détectés |
| des noms dans un fichier `hosts` | un **DNS interne** |
| une sauvegarde qui échoue en silence | une **alerte par mail** |
| « SPF pass, donc c'est bon » | vous savez lire un **en-tête** |
| une application = un serveur | une **image**, un conteneur |

---

## ls jalons/

| Jalon | La preuve en une commande |
|---|---|
| **J4** · Frontal | `sudo fail2ban-client status` sur `proxy`, et `app` injoignable en direct depuis le poste |
| **J5** · DNS et mail | `dig @192.168.56.50 intranet.valtorine.internal`, et une alerte dans Mailpit |
| **J6** · Docker | `sudo docker ps` : publié sur `127.0.0.1` seulement |

Pas fini ? **Rattrapage** au début du jour 3.

<!--
Avant la pause : rappeler l'instantané et l'export .ova des deux VM (cadre pédagogique).
-->

---

<!-- _class: sombre -->

<div class="punch">

Deux serveurs, une dizaine de services, **tout à la main**.

S'ils brûlent cette nuit, combien de temps pour les refaire **à l'identique** ?

</div>

**Jour 3** : docker compose et Ansible.

---
marp: true
theme: eliden
paginate: true
title: "Linux — Services en production : services d'infrastructure"
lang: fr-FR
---

<!-- _class: titre -->
<!-- _paginate: skip -->

### Jour 2

# Services d'infrastructure

**Renan DARCEL**

<!--
Un chapitre par phase du TP2, présenté en ouverture du créneau (10 à 15 min) : C6 frontal, C7 durcissement, C8 DNS, C9 messagerie, C10 conteneurs.
Règle suivie : ces diapos sont distribuées avec le TP. Elles posent les notions sans répondre aux questions du TP ; les réponses vont dans le deck de correction. Exemples en example.org / example.net, jamais les domaines ni les valeurs du TP.
Questions du TP volontairement non traitées ici : apports d'un reverse proxy, clés d'hôte et machine-id en double, IP vue par Apache, confiance dans X-Forwarded-For ; ralentir ou bannir, codes de WordPress, faux positifs ; autorité / résolveur, résolveur ouvert, TCP, série du SOA, transfert de zone, A ou CNAME ; relais ouvert, alignement DMARC, p=none ; groupe docker, ports publiés et nftables, latest, cache des couches.
-->

---

## cat sommaire.txt

1. Le frontal
2. Durcir le frontal
3. Le DNS
4. La messagerie
5. Les conteneurs

---

<!-- _class: chapitre -->

### 01

# Le frontal

<!--
⏱ début du C6 — 10 min
-->

---

## VBoxManage clonevm app --name proxy

Une **image de base** (*golden image*) : un système installé une fois, propre, durci, qu'on **duplique**.

- dans VirtualBox : un instantané qu'on clone
- dans le cloud : une image (AMI, image Azure) qu'on instancie
- en conteneurs : une image de base (`FROM`)

Un clone est une **copie exacte** : nom, adresses, identifiant de machine, clés SSH… tout ce qui devrait être **unique** est dupliqué.

<div class="question">Que faut-il changer pour qu'un clone devienne une machine à part entière ?</div>

<!--
Le TP donne la liste (nom, adresse, machine-id, clés d'hôte SSH) et fait chercher les conséquences d'un doublon : ne pas les donner ici.
Dans le cloud, cloud-init s'en charge au premier démarrage ; au TP3, Ansible fera la personnalisation.
-->

---

## curl -v https://www.example.org

<div class="colonnes d-1-2">
<div>

Un **reverse proxy** reçoit les requêtes **à la place** des serveurs d'application, et les leur transmet.

- pour le client, c'est **le** serveur
- pour l'application, c'est **un client**
- il peut parler à plusieurs applications, sur plusieurs serveurs

</div>
<div class="pile">
<div>Navigateur</div>
<div>Reverse proxy (frontal)</div>
<div>Serveur d'application</div>
</div>
</div>

<div class="question">À votre avis, pourquoi en mettre un devant chaque application ?</div>

<!--
Ne pas lister les apports : c'est la question 1.2 du TP. Laisser la question ouverte, les réponses viendront au point de synchronisation.
Exemples d'outils : nginx, HAProxy, Traefik, Caddy, Apache (mod_proxy) ; et les services des hébergeurs (répartiteurs de charge, CDN).
-->

---

## nginx -T

```nginx
server {
    listen 443 ssl;
    server_name shop.example.org;
    ssl_certificate     /etc/ssl/certs/shop.crt;
    ssl_certificate_key /etc/ssl/private/shop.key;

    location / {
        proxy_pass http://10.0.0.21:8080;      # l'« amont » (upstream)
        proxy_set_header Host $host;
    }
}
```

**Terminaison TLS** : le chiffrement s'arrête au frontal, qui ouvre **une autre connexion** vers l'amont.

<!--
nginx -T affiche toute la configuration chargée : pratique pour vérifier ce qui est réellement appliqué (comme sshd -T).
Exemple volontairement différent du TP (HTTP vers l'amont, un seul nom) : le TP demande de chiffrer vers app et de vérifier son certificat, et de dire ce qu'on perdrait en HTTP.
-->

---

## grep X-Forwarded /etc/nginx/proxy_params

Le frontal ouvre sa propre connexion : l'application ne voit plus le client, seulement le frontal. Il transmet donc des **en-têtes** :

| En-tête | Contient |
|---|---|
| `Host` | le nom demandé par le client |
| `X-Forwarded-For` | l'adresse du client, puis celle de chaque proxy traversé |
| `X-Forwarded-Proto` | `http` ou `https` côté client |

```text
X-Forwarded-For: 203.0.113.7, 198.51.100.4
```

<!--
Lecture de l'exemple : client 203.0.113.7, puis un premier proxy 198.51.100.4 ; le dernier proxy n'y figure pas (c'est l'adresse source de la connexion).
Norme équivalente : l'en-tête Forwarded (RFC 7239), moins répandu.
Ne pas traiter la question de confiance (qui a le droit d'écrire cet en-tête) : question 1.5 du TP.
-->

---

<!-- _class: chapitre -->

### 02

# Durcir le frontal

<!--
⏱ début du C7 — 10 min
-->

---

## man 8 nft

**Défense en profondeur** : plusieurs barrières indépendantes, pour qu'une seule défaillance ne suffise pas.

<div class="pile">
<div>Pare-feu : qui peut joindre quoi</div>
<div>Frontal : ralentir, bannir, filtrer</div>
<div>Application : mots de passe, droits, mises à jour</div>
<div>Système : comptes, journaux, sauvegardes</div>
</div>

Règle d'or du pare-feu : **tout refuser par défaut**, puis n'ouvrir que ce qui est prévu.

<!--
Reprendre le vocabulaire nftables si besoin : table, chaîne, point d'accroche (input, forward), politique par défaut. Le TP donne un point de départ.
-->

---

## nginx -t

**Limiter le débit** : au-delà d'un nombre de requêtes par client et par période, le serveur refuse.

```nginx
limit_req_zone $binary_remote_addr zone=api:10m rate=60r/m;

location /api/ {
    limit_req zone=api burst=20;
    proxy_pass http://10.0.0.21:8080;
}
```

- `rate` : le débit autorisé, en continu
- `burst` : la rafale tolérée au-dessus, avant de refuser
- au-delà : code **503** par défaut… modifiable

<!--
Exemple sur une API, pas sur la page de connexion du TP. Image possible : un seau percé (leaky bucket), qui se vide au débit rate et déborde au-delà de burst.
Le TP fait choisir le code (429) et mesurer combien de requêtes passent : ne pas faire le calcul ici.
-->

---

## fail2ban-client status

**fail2ban** lit les journaux et **bannit** les adresses qui se comportent mal.

<div class="pile">
<div>Journal : une ligne par requête ou connexion</div>
<div>Filtre : une expression qui repère les échecs</div>
<div>Prison : combien d'échecs, en combien de temps</div>
<div>Action : bannir l'adresse dans le pare-feu</div>
</div>

Toujours **tester un filtre** sur un vrai journal avant de l'activer : `fail2ban-regex`.

<!--
Prison livrée par défaut : sshd. Le TP écrit deux prisons pour nginx.
Point de vigilance pour la séance : tester depuis une autre machine que la sienne, sinon on se bannit soi-même (le TP le précise).
-->

---

## nikto -h https://www.example.org

Avant d'attaquer, on **balaie** : un scanner essaie des centaines d'adresses connues en quelques secondes.

| Outil | Ce qu'il cherche |
|---|---|
| `nmap` (scripts `http-*`) | services, versions, pages connues |
| `nikto` | fichiers oubliés, configurations dangereuses |
| `gobuster`, `ffuf` | dossiers et fichiers cachés, par dictionnaire |

Une détection automatique se trompe parfois : un **faux positif** bannit un utilisateur légitime.

<!--
Rappel légal : scanner un système sans autorisation est une infraction (article 323-1 du Code pénal). En TP, on ne scanne que ses propres VM.
Ne pas donner d'exemple de faux positif : c'est la dernière question de la phase 2.
-->

---

<!-- _class: chapitre -->

### 03

# Le DNS

<!--
⏱ début du C8 — 10 min
-->

---

## dig +trace www.example.org

<div class="colonnes d-1-2">
<div>

Le DNS est un **annuaire distribué** : chaque niveau **délègue** le suivant.

- la racine connaît les serveurs de `.org`
- `.org` connaît ceux d'`example.org`
- ceux d'`example.org` connaissent `www`

Chaque domaine est servi par **ses** serveurs, désignés par des enregistrements `NS`.

</div>
<div class="pile">
<div>Racine « . »</div>
<div>.org</div>
<div>example.org</div>
<div>www.example.org = 192.0.2.80</div>
</div>
</div>

<!--
Rappel : vu en réseau. Ne pas définir ici « faisant autorité » et « résolveur » : c'est la première question de la phase 3.
-->

---

## cat /etc/bind/db.example.org

```dns
$TTL 3600
@     IN SOA  ns1.example.org. hostmaster.example.org. (
              2026121101 3600 900 604800 300 )
      IN NS   ns1.example.org.
      IN MX   10 mail.example.org.
ns1   IN A    192.0.2.53
mail  IN A    192.0.2.25
web   IN A    192.0.2.80
www   IN CNAME web
```

| `A` / `AAAA` | `CNAME` | `MX` | `NS` | `PTR` | `TXT` |
|---|---|---|---|---|---|
| nom → IPv4 / IPv6 | alias | serveur de mail | serveur du domaine | IP → nom | texte (SPF…) |

<!--
@ = le nom de la zone ; un nom sans point final est complété par la zone.
Les champs du SOA (série, durées) : le TP fait chercher à quoi sert la série ; ne pas l'expliquer ici.
PTR : dans une zone inverse, 80.2.0.192.in-addr.arpa.
-->

---

## dig +dnssec www.example.org

Le DNS est une **cible**, et un **outil** pour l'attaquant :

- **empoisonnement de cache** : faire croire à un résolveur une fausse réponse (faille Kaminsky, 2008) → parade : **DNSSEC**
- **typosquatting** : `examp1e.org` enregistré pour le phishing
- **tunnel DNS** : faire sortir des données dans des requêtes DNS, souvent autorisées partout
- **reconnaissance** : tout ce qu'un domaine publie renseigne l'attaquant

<!--
DNSSEC : les réponses sont signées, le résolveur vérifie la chaîne de signatures depuis la racine (piste « pour aller plus loin » du TP).
Les risques propres à la configuration d'un serveur (récursion, transfert de zone) sont des questions du TP : ne pas les traiter ici.
-->

---

<!-- _class: chapitre -->

### 04

# La messagerie

<!--
⏱ début du C9 — 15 min
-->

---

## dig +short MX example.org

<div class="colonnes d-1-2">
<div>

- Le logiciel de messagerie **dépose** le mail chez son fournisseur (port **587**, authentifié)
- Le serveur d'envoi cherche le **MX** du domaine destinataire dans le DNS
- Il livre au serveur de réception (port **25**)
- Le destinataire **relève** sa boîte (IMAP, port **993**)

</div>
<div class="pile">
<div>Logiciel de messagerie</div>
<div>Serveur d'envoi (MTA)</div>
<div>DNS : MX du domaine</div>
<div>Serveur de réception (MX)</div>
<div>Boîte du destinataire</div>
</div>
</div>

<!--
Vocabulaire : MUA (le logiciel : Outlook, Thunderbird), MTA (le serveur qui transporte : Postfix, Exchange Online), MDA / IMAP (la boîte : Dovecot).
Chaque serveur traversé ajoute un en-tête Received en haut du mail : c'est le carnet de route du message.
Port 25 : entre serveurs ; 587 (ou 465) : dépôt par un utilisateur authentifié. Beaucoup de fournisseurs d'accès bloquent le 25 sortant des particuliers, contre les machines infectées qui envoient du spam.
-->

---

## nc mail.example.org 25

<div class="log">

```text
220 mail.example.org ESMTP
EHLO serveur.example.net
MAIL FROM:<facturation@example.net>       ← l'enveloppe
RCPT TO:<compta@example.org>
DATA
From: "Service facturation" <facturation@example.net>   ← ce que lit l'humain
Subject: Facture de novembre
.
250 OK: queued
```

</div>

Deux expéditeurs : celui de l'**enveloppe** (`MAIL FROM`) et celui de l'**en-tête** (`From:`).

<div class="question">Qui vérifie qu'ils disent la vérité ?</div>

<!--
Réponse à faire chercher : SMTP lui-même, personne. Le protocole date de 1982, quand les serveurs se faisaient confiance. Les deux adresses peuvent être différentes, et fausses, toutes les deux.
L'enveloppe devient l'en-tête Return-Path à la livraison ; c'est là que partent les erreurs (rebonds).
Ne pas aller plus loin ici : la comparaison des deux domaines est l'objet de l'analyse du TP.
-->

---

## postconf -n

Un serveur Linux n'a pas besoin d'un serveur de mail complet pour **envoyer**.

| Rôle de Postfix | Reçoit du réseau ? | Livre lui-même ? | Usage |
|---|---|---|---|
| **Site Internet** | oui | oui | un vrai serveur de messagerie |
| **Satellite** | non | non : tout part vers un **relais** | les serveurs d'une entreprise |
| **Local seulement** | non | non : rien ne sort | une machine isolée |

Le relais est désigné par `relayhost` : c'est le serveur de mail de l'entreprise, ou celui du fournisseur.

<!--
Les choix correspondent aux écrans de debconf à l'installation de Postfix.
Variante plus légère pour le rôle satellite : msmtp ou nullmailer, sans démon.
Ne pas traiter ici inet_interfaces et le relais ouvert : questions du TP.
-->

---

## mail -s "Test" root

Qui envoie des mails sur un serveur ?

<div class="cartes">
<div>

**systemd**

une unité en échec, avec `OnFailure=`

</div>
<div>

**cron**

la sortie de chaque tâche planifiée

</div>
<div>

**Mises à jour**

le rapport d'`unattended-upgrades`

</div>
<div>

**Sécurité**

fail2ban, auditd, smartd (disques)…

</div>
</div>

Sans relais configuré, ces mails restent **sur le serveur**, et personne ne les lit.

<!--
Le TP branche l'échec de la sauvegarde (OnFailure) et le rapport des mises à jour.
Mailpit : un faux serveur de réception, outil de test classique ; il garde tout et affiche les mails dans une page web. Il simule ici le fournisseur de messagerie de Valtorine.
-->

---

## swaks --from pdg@example.org

N'importe qui peut écrire `From: pdg@example.org` : c'est la base de l'**usurpation**.

- **Phishing** : faux service informatique, fausse banque, faux colis
- **Fraude au président** : un faux dirigeant demande un virement urgent
- **Faux RIB** : un faux fournisseur change ses coordonnées bancaires

Trois mécanismes, tous publiés **dans le DNS du domaine**, permettent au destinataire de vérifier.

<!--
swaks : outil de test SMTP ; la commande enverrait réellement un mail usurpé, à ne lancer que sur un serveur de test.
La fraude au président et le changement de RIB sont parmi les escroqueries les plus coûteuses pour les entreprises (voir cybermalveillance.gouv.fr) ; ne pas citer de chiffres sans les avoir vérifiés.
-->

---

## dig +short TXT example.org

**SPF** : la liste des serveurs autorisés à envoyer pour le domaine.

```text
"v=spf1 ip4:203.0.113.0/24 include:_spf.fournisseur.example -all"
```

| Partie | Sens |
|---|---|
| `ip4:` / `ip6:` | ces adresses peuvent envoyer |
| `include:` | les serveurs autorisés par un autre domaine (le fournisseur) |
| `-all` | tout le reste : **refuser** |
| `~all` | tout le reste : accepter, mais **marquer** comme suspect |
| `?all` | tout le reste : aucun avis |

SPF vérifie l'expéditeur de l'**enveloppe**.

<!--
Limite à connaître : 10 requêtes DNS au plus pour évaluer un SPF (include, a, mx…) ; au-delà, le SPF est en erreur (permerror). Piège fréquent des domaines qui empilent les fournisseurs.
Le TP fait relever les SPF de domaines réels et comparer leur fermeté : ne pas donner ici de jugement sur un domaine précis.
-->

---

## dig +short TXT sel1._domainkey.example.org

**DKIM** : le serveur d'envoi **signe** le mail ; la clé publique est dans le DNS.

```text
DKIM-Signature: v=1; a=rsa-sha256; d=example.org; s=sel1;
    h=from:to:subject:date; bh=…; b=…
```

- `d=` : le domaine qui signe · `s=` : le **sélecteur**, qui désigne la clé
- `h=` : les en-têtes protégés · `b=` : la signature
- Un mail modifié en route → signature invalide

<!--
Même principe que les certificats du TP1 : signature par la clé privée, vérification par la clé publique ; ici, la clé publique est publiée dans le DNS au lieu d'un certificat.
Le sélecteur permet d'avoir plusieurs clés (une par fournisseur, ou pour changer de clé sans coupure).
-->

---

## dig +short TXT _dmarc.example.org

**DMARC** : ce que le domaine demande au destinataire quand les vérifications échouent.

```text
"v=DMARC1; p=quarantine; rua=mailto:dmarc@example.org"
```

| Politique `p=` | Le destinataire… |
|---|---|
| `none` | livre normalement, et envoie un rapport |
| `quarantine` | classe en indésirable |
| `reject` | refuse le mail |

DMARC exige que SPF ou DKIM réussisse **pour le bon domaine**. Lequel ? Vous le découvrirez sur un vrai cas.

<!--
rua : adresse qui reçoit les rapports agrégés (qui envoie au nom du domaine, avec quel résultat) : un outil de surveillance précieux.
Ne pas expliquer ici l'alignement (question M3 du TP), ni pourquoi on commence par p=none (M5).
Depuis 2024, Gmail et Yahoo exigent SPF, DKIM et un DMARC (au moins p=none) des gros expéditeurs.
-->

---

## grep -A1 Received message.eml

<div class="log">

```text
Received: from mx.example.org (mx.example.org [198.51.100.10])
        by boite.example.org; Mon, 7 Dec 2026 09:12:03 +0100
Received: from envoi.example.net (envoi.example.net [192.0.2.25])
        by mx.example.org; Mon, 7 Dec 2026 09:12:01 +0100
Authentication-Results: mx.example.org; spf=pass smtp.mailfrom=example.net;
        dkim=pass header.d=example.net; dmarc=pass header.from=example.net
```

</div>

- Chaque serveur **ajoute** son `Received` **en haut** du mail
- `Authentication-Results` : le verdict SPF, DKIM, DMARC du serveur de réception

<div class="question">Lesquels de ces en-têtes peut-on croire ?</div>

<!--
Ici, un mail légitime : tout est cohérent (même domaine partout, pass partout). Le TP fait analyser un mail qui ne l'est pas.
Réponse à faire chercher en TP : seuls les en-têtes ajoutés par des serveurs de confiance (ceux du destinataire) sont fiables ; l'expéditeur peut écrire ce qu'il veut sous eux.
-->

---

<!-- _class: sombre -->

<div class="punch">

SMTP croit tout ce qu'on lui dit.

SPF, DKIM et DMARC ne protègent que les domaines **qui les publient**… et les destinataires **qui les vérifient**.

</div>

---

<!-- _class: chapitre -->

### 05

# Les conteneurs

<!--
⏱ début du C10 — 10 min
-->

---

## docker run --rm -it debian:13 bash

Un **conteneur** : un ou plusieurs processus **isolés** du reste du système, avec leurs propres fichiers, réseau et limites.

| | Machine virtuelle | Conteneur |
|---|---|---|
| Démarrage | des secondes ou des minutes | moins d'une seconde |
| Taille | des gigaoctets | souvent quelques dizaines de mégaoctets |
| Isolation | forte | **plus faible** |

<div class="question">D'où vient la différence d'isolation ? Vous la mesurerez en TP.</div>

<!--
Ne pas expliquer ici ce qui est partagé avec l'hôte et ce qui est propre au conteneur : question de la phase 5. Les mots-clés namespaces et cgroups peuvent être donnés si un étudiant pose la question, sans faire le lien complet.
-->

---

## docker image ls

<div class="colonnes d-1-2">
<div>

- **Image** : un modèle en lecture seule, fait de **couches**
- **Conteneur** : une image en cours d'exécution
- **Registre** : le dépôt d'images (Docker Hub, registre de l'entreprise)
- **Dockerfile** : la recette d'une image

</div>
<div class="pile">
<div>Registre</div>
<div>Image (couches)</div>
<div>Conteneur</div>
</div>
</div>

---

## docker build -t outil:1.0 .

```dockerfile
FROM python:3.13-slim                # l'image de départ
WORKDIR /app
RUN pip install --no-cache-dir flask # une couche par instruction
COPY app.py .
EXPOSE 5000                          # documente le port
CMD ["python", "app.py"]             # la commande au démarrage
```

```bash
docker build -t outil:1.0 .
docker run -d --name outil -p 127.0.0.1:5000:5000 outil:1.0
docker logs outil ; docker exec -it outil sh
```

<!--
Exemple Python, différent de l'image PHP du TP. Ne pas commenter le choix du tag ni l'ordre des instructions : questions du TP (latest, cache).
-->

---

## docker pull nginx

Une image, c'est **du code de quelqu'un d'autre** qui tournera chez vous.

- **Provenance** : image officielle, éditeur vérifié… ou compte inconnu ?
- **Contenu** : des images piégées ont été publiées sur Docker Hub (mineurs de cryptomonnaie, portes dérobées)
- **Vulnérabilités** : l'image de base embarque des paquets, avec leurs failles connues
- **Secrets** : un mot de passe copié dans une couche y reste, même effacé ensuite

<!--
Outils : Trivy ou Grype pour lister les vulnérabilités connues d'une image ; signatures (Docker Content Trust, cosign).
Les risques propres à l'hôte (droits du démon, ports publiés et pare-feu) sont des questions du TP : ne pas les traiter ici.
-->

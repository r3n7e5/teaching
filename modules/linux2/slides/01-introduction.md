---
marp: true
theme: eliden
paginate: true
title: "Linux — Services en production : introduction"
lang: fr-FR
---

<!-- _class: titre -->
<!-- _paginate: skip -->

### Introduction

# Linux — Services en production

**Renan DARCEL**

---

## cat sommaire.txt

1. On-premises ou SaaS
2. Les technologies du module
3. HTTP vu du serveur
4. La PKI
5. Sauvegarder

<!--
Le deck se présente en morceaux : 01 et 02 au C1 (environ 15 min), puis la mission et l'installation se lisent dans le TP1 (contexte et phase 1). 03 au début du C2 (10 min), 04 au début du C3 (15 min), 05 au début du C5 (5 min).
Avant la séance : ISO Ubuntu Server 26.04 (amd64 et arm64) sur 2 ou 3 clés USB. Repérer dès le début les Mac à puce Apple (ISO arm64, noms de cartes différents).
Objectif de fin de C1 : ssh app répond par clé, mot de passe refusé, instantané installation-propre pris.
-->

---

<!-- _class: chapitre -->

### 01

# On-premises ou SaaS

<!--
⏱ 0:00 → 0:08
-->

---

## systemctl list-units --type=service

De quoi a besoin une PME de 40 salariés ?

| Service | Le plus souvent… | Dans ce module |
|---|---|---|
| Messagerie, paie, CRM | **SaaS** (Microsoft 365, logiciels en ligne) | on s'y raccorde et on sécurise |
| Site vitrine | on-premises, ou chez un hébergeur | ✔ |
| Intranet, applications internes | **on-premises** | ✔ |
| Échanges partenaires, DNS interne, sauvegardes | **on-premises** | ✔ |

<div class="question">Pourquoi presque plus aucune PME n'héberge sa messagerie ?</div>

<!--
Réponses attendues : réputation d'envoi (un serveur mal tenu finit sur les listes noires, et plus aucun mail n'arrive), antispam et antivirus coûteux à tenir, disponibilité 24 h/24, sauvegarde des boîtes, attaques permanentes. Pour 40 personnes, un abonnement coûte moins qu'une fraction d'administrateur.
Ce qui reste à l'admin même en SaaS : le DNS du domaine (MX, SPF, DKIM, DMARC), les comptes et la double authentification, les alertes envoyées par ses propres serveurs. C'est ce qu'on fera au TP2.
-->

---

## diff on-premises.txt saas.txt

<div class="colonnes">
<div>

**On-premises** : vous l'exploitez

- vous maîtrisez la configuration et les données
- vous êtes responsable de **tout** : mises à jour, sauvegardes, sécurité, disponibilité
- il faut des compétences… et quelqu'un d'astreinte

</div>
<div>

**SaaS** : vous l'achetez comme un service

- le fournisseur fait tourner le service
- vous dépendez de lui : prix, pannes, réversibilité, localisation des données
- **la sécurité reste en partie à vous** : comptes, droits, configuration

</div>
</div>

> Dans les deux cas, c'est l'administrateur qui répond quand ça ne marche plus.

<!--
Lien possible avec la cyber : une grande partie des fuites dans le cloud viennent d'une mauvaise configuration côté client (stockage laissé public, compte sans double authentification), pas d'une faille du fournisseur.
Vocabulaire : on dit « on-premises » (ou « on-prem »), avec un s ; « on-premise » sans s est une faute très répandue. Entre les deux, le cloud d'infrastructure (IaaS : VM louées chez un hébergeur) : on n'a plus le matériel, mais on administre toujours le système et les services, exactement comme dans ce module.
Localisation des données : RGPD, et lois extraterritoriales pour les fournisseurs étrangers ; c'est une question que pose la direction, l'admin doit savoir y répondre.
-->

---

## diff -y 2010.txt 2026.txt

| Hier | Aujourd'hui |
|---|---|
| un serveur physique par service | des **VM** et des **conteneurs** |
| un serveur mail dans le placard | une messagerie en ligne, et des serveurs qui envoient leurs **alertes** |
| FTP, mots de passe en clair | **SFTP**, clés, HTTPS partout |
| un certificat acheté pour 2 ans | des certificats de quelques semaines, **renouvelés automatiquement** |
| une configuration faite à la main | une configuration **décrite en code** (Ansible) et rejouable |

<!--
Le dernier point est l'objectif final du module : au TP3, reconstruire un serveur à partir de rien, par un playbook.
Durée des certificats publics : 200 jours depuis mars 2026, 100 en 2027, 47 en 2029 (CA/Browser Forum, vote SC-081). On y reviendra au chapitre PKI.
-->

---

<!-- _class: chapitre -->

### 02

# Les technologies du module

<!--
⏱ 0:08 → 0:15
-->

---

## apt list --installed

<div class="colonnes d-1-2">
<div>

Ce que vous allez installer, **couche par couche** : chacune s'appuie sur celle du dessous.

La **sécurité** traverse toutes les couches : comptes, droits, TLS, filtrage.

</div>
<div class="pile">
<div>Automatiser : Ansible, git</div>
<div>Isoler : Docker, compose</div>
<div>Publier : nginx, DNS bind9, Postfix</div>
<div>Servir : Apache, PHP-FPM, MariaDB, SFTP</div>
<div>Système : Ubuntu Server, systemd, nftables</div>
</div>
</div>

<!--
Lire la pile de bas en haut : c'est aussi l'ordre du module. On installe le système, puis les services, puis on les publie, puis on les met en conteneurs, et enfin on décrit le tout en code pour le reconstruire.
Ne pas détailler chaque outil ici : une phrase par couche suffit.
-->

---

## apt show apache2 nginx mariadb-server

| Technologie | À quoi elle sert | Alternatives courantes |
|---|---|---|
| **Apache** | serveur web, applications PHP | nginx, Caddy |
| **nginx** | reverse proxy, terminaison TLS | HAProxy, Traefik |
| **MariaDB** | base de données | MySQL, PostgreSQL |
| **bind9** | DNS faisant autorité et résolveur | Unbound, PowerDNS, DNS d'Active Directory |
| **Postfix** | envoi des mails des serveurs | Exim, msmtp |
| **Docker** | conteneurs | Podman, Kubernetes à grande échelle |
| **Ansible** | configuration décrite en code | Puppet, Salt ; Terraform pour créer l'infrastructure |

> On apprend **un** outil par besoin ; les concepts se transposent aux autres.

<!--
Message : en entreprise, ils rencontreront souvent l'alternative plutôt que l'outil du TP. Ce qui compte : le besoin (servir, publier, nommer, isoler, automatiser) et les réflexes (tester la configuration, moindre privilège, journaux).
-->

---

## curl -v https://intranet.valtorine.internal

<div class="colonnes d-1-2">
<div>

Une page d'intranet traverse **cinq couches**, chacune avec son rôle :

- le **frontal** reçoit, chiffre et filtre
- le **serveur web** choisit le site
- **PHP** exécute le code de l'application
- la **base** garde les données

</div>
<div class="pile">
<div>Navigateur du salarié</div>
<div>nginx : reverse proxy, HTTPS</div>
<div>Apache : virtual hosts</div>
<div>PHP-FPM : WordPress</div>
<div>MariaDB : les données</div>
</div>
</div>

<!--
Dérouler une requête de haut en bas : le navigateur résout le nom (DNS, TP2), ouvre une connexion TLS vers nginx, nginx vérifie et transmet à Apache, Apache reconnaît le site par son nom et passe le script à PHP-FPM, PHP interroge MariaDB, la réponse remonte.
Au premier jour, on construit le bas de la pile sur app ; ensuite, on pose nginx devant, sur proxy.
Question possible : « Où se trouve la page d'accueil : dans un fichier ou dans la base ? » Dans la base : WordPress fabrique la page à chaque requête.
-->

---

## ps -eo user,comm

Chaque couche tourne sous **son propre compte**, avec le minimum de droits.

| Couche | Compte | Peut écrire dans… |
|---|---|---|
| nginx, Apache | `www-data` | rien (sauf ses journaux, par le processus maître) |
| PHP-FPM | `www-data` (un pool par application) | **seulement** `uploads/` |
| MariaDB | `mysql` | ses propres fichiers de données |
| Les fichiers du site | `root` | — |

> Jamais **inscriptible et exécutable** à la fois.

<!--
Le message cyber du TP1. Scénario : une faille dans une extension WordPress donne à l'attaquant l'exécution de code sous www-data.
- Si www-data peut écrire le code du site : porte dérobée permanente.
- Si www-data peut écrire dans uploads/ ET que PHP s'y exécute : il dépose un webshell et l'appelle par son URL.
- Si les fichiers sont à root et uploads/ sans PHP : l'attaquant est coincé dans un compte qui ne peut presque rien modifier.
La plupart des tutoriels font chown -R www-data sur tout le site : c'est ce qu'on ne fera pas.
-->

---

<!-- _class: sombre -->

<div class="punch">

Un service qui marche n'est pas un service en production.

En production, on sait le **sécuriser**, le **surveiller**, le **sauvegarder** et le **reconstruire**.

</div>

---

<!-- _class: chapitre -->

### 03

# HTTP vu du serveur

<!--
⏱ début du C2 — 10 min
-->

---

## curl -v http://www.valtorine.internal

<div class="log">

```text
> GET / HTTP/1.1
> Host: www.valtorine.internal
> User-Agent: curl/8.18.0
>
< HTTP/1.1 200 OK
< Server: Apache/2.4.66 (Ubuntu)
< Content-Type: text/html
```

</div>

- La requête porte le **nom du site** demandé : l'en-tête `Host`
- La réponse dit **qui l'a servie** : l'en-tête `Server`… et trop de détails

<!--
Numéros de version d'exemple : À VÉRIFIER sur l'image 26.04 (curl --version, apache2 -v) et adapter.
Le « > » est ce qu'envoie le client, le « < » ce que renvoie le serveur.
-->

---

## apache2ctl -S

<div class="colonnes">
<div>

**Une adresse, plusieurs sites**

- Apache compare l'en-tête `Host` aux `ServerName` de ses **virtual hosts**
- Aucun ne correspond ? Il sert le **premier** chargé : d'où `000-default`
- Les robots balaient par **adresse IP** : le site par défaut est ce qu'ils voient

</div>
<div class="pile">
<div>192.168.56.50:80</div>
<div>Host: www… → site vitrine</div>
<div>Host: intranet… → intranet</div>
<div>autre → site par défaut</div>
</div>
</div>

<!--
Faire le lien avec la question du TP1 : curl -H "Host: …" http://192.168.56.50 pour choisir le site à la main.
En HTTPS, le nom arrive avant même HTTP, dans la poignée de main TLS (SNI) : on le verra au chapitre suivant.
-->

---

## tail /var/log/apache2/access.log

<div class="log">

```text
192.168.56.1 "GET / HTTP/1.1" 200
192.168.56.1 "GET /tarifs/ HTTP/1.1" 401
192.168.56.1 "GET /docs/ HTTP/1.1" 403
192.168.56.1 "GET /n-existe-pas HTTP/1.1" 404
192.168.56.1 "GET /wp-admin/ HTTP/1.1" 302
```

</div>

| `2xx` | `3xx` | `4xx` | `5xx` |
|---|---|---|---|
| tout va bien | va voir ailleurs | **le client** a un problème | **le serveur** a un problème |

<!--
Lignes simplifiées (le format combined contient aussi la date, la taille, le référent et le navigateur).
Lecture d'admin : une rafale de 404 = un robot qui cherche des failles (fail2ban) ; des 5xx = c'est à vous d'agir ; un 502 derrière nginx = l'application ne répond plus (TP2).
-->

---

## curl -I http://192.168.56.50

Ce qu'un serveur ne devrait **jamais** montrer :

- la **page par défaut** : distribution, version, arborescence de configuration
- la **version** dans l'en-tête `Server` et les pages d'erreur
- le **listage** d'un répertoire sans page d'index
- une page `phpinfo()` oubliée, un dossier `.git` publié

<div class="question">Masquer la version corrige-t-il une faille ?</div>

<!--
Réponse : non. Mais ça retire au balayage automatique le moyen de cibler une version vulnérable. On ne donne pas d'informations gratuites à l'attaquant.
Exemple parlant : un .git publié permet de télécharger tout le code source, mots de passe de configuration compris.
-->

---

<!-- _class: chapitre -->

### 04

# La PKI

<!--
⏱ début du C3 — 15 min
Si les étudiants ont déjà eu un cours de cryptographie, passer vite les deux diapos suivantes.
-->

---

## openssl genpkey -algorithm ed25519

**Cryptographie asymétrique** : une paire de clés liées entre elles.

<div class="colonnes">
<div>

**Clé publique**

- se distribue à tout le monde
- **vérifie** une signature
- chiffre un message que seul le détenteur de la clé privée lira

</div>
<div>

**Clé privée**

- ne quitte **jamais** son propriétaire
- **signe**
- déchiffre

</div>
</div>

> Vous l'utilisez déjà : votre clé SSH.

<!--
L'analogie du cadenas : je distribue des cadenas ouverts (clé publique) ; n'importe qui peut fermer une boîte avec, seul moi ai la clé qui l'ouvre (clé privée).
Lien avec SSH : authorized_keys contient des clés publiques ; votre clé privée reste sur votre poste.
-->

---

## openssl dgst -sha256 -sign cle.pem contrat.pdf

Une **signature** prouve deux choses :

1. **l'origine** : seul le détenteur de la clé privée a pu signer
2. **l'intégrité** : un seul octet modifié, et la vérification échoue

Le principe : on calcule l'**empreinte** du document (SHA-256), et on la signe avec la clé privée. N'importe qui la vérifie avec la clé publique.

<!--
C'est exactement ce que fait une autorité de certification : elle signe un certificat avec sa clé privée, et les navigateurs vérifient cette signature avec la clé publique de la CA, qu'ils ont dans leur magasin.
-->

---

## openssl x509 -in app.crt -noout -text

Un **certificat**, c'est une clé publique **avec une identité**, signée par une autorité :

| Champ | Exemple |
|---|---|
| Sujet et noms (`subjectAltName`) | `www.valtorine.internal`, `intranet.valtorine.internal` |
| Clé publique | celle du serveur `app` |
| Validité | du 9 décembre 2026 au 10 janvier 2028 |
| Émetteur | Valtorine - CA racine |
| Signature | faite par la clé privée de l'émetteur |

<!--
Seul le subjectAltName compte pour les navigateurs : le CN est ignoré depuis 2017 (RFC 2818 depuis 2000). Piège classique du TP : un certificat sans SAN, accepté par openssl verify mais refusé par le navigateur.
Dates d'exemple : 397 jours, la durée choisie dans le TP.
-->

---

## openssl verify -CAfile ca.crt app.crt

<div class="colonnes d-1-2">
<div>

**La chaîne de confiance**

- Le navigateur ne connaît pas `app`
- Il connaît la **CA**, installée dans son magasin
- La CA a **signé** le certificat d'`app`
- Donc il fait confiance à `app`

</div>
<div class="pile">
<div>Magasin du poste : CA racine</div>
<div>(CA intermédiaire)</div>
<div>Certificat d'app</div>
</div>
</div>

<!--
En entreprise et sur Internet, la racine ne signe pas directement les serveurs : elle signe des CA intermédiaires, et reste hors ligne (coffre, HSM). Dans le TP, on simplifie : la racine signe directement.
Question : que se passe-t-il si la clé de la CA est volée ? L'attaquant fabrique des certificats valides pour n'importe quel nom : interception de tout le trafic de l'entreprise.
-->

---

## openssl req -new -key app.key -out app.csr

Obtenir un certificat, sans jamais faire circuler la clé privée :

1. le **serveur** génère sa paire de clés : la clé privée **reste sur lui**
2. il produit une **demande** (CSR) : sa clé publique et les noms voulus
3. la **CA** vérifie la demande et la **signe**
4. le serveur installe le **certificat** reçu

<!--
Au TP1, par simplicité, tout se fait sur app (CA et serveur au même endroit). Au TP2, on fera les choses proprement : la clé de proxy ne quittera jamais proxy, seule la CSR voyage.
C'est le même parcours avec une CA publique : certbot fait les étapes 1, 2 et 4, Let's Encrypt la 3.
-->

---

## openssl s_client -servername intranet app:443

- **SNI** : le client annonce le nom voulu **dès le début** de la poignée de main TLS, pour que le serveur présente le bon certificat
- Le nom passe donc **en clair** : un pare-feu, ou un observateur, voit quel site vous visitez… mais pas le contenu
- Le navigateur vérifie ensuite que ce nom figure dans le `subjectAltName`

<!--
Titre : forme courte de openssl s_client -connect app:443 -servername intranet (hôte:port en argument, accepté par OpenSSL 3 : À VÉRIFIER sur l'image).
Lien avec le chapitre HTTP : en HTTP, le nom est dans l'en-tête Host ; en HTTPS, il faut le connaître avant le chiffrement, d'où SNI.
ECH (Encrypted Client Hello) commence à chiffrer ce nom ; encore peu déployé.
Ils le verront avec tcpdump au TP1 : le nom du site est lisible dans la capture sur le port 443.
-->

---

## certbot certonly -d intranet.valtorine.internal

| | CA publique (Let's Encrypt…) | CA interne (Valtorine) |
|---|---|---|
| Qui lui fait confiance ? | tous les navigateurs du monde | les postes de l'entreprise |
| Quels noms ? | des noms publics, dont on prouve la possession | n'importe quel nom… **interne** |
| Durée | 200 jours, bientôt 47 : **automatiser** | au choix de l'entreprise |

<div class="question">Une CA ajoutée à votre poste peut signer pour quels sites ?</div>

<!--
Cette commande échoue : Let's Encrypt doit vérifier que le demandeur contrôle le nom, depuis Internet ; un nom en .internal n'existe pas sur Internet.
Réponse à la question : pour TOUS les sites, google.com et la banque compris, sauf contrainte de noms (extension Name Constraints, piste « pour aller plus loin » du TP1). C'est aussi le mécanisme des proxys d'entreprise qui inspectent le HTTPS.
Durées : 200 jours depuis mars 2026, 100 en 2027, 47 en 2029 (CA/Browser Forum, vote SC-081).
-->

---

<!-- _class: chapitre -->

### 05

# Sauvegarder

<!--
⏱ début du C5 — 5 min
-->

---

## mariadb-dump --single-transaction intranet

<div class="cartes trois">
<div>

**RPO**

Combien de données peut-on **perdre** ? Sauvegarde à 2 h, panne à 18 h : 16 heures de travail.

</div>
<div>

**RTO**

Combien de temps pour **revenir** ? Se mesure… en restaurant.

</div>
<div>

**3-2-1**

3 copies, sur 2 supports, dont 1 **hors site**. Et une copie hors ligne.

</div>
</div>

<!--
RPO : Recovery Point Objective. RTO : Recovery Time Objective. Ce sont la direction et les métiers qui les fixent ; l'admin dit ce que ça coûte.
Anecdote possible (celle de l'introduction du premier module) : la base en service managé, coupée par l'hébergeur, avec les sauvegardes derrière le service coupé.
Rançongiciels : ils chiffrent aussi les sauvegardes accessibles en ligne ; d'où la copie hors ligne ou immuable (3-2-1-1-0).
-->

---

<!-- _class: sombre -->

<div class="punch">

Une sauvegarde qu'on n'a jamais restaurée n'est pas une sauvegarde.

</div>

<!--
Le TP le fait faire : supprimer la base et les fichiers, puis restaurer, en chronométrant. La procédure écrite dans le journal de bord est celle qu'on suivra, sous stress, le jour d'un vrai incident.
-->

---

## sftp transalp@app

| | FTP | SFTP |
|---|---|---|
| Identifiants et fichiers | **en clair** | chiffrés |
| Connexions | deux (contrôle + données, port négocié) | une seule, port 22 |
| Pare-feu | une plage de ports à ouvrir | un port |
| Isoler le partenaire | selon le serveur | `ChrootDirectory`, `ForceCommand` |

<!--
Ne pas confondre SFTP (transfert de fichiers dans SSH) et FTPS (FTP dans TLS, garde les deux connexions).
Le piège du TP : sshd refuse le chroot si le dossier n'appartient pas à root et n'est pas modifiable par lui seul. Message dans journalctl -u ssh : « bad ownership or modes for chroot directory ».
-->

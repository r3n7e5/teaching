# Linux 2 — Services en production

**Public :** Bachelor Cybersécurité, 2e année · **Client :** ESIEA · **Année :** 2026-2027
**Volume :** 30 h = 4 jours × 5 créneaux de 1h30
**Calendrier :** J1-J2 avant Noël (semaine 2) ; J3-J4 après Noël (semaine 5), J4 en salle informatique (épreuve).
**Mêmes étudiants que Linux 1** (J1-J2 en semaine 1, J3-J4 en semaine 4). Même entreprise fictive, mais **module indépendant** : aucun TP ne dépend des VM ni du réseau montés dans Linux 1.

## But du module

**Déployer, publier et exploiter les services d'une PME comme en production**, puis **les rendre reproductibles** : serveur d'application, base de données, reverse proxy, DNS, alertes par mail, conteneurs, et automatisation avec Ansible. On installe ce qu'une entreprise héberge vraiment elle-même ; ce qu'elle achète en service (messagerie, par exemple), on apprend à s'y raccorder et à le sécuriser.

## Objectifs

- servir des sites et une application PHP avec **Apache** (virtual hosts, modules, PHP-FPM) ;
- mettre en place **HTTPS** avec l'autorité de certification de l'entreprise (openssl) ;
- installer une **base de données** au moindre privilège, l'administrer par **tunnel SSH**, la **sauvegarder et la restaurer** ;
- remplacer FTP par un **SFTP chrooté** pour les partenaires ;
- publier les services derrière **nginx en reverse proxy** ;
- tenir la zone **DNS interne** (bind9) ;
- faire envoyer les **alertes par mail** et lire la sécurité du mail (**SPF, DKIM, DMARC**, en-têtes d'un phishing) ;
- conteneuriser une application (**Docker**, Dockerfile, compose) ;
- décrire une infrastructure en code et la reconstruire avec **Ansible**.

## Prérequis

Notions vues en Linux 1, rappelées dans les TP quand elles servent : comptes et `sudoers.d`, SSH par clé et tunnel, systemd (unités, timers), adressage IP, filtrage nftables. Aucune VM ni configuration de Linux 1 n'est réutilisée.

## Fil rouge

**« Valtorine ouvre ses services. »** Même PME que dans Linux 1, nouvelle mission : l'administrateur met en service le site, l'intranet et les outils de l'entreprise. Les nouveaux serveurs sont montés sur un **réseau de préproduction**, en accès direct, avant leur mise en production derrière le pare-feu de l'entreprise : chaque VM a deux cartes (NAT + host-only) et on s'y connecte directement depuis le poste. **Une ou deux VM allumées** à la fois.

**Indépendance avec Linux 1** : un étudiant qui a raté ou perdu ses VM de Linux 1 fait Linux 2 sans handicap. Les VM sont installées par les étudiants dans le module, et chaque notion de Linux 1 utilisée est rappelée dans le TP (commandes de départ, squelettes, indices).

| VM | Adresse host-only | Rôle |
|---|---|---|
| `app` | `192.168.56.50` | serveur d'application : Apache et PHP, MariaDB, SFTP, DNS (bind9), Docker |
| `proxy` | `192.168.56.40` | frontal, cloné depuis `app` : nginx en reverse proxy · messagerie simulée (Mailpit) · **poste de contrôle Ansible** |

Domaine interne : `valtorine.internal`. **Les étudiants installent eux-mêmes `app`** (Ubuntu Server 26.04 LTS depuis l'ISO, LVM, adresse fixe par netplan, accès SSH par clé), en prennent un instantané `installation-propre`, puis **clonent `proxy`** à partir de cette image de base au TP2 en la rendant unique (nom, adresse, `machine-id`, clés d'hôte SSH). L'installation, supprimée de Linux 1, est ainsi vue une fois dans le cursus. **ISO à télécharger avant le jour 1** (consignes : corrigé du TP1, « Avant le jour 1 »).

## Organisation pédagogique

- **Un TP par jour**, découpé en phases d'un créneau, avec un **tronc commun** et une partie **« pour aller plus loin »**. Chaque phase propose en bonus de l'**automatiser avec Ansible** : ceux qui le font arrivent au TP3 avec de l'avance.
- **Cadre IA** identique à Linux 1 ([`cadre-pedagogique.md`](cadre-pedagogique.md)) : l'IA est permise en TP.
- **Jalons** : états vérifiables de l'infrastructure, **à valider avec le formateur**. **Journal de bord** conseillé.
- **Coupure de Noël** : VM sauvegardées (snapshot + export `.ova`) à l'état **J6**. **Pas de TP à la maison** pour ce module.

## Plan des séances

| Jour | TP | Créneau | Contenu | Jalon |
|---|---|---|---|---|
| **1** | **TP1 Le serveur d'application** | C1 | Slides d'introduction (30 min) · Phase 1 : **installer le serveur** (Ubuntu Server, LVM, adresse fixe par netplan, SSH par clé, instantané) | — |
| | | C2 | Phase 2 : Apache, virtual hosts, durcissement | — |
| | | C3 | Phase 3 : HTTPS avec l'autorité de certification de Valtorine | J1 |
| | | C4 | Phase 4 : MariaDB, PHP-FPM, intranet WordPress, phpMyAdmin par tunnel SSH | J2 |
| | | C5 | Phase 5 : sauvegarde **et restauration** de l'intranet, SFTP chrooté pour un partenaire | J3 |
| **2** | **TP2 Services d'infrastructure** | C6 | Phase 1 : `proxy` cloné depuis l'image de base, certificat par demande signée, nginx en reverse proxy, vraie IP du client | — |
| | | C7 | Phase 2 : durcir le frontal — `app` joignable seulement par le proxy (nftables), limitation de débit sur la connexion, fail2ban contre la force brute et les scans, **avec tests** | J4 |
| | | C8 | Phase 3 : DNS interne (bind9), zone `valtorine.internal` | — |
| | | C9 | Phase 4 : messagerie simulée (Mailpit), alertes par mail (Postfix satellite), SPF / DKIM / DMARC, analyse d'un phishing | J5 |
| | | C10 | Phase 5 : Docker, `run`, Dockerfile | J6 |
| *Noël* | — | — | Pas de TP à la maison · VM sauvegardées (état J6) | — |
| **3** | **TP3 Conteneuriser et automatiser** | C11 | Retour sur l'épreuve Linux 1 · remise en route et **rattrapage des jalons J4 à J6** · docker compose | — |
| | | C12 | L'intranet en conteneurs derrière nginx | J7 |
| | | C13-C14 | Ansible : inventaire, playbooks idempotents, rôles, templates, `ansible-vault`, git · reconstruire `app` à partir de rien | J8 |
| | — | C15 | Tampon · constitution des groupes et présentation de l'épreuve | — |
| **4** *(salle)* | — | C16-C20 | **Épreuve** (voir ci-dessous) | — |

> Hypothèse : demi-journées = C1-C3 / C4-C5. Pas de créneau de révision dans ce module.

**TP bonus** (hors créneaux) : **Elasticsearch et Kibana** — indexer et interroger les journaux d'Apache et de nginx.

**Pour aller plus loin** (au fil des TP) : automatisation Ansible de chaque phase, signature DKIM (OpenDKIM), limitation de débit sur nginx, supervision (Uptime Kuma), Postfix avec boîtes aux lettres, Symfony en conteneurs.

## Jalons

| Jalon | Vérifié |
|---|---|
| J1 · HTTPS | `www` et `intranet` servis en HTTPS par Apache avec un certificat signé par la CA de Valtorine (SAN corrects) ; HTTP redirigé ; signature du serveur masquée ; pas de listage de répertoire |
| J2 · Intranet | WordPress en ligne (une page, un article) ; base dédiée et compte MariaDB limité à cette base ; fichiers non modifiables par `www-data` hors `wp-content` ; phpMyAdmin joignable **uniquement par tunnel SSH** |
| J3 · Sauvegarde et SFTP | sauvegarde base + fichiers lancée par un timer ; **restauration prouvée** ; partenaire en SFTP chrooté, sans shell |
| J4 · Frontal | `www` et `intranet` servis par nginx sur `proxy` ; `app` refuse le web qui ne vient pas de `proxy` ; vraie IP du client dans les journaux d'Apache ; `/wp-login.php` limité (429) ; prisons fail2ban contre la force brute et les scans, testées |
| J5 · DNS et mail | zone `valtorine.internal` (directe et inverse) servie par `app`, récursion limitée, transfert de zone refusé ; `proxy` résout par `app` ; alertes de `app` reçues dans la messagerie ; SPF et DMARC publiés |
| J6 · Docker | image construite depuis un Dockerfile ; conteneur en service, publié seulement là où il faut |
| J7 · Compose | intranet déployé avec docker compose, derrière nginx |
| J8 · Ansible | `app` reconstruite à partir de rien par les playbooks, rejouables sans changement (`changed=0`) ; secrets chiffrés avec `ansible-vault` |

## Épreuve (jour 4, salle informatique) — proposition

**En groupe** de 3 ou 4 pour la construction, **individuelle** pour l'incident et l'écrit, **sans IA**. Scénario dans **une autre organisation que Valtorine** (par exemple une mairie), pour vérifier que les étudiants savent transposer et non rejouer les TP : deux VM de base fournies, identiques pour tous.

| Créneaux | Phase | Traçabilité |
|---|---|---|
| C16-C18 (4h30) | **Construction en groupe** selon le cahier des charges (web HTTPS avec CA, base de données par tunnel SSH, reverse proxy, DNS, alertes mail, conteneurs) | Services **attribués nommément** avant le début ; toute la configuration passe par **un dépôt git de playbooks Ansible**, chacun commite sous son nom |
| C19 (1h30) | **Incident individuel** : redéployer l'infrastructure du groupe sur ses propres VM à partir du dépôt, puis réparer la panne injectée | Contrôle automatique depuis le poste du formateur |
| C20 (45 min) | **Écrit individuel sur papier** : questions sur ses services, sur ceux des autres et de compréhension | Correction formateur |

Pondération à fixer (proposition : jalons 30 % · construction 30 % · incident 20 % · écrit 20 %). La note de construction peut être modulée par la part de chacun visible dans le dépôt.

**À vérifier :** git déjà vu dans un autre module (sinon, l'introduire au TP3) ; avec le service informatique : Docker utilisable sur les postes de la salle, filtrage de la sortie Internet (port 53 vers l'extérieur pour `dig`, Docker Hub).

## Changements par rapport à 2025

- **Fil rouge Valtorine** (même entreprise que Linux 1, module indépendant), sur 2 VM en accès direct : `app` installée **une seule fois** par l'étudiant au TP1 (au lieu d'une VM réinstallée à chaque TP), `proxy` clonée à partir d'elle (notion d'image de base).
- **Apache et nginx** tous les deux : Apache en serveur d'application, nginx en reverse proxy, le montage le plus courant en entreprise.
- **Ajouts** : PHP-FPM, sauvegarde *avec restauration*, SFTP chrooté (au lieu de FTP), filtrage du serveur d'application derrière le proxy, transfert de zone et récursion DNS, sécurité du mail (SPF, DKIM, DMARC, analyse d'en-têtes), **Ansible**.
- **Mail recentré** : plus de serveur de boîtes aux lettres (Postfix + PostfixAdmin passent en « pour aller plus loin ») ; on fait envoyer les alertes des serveurs vers une messagerie simulée (Mailpit), sans dépendre d'un DNS commun à la salle.
- **Elasticsearch / Kibana** (TP5 de 2025, jamais donné) → TP bonus : la centralisation des journaux est déjà traitée dans Linux 1 (rsyslog).
- **Symfony et Mailu** → « pour aller plus loin ».
- 37,5 h → 30 h ; épreuve de 6 h en groupe + présentation orale → construction en groupe tracée par git + incident et écrit individuels ; plus de présentation orale.

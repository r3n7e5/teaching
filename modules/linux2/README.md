# Linux 2 — Services en production

**Public :** Bachelor Cybersécurité, 2e année · **Client :** ESIEA · **Année :** 2026-2027
**Volume :** 30 h = 4 jours × 5 créneaux de 1h30
**Calendrier :** J1-J2 avant Noël (semaine 2) ; J3-J4 après Noël (semaine 5), J4 en salle informatique (épreuve).
**Mêmes étudiants que Linux 1** (J1-J2 en semaine 1, J3-J4 en semaine 4) : Linux 2 en est la suite.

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

Linux 1 : comptes et `sudoers.d`, SSH par clé, systemd (unités, timers), réseau, filtrage nftables.

## Fil rouge

**« Valtorine ouvre ses services. »** Après avoir repris la main sur l'infrastructure (Linux 1), l'administrateur met en service le site, l'intranet et les outils de la PME. Le réseau est simplifié par rapport à Linux 1 : **plus de pfSense ni de bastion**, chaque VM a deux cartes (NAT + host-only) et on s'y connecte directement depuis le poste. **Une ou deux VM allumées** à la fois.

| VM | Adresse host-only | Rôle |
|---|---|---|
| `app` | `192.168.56.50` | serveur d'application : Apache et PHP, MariaDB, SFTP, DNS (bind9), Docker |
| `proxy` | `192.168.56.40` | frontal : nginx en reverse proxy · messagerie simulée (Mailpit) · **poste de contrôle Ansible** |

Domaine interne : `valtorine.internal`. VM fournies préinstallées (Ubuntu Server 26.04 LTS, 1 Go), avec le compte `alice` du TP1 de Linux 1 (membre de `admins`, mot de passe donné en séance) : les étudiants y installent leur clé et durcissent SSH en début de TP. Spécifications des images : corrigé du TP1 (« Préparation des VM fournies »).

## Organisation pédagogique

- **Un TP par jour**, découpé en phases d'un créneau, avec un **tronc commun** et une partie **« pour aller plus loin »**. Chaque phase propose en bonus de l'**automatiser avec Ansible** : ceux qui le font arrivent au TP3 avec de l'avance.
- **Cadre IA** identique à Linux 1 ([`cadre-pedagogique.md`](cadre-pedagogique.md)) : l'IA est permise en TP.
- **Jalons** : états vérifiables de l'infrastructure, **à valider avec le formateur**. **Journal de bord** conseillé.
- **Coupure de Noël** : VM sauvegardées (snapshot + export `.ova`) à l'état **J6**. **Pas de TP à la maison** pour ce module.

## Plan des séances

| Jour | TP | Créneau | Contenu | Jalon |
|---|---|---|---|---|
| **1** | — | C1 | Slides : quels services en entreprise, ce qu'on héberge et ce qu'on achète · import de `app` | — |
| | **TP1 Le serveur d'application** | C2 | Phase 1 : remise en route SSH, Apache, virtual hosts, durcissement | — |
| | | C3 | Phase 2 : HTTPS avec l'autorité de certification de Valtorine | J1 |
| | | C4 | Phase 3 : MariaDB, PHP-FPM, intranet WordPress, phpMyAdmin par tunnel SSH | J2 |
| | | C5 | Phase 4 : sauvegarde **et restauration** de l'intranet, SFTP chrooté pour un partenaire | J3 |
| **2** | **TP2 Publier et nommer** | C6 | Phase 1 : import de `proxy`, nginx en reverse proxy, `app` joignable seulement par le proxy | J4 |
| | | C7 | Phase 2 : DNS interne (bind9), zone `valtorine.internal` | — |
| | | C8 | Phase 3 : alertes par mail (Postfix satellite), SPF / DKIM / DMARC, analyse d'un phishing | J5 |
| | | C9 | Phase 4 : Docker, `run`, Dockerfile | J6 |
| | — | C10 | Rattrapage des jalons · **préparation de la pause** (état J6, snapshot, export) | — |
| *Noël* | — | — | Pas de TP à la maison · VM sauvegardées (état J6) | — |
| **3** | **TP3 Conteneuriser et automatiser** | C11 | Retour sur l'épreuve Linux 1 · remise en route · docker compose | — |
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
| J4 · Reverse proxy | `www` et `intranet` servis par nginx sur `proxy` ; `app` refuse le web qui ne vient pas de `proxy` ; vraie IP du client dans les journaux d'Apache |
| J5 · DNS et mail | zone `valtorine.internal` (directe et inverse) servie par `app`, récursion limitée, transfert de zone refusé ; `proxy` résout par `app` ; alertes de `app` reçues dans la messagerie ; SPF et DMARC publiés |
| J6 · Docker | image construite depuis un Dockerfile ; conteneur en service, publié seulement là où il faut — **état de référence avant Noël** |
| J7 · Compose | intranet déployé avec docker compose, derrière nginx |
| J8 · Ansible | `app` reconstruite à partir de rien par les playbooks, rejouables sans changement (`changed=0`) ; secrets chiffrés avec `ansible-vault` |

## Épreuve (jour 4, salle informatique) — proposition

**En groupe** de 3 ou 4 pour la construction, **individuelle** pour l'incident et l'écrit, **sans IA**. Scénario « services d'une organisation » : deux VM de base fournies, identiques pour tous.

| Créneaux | Phase | Traçabilité |
|---|---|---|
| C16-C18 (4h30) | **Construction en groupe** selon le cahier des charges (web HTTPS avec CA, base de données par tunnel SSH, reverse proxy, DNS, alertes mail, conteneurs) | Services **attribués nommément** avant le début ; toute la configuration passe par **un dépôt git de playbooks Ansible**, chacun commite sous son nom |
| C19 (1h30) | **Incident individuel** : redéployer l'infrastructure du groupe sur ses propres VM à partir du dépôt, puis réparer la panne injectée | Contrôle automatique depuis le poste du formateur |
| C20 (45 min) | **Écrit individuel sur papier** : questions sur ses services, sur ceux des autres et de compréhension | Correction formateur |

Pondération à fixer (proposition : jalons 30 % · construction 30 % · incident 20 % · écrit 20 %). La note de construction peut être modulée par la part de chacun visible dans le dépôt.

**À vérifier :** git déjà vu dans un autre module (sinon, l'introduire au TP3) ; avec le service informatique : Docker utilisable sur les postes de la salle, filtrage de la sortie Internet (port 53 vers l'extérieur pour `dig`, Docker Hub).

## Changements par rapport à 2025

- **Fil rouge Valtorine**, suite de Linux 1, sur 2 VM en accès direct (au lieu d'une VM installée par l'étudiant à chaque TP).
- **Apache et nginx** tous les deux : Apache en serveur d'application, nginx en reverse proxy, le montage le plus courant en entreprise.
- **Ajouts** : PHP-FPM, sauvegarde *avec restauration*, SFTP chrooté (au lieu de FTP), filtrage du serveur d'application derrière le proxy, transfert de zone et récursion DNS, sécurité du mail (SPF, DKIM, DMARC, analyse d'en-têtes), **Ansible**.
- **Mail recentré** : plus de serveur de boîtes aux lettres (Postfix + PostfixAdmin passent en « pour aller plus loin ») ; on fait envoyer les alertes des serveurs vers une messagerie simulée (Mailpit), sans dépendre d'un DNS commun à la salle.
- **Elasticsearch / Kibana** (TP5 de 2025, jamais donné) → TP bonus : la centralisation des journaux est déjà traitée dans Linux 1 (rsyslog).
- **Symfony et Mailu** → « pour aller plus loin ».
- 37,5 h → 30 h ; épreuve de 6 h en groupe + présentation orale → construction en groupe tracée par git + incident et écrit individuels ; plus de présentation orale.

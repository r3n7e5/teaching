# Linux 2 — Services en production

**Client :** ESIEA · **Année :** 2026-2027 · **Volume :** 30 h = 4 jours × 5 créneaux de 1h30
**Calendrier :** J1-J2 avant Noël (semaine 2) ; J3-J4 après Noël (semaine 5), J4 en salle informatique (révision + épreuve).
**Mêmes étudiants que Linux 1** (J1-J2 en semaine 1, J3-J4 en semaine 4).

## Objectifs

Déployer et exploiter des services sur des serveurs Linux comme en production :

- serveur web (Apache, virtual hosts) en HTTPS avec sa propre autorité de certification ;
- base de données et outils d'administration, accessibles seulement par tunnel SSH ;
- conteneurs (Docker, Dockerfile, docker compose) et reverse proxy Nginx ;
- DNS (bind9) : domaine et sous-domaines ;
- centralisation et analyse des logs (Elasticsearch, Kibana).

## Prérequis

Linux 1 : comptes et droits, SSH par clé, réseau, filtrage.

## Organisation pédagogique

Identique à Linux 1 : TP en autonomie (tronc commun + « pour aller plus loin »), cadre IA (IA permise en TP, **évaluation sans IA**), jalons vérifiés automatiquement et visibles sur le tableau de suivi, tickets de sortie sur papier.

**Coupure de Noël** : état de référence **J5** avant la pause, VM sauvegardées ; point de reprise fourni au J3. Pas de révision Linux exigée pendant la coupure (travail personnel du module de reverse).

Les TP sont calés sur ce qu'exige l'épreuve.

## Plan des séances

| Jour | Créneau | Contenu | Jalon |
|---|---|---|---|
| **1** | C1 | Lien avec Linux 1 · rappel du cadre IA · VM préinstallée | — |
| | C2 | TP1 : Apache, virtual hosts | — |
| | C3 | TP1 : TLS, autorité de certification avec openssl · *ticket de sortie* | J1 |
| | C4 | TP1 : MariaDB, phpMyAdmin, **tunnel SSH `-L`** | J2 |
| | C5 | TP1 : blog WordPress · *ticket de sortie* | J3 |
| **2** | C6 | TP2 : Docker, premiers pas, `run` | — |
| | C7 | TP2 : Dockerfile, `build` | J4 |
| | C8 | TP3 : DNS (bind9) · *ticket de sortie* | — |
| | C9 | TP3 : fin du DNS, envoi de mail en ligne de commande | J5 |
| | C10 | Rattrapage des jalons · **préparation de la pause** (état J5, snapshot, export) · *ticket de sortie* | — |
| *Noël* | — | Pas de révision Linux exigée (travail personnel du module de reverse) | — |
| **3** | C11 | Retour sur l'épreuve Linux 1 · quiz de reprise (10 min) · remise en route (point de reprise si besoin) | — |
| | C12 | TP4 : docker compose, WordPress | J6 |
| | C13 | TP4 : Nginx en reverse proxy, sous-domaines · *ticket de sortie* | J7 |
| | C14 | TP5 : Elasticsearch, requêtes, agrégations | — |
| | C15 | TP5 : Kibana, collecte des logs · présentation de l'épreuve · *ticket de sortie* | J8 |
| **4** *(salle)* | C16 | Rattrapage des jalons · révision guidée | — |
| | C17 | Exercices de panne · carte incident d'entraînement | — |
| | C18-C19 | **Épreuve : construction + carte incident individuelle** (3 h) | — |
| | C20 | **Épreuve : écrit sur papier** (45 min) · bilan du module | — |

> Hypothèse : demi-journées = C1-C3 / C4-C5. Ajuster la place des tickets de sortie aux horaires réels.

## Jalons

| Jalon | Vérifié |
|---|---|
| J1 · HTTPS | virtual host servi en HTTPS avec un certificat signé par la CA de l'étudiant |
| J2 · Base de données | phpMyAdmin répond uniquement en local, accessible par tunnel SSH |
| J3 · WordPress | blog en ligne avec une page et un article |
| J4 · Docker | image construite depuis un Dockerfile, conteneur en service |
| J5 · DNS | zone du domaine et sous-domaines résolus par le serveur de l'étudiant — **état de référence avant Noël** |
| J6 · Compose | WordPress déployé avec docker compose |
| J7 · Reverse proxy | sous-domaines servis par Nginx vers les bons services |
| J8 · Logs | logs du serveur web visibles et interrogeables dans Kibana |

## Épreuve (jour 4, salle informatique)

Individuelle, **sans IA**. Scénario « infrastructure d'une organisation » : la **base réseau de Linux 1 est fournie** (VM prête), les étudiants y déploient les services.

| Créneaux | Phase | Vérification |
|---|---|---|
| C18-C19 (3 h) | Construction des services (DNS, web HTTPS avec CA, base de données par tunnel SSH, conteneurs, reverse proxy, logs) + **carte incident individuelle** (~45 min) | Contrôle automatique depuis le poste du formateur, sans oral |
| C20 (45 min) | **Écrit sur papier** : questions sur sa propre infrastructure et questions de compréhension | Correction formateur |

Pondération à fixer (proposition : jalons 30 % · construction 35 % · incident 15 % · écrit 20 %). En cas d'écart flagrant entre l'infrastructure et l'écrit, l'étudiant peut être convoqué seul pour un court échange.

**À vérifier avec le service informatique :** mémoire des postes suffisante pour Elasticsearch (≥ 4 Go pour la VM), Docker utilisable, filtrage de la sortie Internet.

## Changements par rapport à 2025

- 37,5 h → 30 h ; épreuve de 6 h en groupe + présentation → épreuve individuelle de 3h45 (construction + incident + écrit), précédée de 2 créneaux de révision et d'entraînement.
- TP3 : Postfix / PostfixAdmin passent en « pour aller plus loin » (l'épreuve n'exige pas de serveur mail) ; on garde le DNS et l'envoi de mail en ligne de commande.
- TP4 : Symfony et Mailu passent en « pour aller plus loin ».
- Ajout du tunnel SSH (`ssh -L`), exigé par l'épreuve mais absent des anciens TP.

# Linux 1 — Administration avancée

**Public :** Bachelor Cybersécurité, 2e année · **Client :** ESIEA · **Année :** 2026-2027
**Volume :** 30 h = 4 jours × 5 créneaux de 1h30
**Calendrier :** J1-J2 avant Noël (semaine 1) ; J3-J4 après Noël (semaine 4), J4 en salle informatique (révision + épreuve).
**Suite :** Linux 2, mêmes étudiants (J1-J2 en semaine 2, J3-J4 en semaine 5).

## But du module

**Exploiter de façon autonome et sécurisée un petit parc de serveurs Linux en production** : les durcir, contrôler les accès et les flux, les observer et en tracer l'activité, les sauvegarder *et les restaurer*, les diagnostiquer et les réparer.

## Objectifs

- gérer comptes et privilèges selon le moindre privilège (`sudoers.d`, comptes de service) ;
- sécuriser l'accès distant : SSH par clé uniquement, bastion, tunnels, VPN WireGuard ;
- piloter les services avec systemd (unités, timers) et automatiser les mises à jour de sécurité ;
- router et filtrer : passerelle Linux avec nftables, puis pare-feu d'entreprise pfSense (LAN / DMZ / SERVEURS) ;
- exploiter pfSense en entreprise : publication en DMZ, proxy web imposé, accès distant par VPN WireGuard ;
- centraliser les journaux, tracer l'activité (auditd), détecter et réagir (fail2ban) ;
- diagnostiquer et réparer une panne, y compris au démarrage.

## Prérequis

Commandes de base, droits *user / group / other*, installation de paquets, édition avec `vim`.

## Fil rouge

**« Vous reprenez l'infrastructure d'une PME. »** Les mêmes VM servent du début à la fin, chaque TP ajoute une couche :

| VM | Rôle |
|---|---|
| `gw` | passerelle Linux (TP2, phases 1-2), puis bastion SSH en DMZ quand pfSense prend la coupure |
| `srv` | serveur principal de Valtorine, en zone SERVEURS : page d'état, journaux centralisés, sauvegardes |
| `client` | poste du réseau interne, sert à tester les accès et les flux |
| `pfsense` | pare-feu d'entreprise (à partir du TP2, phase 3) : WAN, LAN `10.42.10.0/24`, DMZ `10.42.20.0/24`, SERVEURS `10.42.30.0/24` |
| `web` | site vitrine et proxy web, en DMZ (à partir du TP3) |

Univers : **Valtorine**, PME de 40 salariés ; compte partagé de départ `valtorine`. VM Linux fournies préinstallées (Ubuntu Server 26.04 LTS, installation standard, 1 Go chacune, jamais plus de 4 allumées), à télécharger **avant le jour 1** ; pfSense installé depuis l'ISO. Spécifications des images : voir le corrigé du TP1 (« Préparation des VM fournies ») ; les traces de l'enquête sont déposées sur `srv` par [`vm/prepare-srv.sh`](vm/prepare-srv.sh).

## Organisation pédagogique

- **TP en autonomie** : chaque étudiant gère ses propres VM (VirtualBox), comme en entreprise. Chaque TP a un **tronc commun** et une partie **« pour aller plus loin »**.
- **Cadre IA** présenté au créneau 1 ([`cadre-pedagogique.md`](cadre-pedagogique.md)) : l'IA est permise en TP pour s'entraîner, **les évaluations se font sans IA**.
- **Jalons** : états vérifiables de l'infrastructure, contrôlés automatiquement depuis le poste du formateur et visibles sur le tableau de suivi. Aucun oral.
- **Tickets de sortie** : 3 questions sur papier, 5 min, en fin de demi-journée.
- **Coupure de Noël** : état de référence **J5** avant la pause, VM sauvegardées (snapshot + export `.ova`). Un **point de reprise** (VM à l'état « fin du J2 ») est fourni au J3. Pas de révision Linux exigée pendant la coupure.

## Plan des séances

| Jour | Créneau | Contenu | Jalon |
|---|---|---|---|
| **1** | C1 | Slides d'introduction (métier, fondamentaux, mission, règles du jeu) · import des VM (téléchargées avant le jour 1) — **≈ 2 h, déborde de 30 min sur C2** | — |
| | C2 | *(30 min de fin d'introduction)* · **TP1 Premier jour chez Valtorine**, phase 1 : **enquête** sur les traces du prestataire (commandes de base, indices gradués) · comptes, `sudoers.d`, compte de service | J1 |
| | C3 | TP1 phase 2 : SSH par clé uniquement, bastion (`ProxyJump`), tunnel `-L`, retrait des clés du prestataire, fermeture du compte partagé · *ticket de sortie* | J2 |
| | C4 | TP1 phase 3 : systemd — explorer, **neutraliser les unités du prestataire**, écrire l'unité `pme-status`, résilience, durcissement | — |
| | C5 | TP1 phase 4 : script de contrôle lancé par un timer systemd · mises à jour de sécurité automatiques · *ticket de sortie* | J3 |
| **2** | C6 | **TP2 Réseau et filtrage**, phase 1 : `ip`, `ss`, routes, réseau interne LAN, `gw` en routeur (observation avec tcpdump) | — |
| | C7 | TP2 phase 2 : politique écrite, NAT et filtrage nftables « tout refuser », refus journalisés · *ticket de sortie* | J4 |
| | C8 | TP2 phase 3 : pfSense en coupure, trois zones (LAN / DMZ / SERVEURS), `gw` bastion en DMZ qui ne route plus, `srv` en SERVEURS | — |
| | C9 | TP2 phase 4 : la politique dans pfSense (bastion vers les zones, aucune zone vers le LAN), comparaison avec nftables, export de `config.xml` | J5 |
| | C10 | Rattrapage des jalons · **préparation du TP3** (paquet et client WireGuard, redirections VirtualBox) · **préparation de la pause** (état J5, snapshot et export des 4 VM) · *ticket de sortie* | — |
| *Noël* | — | Pas de révision Linux exigée (travail personnel du module de reverse) | — |
| **3** | C11 | Quiz de reprise (10 min) · remise en route (point de reprise J5) · **TP3 pfSense en entreprise**, phase 1 : publier le site vitrine de la DMZ, proxy Squid obligatoire pour le LAN | — |
| | C12 | TP3 phase 2 : accès distant des administrateurs par **WireGuard**, limité au bastion · *ticket de sortie* | J6 |
| | C13 | **TP4 Observer et tracer**, phase 1 : `journalctl`, serveur de logs rsyslog sur `srv` (journaux de `gw`, `client` et pfSense) | J7 |
| | C14 | TP4 phase 2 : fail2ban (filtre maison contre les robots du site vitrine), auditd (qui modifie quoi, même derrière `sudo`) · *ticket de sortie* | J8 |
| | C15 | **Tampon** : fin du TP3 si besoin, rattrapage des jalons J4 à J8 · présentation de l'épreuve · *ticket de sortie* | — |
| **4** *(salle)* | C16 | Révision guidée · **exercices de panne** (VM cassées à réparer : démarrage en rescue, disque plein, service qui ne démarre plus) | — |
| | C17 | **Carte incident d'entraînement** au format de l'épreuve, puis correction collective | — |
| | C18-C19 | **Épreuve : construction + carte incident individuelle** (3 h) | — |
| | C20 | **Épreuve : écrit sur papier** (45 min) · bilan du module | — |

> Hypothèse : demi-journées = C1-C3 / C4-C5. Ajuster la place des tickets de sortie aux horaires réels.

**TP bonus** (hors créneaux, pour ceux qui avancent vite) : **Stockage et sauvegarde** — LVM, restic, restauration prouvée.

**Pour aller plus loin** (facultatif, au fil des TP) : double authentification SSH (PAM), supervision (Netdata), audit de durcissement avec Lynis, **Ansible** pour rejouer la configuration du TP1 (IA permise : relire le playbook avant de l'exécuter).

## Jalons

| Jalon | Vérifié |
|---|---|
| J1 · Enquête et comptes | compte du prestataire sans sudo, verrouillé et expiré ; script root modifiable par tous corrigé ; groupe d'admins via `sudoers.d` ; root verrouillé ; compte de service sans shell |
| J2 · Accès SSH | authentification par clé uniquement ; root interdit en SSH ; `srv` accessible seulement en passant par le bastion ; clés du prestataire retirées ; compte partagé fermé |
| J3 · Services | unités du prestataire neutralisées (port 4444 fermé) ; page d'état `pme-status` servie sous un compte de service ; script de contrôle exécuté par un timer systemd ; mises à jour de sécurité automatiques actives |
| J4 · Passerelle Linux | `client` sort par `gw` (NAT nftables) ; politique par défaut « tout refuser », seuls les flux prévus passent, refus journalisés |
| J5 · pfSense | pfSense en coupure (WAN / LAN / DMZ / SERVEURS) ; aucune zone n'atteint le LAN, refus journalisés ; `srv` en SERVEURS, joignable par le bastion à travers pfSense ; `gw` en DMZ, ne route plus ; `config.xml` exporté — **état de référence avant Noël** |
| J6 · pfSense en entreprise | site vitrine de la DMZ publié sur le WAN ; web du LAN uniquement par le proxy (journalisé, filtrage par domaine) ; VPN WireGuard limité au bastion |
| J7 · Traces | journaux de `gw`, `client` et pfSense centralisés sur `srv` (par machine, non lisibles par tous) ; refus du pare-feu visibles ; seul le flux de journaux ouvert du LAN vers `srv` |
| J8 · Détection et traçabilité | prison fail2ban `nginx-404` qui bannit via nftables ; règles auditd (comptes, sudo, clés SSH, persistance, commandes root) ; évènements d'audit centralisés |

## Épreuve (jour 4, salle informatique)

Individuelle, **sans IA**. Chaque étudiant part de **VM de base fournies** (même état pour tous, indépendant des VM personnelles). Le cahier des charges reprend le fil rouge : comptes et privilèges, accès SSH par bastion, filtrage (nftables ou pfSense), publication en DMZ, proxy, VPN, logs centralisés, détection.

| Créneaux | Phase | Vérification |
|---|---|---|
| C18-C19 (3 h) | Construction selon le cahier des charges + **carte incident individuelle** (~45 min, différente pour chaque étudiant) | Contrôle automatique depuis le poste du formateur, sans oral |
| C20 (45 min) | **Écrit sur papier** : questions sur sa propre infrastructure et questions de compréhension | Correction formateur |

Pondération à fixer (proposition : jalons 30 % · construction 35 % · incident 15 % · écrit 20 %). En cas d'écart flagrant entre l'infrastructure et l'écrit, l'étudiant peut être convoqué seul pour un court échange.

**À vérifier avec le service informatique :** hyperviseur installé sur les postes de la salle, mémoire suffisante (pfSense + 3 VM d'1 Go), import d'images `.ova`, filtrage de la sortie Internet.

## Changements par rapport à 2025

- **But recentré** sur l'exploitation sécurisée en production ; fil rouge « PME » avec 4 VM au lieu de 5-6.
- **Remise à niveau des commandes de base en classe** : le TP1 s'ouvre sur une enquête (traces laissées par l'ancien prestataire) avec indices gradués, au lieu d'exercices isolés.
- **Ajouts** : systemd (unités, timers), mises à jour automatiques, bastion SSH, nftables, VPN WireGuard, logs centralisés, auditd, dépannage au démarrage ; LVM et sauvegarde *avec restauration* en TP bonus.
- **Le réseau et le filtrage d'un bloc avant Noël** (TP2) ; après Noël, pfSense approfondi (TP3) pour préparer l'épreuve.
- **Remplacements** : iptables → nftables (iptables vu comme héritage) ; logwatch → journald + rsyslog ; cron → timers systemd.
- **pfSense conservé**, après la passerelle Linux : même politique, deux mises en œuvre (comprendre le mécanisme, puis l'outil d'entreprise).
- **Supprimés ou en bonus** : installation d'Ubuntu (VM fournies), Nagios XI, hardinfo, Wireshark sur l'hôte, interception HTTPS avec Squid.
- 37,5 h → 30 h ; épreuve de 4h30 → 3h45 (construction + incident + écrit), précédée de 2 créneaux de révision et d'entraînement.

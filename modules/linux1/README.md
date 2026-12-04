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
| `gw` | passerelle Linux (TP2, phases 1-2), éteinte quand pfSense la remplace (TP2, phases 3-4), puis bastion SSH en DMZ (TP3) |
| `srv` | serveur principal de Valtorine, en zone SERVEURS : page d'état, journaux centralisés, sauvegardes |
| `client` | poste du réseau interne, sert à tester les accès et les flux |
| `pfsense` | pare-feu d'entreprise : au TP2 (phases 3-4), WAN (Réseau NAT `NatNetwork`), ADMIN `192.168.56.2`, POSTES `10.42.10.1` à la place de `gw` ; au TP3, ajout des zones DMZ `10.42.20.0/24` et SERVEURS `10.42.30.0/24` |
| `web` | site vitrine et proxy web, en DMZ (à partir du TP3) |

Univers : **Valtorine**, PME de 40 salariés ; compte partagé de départ `valtorine`. VM Linux fournies préinstallées (Ubuntu Server 26.04 LTS, installation standard, 1 Go chacune, jamais plus de 4 allumées), à télécharger **avant le jour 1** ; pfSense installé depuis l'ISO. Spécifications des images : voir le corrigé du TP1 (« Préparation des VM fournies ») ; les traces de l'enquête sont déposées sur `srv` par [`vm/prepare-srv.sh`](vm/prepare-srv.sh).

## Organisation pédagogique

- **TP en autonomie** : chaque étudiant gère ses propres VM (VirtualBox), comme en entreprise. Chaque TP a un **tronc commun** et une partie **« pour aller plus loin »**.
- **Cadre IA** présenté au créneau 1 ([`cadre-pedagogique.md`](cadre-pedagogique.md)) : l'IA est permise en TP pour s'entraîner, **les évaluations se font sans IA**.
- **Jalons** : états vérifiables de l'infrastructure, **à valider avec le formateur** (il n'a pas accès aux réseaux des étudiants). **Journal de bord** conseillé.
- **Coupure de Noël** : état de référence **J5** avant la pause, VM sauvegardées (snapshot + export `.ova`). **TP à faire à la maison** pendant la coupure : [`tp-noel-audit-automatique`](tp/tp-noel-audit-automatique.md), présenté en C10.

## Plan des séances

| Jour | Créneau | Contenu | Jalon |
|---|---|---|---|
| **1** | C1 | Slides d'introduction (métier, fondamentaux, mission, règles du jeu) · import des VM (téléchargées avant le jour 1) — **≈ 2 h, déborde de 30 min sur C2** | — |
| | C2 | *(30 min de fin d'introduction)* · **TP1 Premier jour chez Valtorine**, phase 1 : **enquête** sur les traces du prestataire (commandes de base, indices gradués) · comptes, `sudoers.d`, compte de service | J1 |
| | C3 | TP1 phase 2 : SSH par clé uniquement, bastion (`ProxyJump`), tunnel `-L`, retrait des clés du prestataire, fermeture du compte partagé | J2 |
| | C4 | TP1 phase 3 : systemd — explorer, **neutraliser les unités du prestataire**, écrire l'unité `pme-status`, résilience, durcissement | — |
| | C5 | TP1 phase 4 : script de contrôle lancé par un timer systemd · mises à jour de sécurité automatiques | J3 |
| **2** | C6 | **Rappels réseau** (slides `02-rappels-reseau` : couches, DHCP/DNS/HTTPS, diagnostic, requête vers le site de l'école, 1h20) · **TP2 Réseau et filtrage**, phase 1 : `ip`, `ss`, routes, réseau interne LAN, `gw` en routeur (observation avec tcpdump) | — |
| | C7 | TP2 phase 2 : reprendre le pare-feu nftables du prestataire (lire, éprouver, corriger), refus journalisés | J4 |
| | C8 | TP2 phase 3 : pfSense remplace `gw` (même adresse LAN), administré depuis le poste par le réseau host-only ; 2 VM : `pfsense`, `client` | — |
| | C9 | TP2 phase 4 : la même politique qu'en phase 2, dans pfSense ; comparaison avec nftables ; export chiffré de `config.xml` | J5 |
| | C10 | Rattrapage des jalons · **préparation du TP3** (paquet et client WireGuard, redirections VirtualBox) · **préparation de la pause** (état J5, snapshot et export des VM) | — |
| *Noël* | — | **TP de Noël « Le gardien de Valtorine »** : outil d'audit automatique (mode ponctuel, puis service quotidien), langage au choix · VM sauvegardées (état J5) | — |
| **3** | C11 | Quiz de reprise (10 min) · remise en route (point de reprise J5) · **TP3 pfSense en entreprise**, phase 1 : publier le site vitrine de la DMZ, proxy Squid obligatoire pour le LAN | — |
| | C12 | TP3 phase 2 : accès distant des administrateurs par **WireGuard**, limité au bastion | J6 |
| | C13 | **TP4 Observer et tracer**, phase 1 : `journalctl`, serveur de logs rsyslog sur `srv` (journaux de `gw`, `client` et pfSense) | J7 |
| | C14 | TP4 phase 2 : fail2ban (filtre maison contre les robots du site vitrine), auditd (qui modifie quoi, même derrière `sudo`) | J8 |
| | C15 | **Tampon** : fin du TP3 si besoin, rattrapage des jalons J4 à J8 · présentation de l'épreuve | — |
| **4** *(salle)* | C16 | Révision guidée · **exercices de panne** (VM cassées à réparer : démarrage en rescue, disque plein, service qui ne démarre plus) | — |
| | C17 | **Carte incident d'entraînement** au format de l'épreuve, puis correction collective | — |
| | C18-C19 | **Épreuve : construction + carte incident individuelle** (3 h) | — |
| | C20 | **Épreuve : écrit sur papier** (45 min) · bilan du module | — |

> Hypothèse : demi-journées = C1-C3 / C4-C5.

**TP bonus** (hors créneaux, pour ceux qui avancent vite) : **Stockage et sauvegarde** — LVM, restic, restauration prouvée.

**Pour aller plus loin** (facultatif, au fil des TP) : double authentification SSH (PAM), supervision (Netdata), audit de durcissement avec Lynis, **Ansible** pour rejouer la configuration du TP1 (IA permise : relire le playbook avant de l'exécuter).

## Jalons

| Jalon | Vérifié |
|---|---|
| J1 · Enquête et comptes | compte du prestataire sans sudo, verrouillé et expiré ; script root modifiable par tous corrigé ; groupe d'admins via `sudoers.d` ; root verrouillé ; compte de service sans shell |
| J2 · Accès SSH | authentification par clé uniquement ; root interdit en SSH ; `srv` accessible seulement en passant par le bastion ; clés du prestataire retirées ; compte partagé fermé |
| J3 · Services | unités du prestataire neutralisées (port 4444 fermé) ; page d'état `pme-status` servie sous un compte de service ; script de contrôle exécuté par un timer systemd ; mises à jour de sécurité automatiques actives |
| J4 · Passerelle Linux | `client` sort par `gw` (NAT nftables) ; politique par défaut « tout refuser », seuls les flux prévus passent, refus journalisés |
| J5 · pfSense | pfSense à la place de `gw` (WAN, ADMIN `192.168.56.2`, POSTES `10.42.10.1`), administré depuis le poste ; `client` ne sort qu'en web, ping et DNS par pfSense ; refus journalisés ; `config.xml` exporté chiffré |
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

## Pistes de TP (non développées)

Idées pour faire le lien entre le TP2 (passerelle nftables, puis pfSense sur un seul LAN) et le TP3 (passages contrôlés : publication en DMZ, proxy, VPN). Fil conducteur : passer de « je bloque tout » à « j'ouvre exactement ce qu'il faut, et je le prouve ».

| # | Idée | Contenu | Lien TP2 → TP3 | Effort | À la maison |
|---|---|---|---|---|---|
| 1 | **La matrice des flux** | Écrire la matrice des flux attendus à l'état TP3 (source, destination, port, motif), puis la **vérifier** avec `nmap` et `nc` depuis chaque zone (client, `gw`, `srv`). Les écarts sont des trous ou des règles manquantes. | La politique du TP2 devient un document vérifiable ; les flux du TP3 sont pensés avant d'être ouverts. | 3-4 h | très bien : rien à installer, résultat objectif |
| 2 | **DNS interne** | Résolveur DNS de pfSense : `srv.valtorine.lan`, `web.valtorine.lan`…, baux DHCP fixes. | Squid et le site du TP3 ont besoin de noms ; réutilise les rappels DNS. | 2 h | bien, mais une erreur DNS bloque la suite |
| 3 | **Préparer la VM `web`** | Les étudiants montent `web` en DMZ : nginx, site vitrine, certificat signé par une autorité de Valtorine (`openssl`), nftables local. | Le TP3 démarre avec un site prêt à publier ; prolonge l'HTTPS des rappels réseau. | 3-4 h | moyen : des `web` tous différents au TP3 |
| 4 | **Attaquer son propre pare-feu** | Le site en DMZ est compromis : depuis `web` (ou `gw`), que peut atteindre l'attaquant ? Balayage des zones, essai de rebond vers `srv` et le LAN, rapport des chemins trouvés et corrections. | Justifie la DMZ par la preuve ; prépare la règle « aucune zone vers le LAN » à la publication. | 3 h | bien, motivant en cyber |
| 5 | **La configuration pfSense sous git** | Sauvegarde automatique de `config.xml` (script par SSH), versionnée avec `git`, `diff` entre états, test de restauration sur une VM neuve. | Le `config.xml` exporté en fin de TP2 devient la base de la gestion des changements du TP3. | 2-3 h | bien |
| 6 | **Les journaux de pfSense vers `srv`** | Envoi des journaux du pare-feu vers `srv` en syslog, analyse des refus (qui, d'où, quels ports). | Plutôt TP2 → TP4 (journalisation centrale). | 2 h | bien |

Recommandations :

- **1** est le meilleur lien : le geste de base d'un ingénieur sécurité réseau (écrire les flux, ouvrir, vérifier). Se combine avec **4** en « pour aller plus loin » (même outil, point de vue de l'attaquant). Ferait aussi un bon exercice d'épreuve sans IA : vérifier la matrice sur sa propre infrastructure.
- **2** : plutôt une étape d'environ 1 h au début du TP3 qu'un TP entier.
- **3** : risqué ; mieux vaut fournir `web` préparé, comme `srv`.
- Formes possibles : TP bonus, « pour aller plus loin » du TP3, ou partie de l'épreuve. La coupure de Noël est déjà occupée par le TP « Le gardien de Valtorine ».

**À intégrer à la refonte du TP3** :

- les **zones DMZ et SERVEURS** et le **bastion en DMZ**, retirés du TP2 (simplification : 2 VM au plus). Attention : WAN, ADMIN, POSTES, DMZ et SERVEURS font 5 cartes pour pfSense, une de plus que l'interface de VirtualBox ; à trancher (5e carte avec `VBoxManage`, ou administration repassant par le bastion) ;
- la **préparation** retirée du TP2 : paquet WireGuard sur pfSense, client WireGuard sur le poste (droits administrateur à vérifier tôt), redirections VirtualBox TCP `127.0.0.1:8080` et UDP `127.0.0.1:51820` sur la carte NAT de `pfsense` ;
- **ufw** comme pare-feu local d'un serveur (`srv`) : `default deny incoming`, SSH autorisé depuis le bastion seulement, puis `nft list ruleset` pour constater que ufw écrit dans nftables. Règle à retenir : ne jamais mélanger ufw et un `nftables.conf` écrit à la main sur une même machine.

## Idée : suivi de la progression avec CTFd

Questions des TP à réponse exacte transformées en drapeaux CTFd, pour voir en direct où en est chacun (suivi, pas notation). Détail, drapeaux du TP1 et du TP2, choix CTFd / Moodle : [`../commun/ctfd/README.md`](../commun/ctfd/README.md) (note commune à tous les modules).

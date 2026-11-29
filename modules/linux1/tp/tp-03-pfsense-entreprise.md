---
title: "TP 3 — pfSense en entreprise"
sous-titre: "Travaux pratiques"
numerotation: false
---

::: objectifs
- Publier un service de la DMZ sur Internet, et comprendre ce qu'une DMZ protège.
- Imposer un proxy web au réseau interne : journaliser et filtrer la navigation.
- Donner un accès distant aux administrateurs par un VPN **WireGuard**, au strict nécessaire.
- Raisonner en défense en couches : pare-feu, configuration des serveurs, configuration des postes.
:::

::: prerequis
TP2 terminé (jalon J5) : pfSense en coupure avec LAN et DMZ, `srv` en DMZ, `gw` en bastion. Préparation faite avant Noël : paquet WireGuard sur pfSense, client WireGuard sur votre poste, redirections de ports VirtualBox. Si vos VM ont souffert pendant les vacances, repartez du **point de reprise** fourni.
:::

# Contexte

L'infrastructure est cloisonnée. La PME a maintenant trois demandes :

1. mettre en ligne son **site vitrine**, hébergé sur `srv` ;
2. **encadrer la navigation web** des postes : savoir où ils vont, et bloquer certains sites ;
3. permettre aux administrateurs de travailler **à distance**, sans exposer SSH sur Internet.

Le WAN de pfSense est la carte NAT de VirtualBox : pour simuler « Internet », votre poste joint pfSense par les **redirections de ports VirtualBox** créées avant Noël, sur `127.0.0.1`.

# Phase 1 — Publier et filtrer [1h30]{.points}

## 1.1 Remise en route

Quiz de reprise, puis vérifiez l'état J5 : `ssh srv` par le bastion, interface web de pfSense par le tunnel, `client` qui sort en HTTPS.

## 1.2 Publier le site vitrine

Sur `srv`, installez `nginx` et remplacez la page d'accueil par celle de la PME. Vérifiez depuis `client` : `curl http://10.10.20.20`.

Rendez le site joignable depuis « Internet » (la redirection VirtualBox TCP `8080` existe déjà) :

- **pfSense**, *Firewall › NAT › Port Forward* : WAN, TCP `8080` → `10.10.20.20` port `80`, avec la règle de filtrage associée ;
- **pfSense**, *Interfaces › WAN* : décochez « Block private networks and loopback addresses ».

Ouvrez `http://localhost:8080` sur votre poste.

❓ Pourquoi faut-il décocher le blocage des réseaux privés **dans ce labo** ? Pourquoi le laisse-t-on coché en production ?

❓ Le site est compromis demain : que peut atteindre l'attaquant depuis `srv` ? Et si le site avait été hébergé sur le LAN ?

## 1.3 Un proxy obligatoire pour le web du LAN

La navigation des postes du LAN doit passer **uniquement** par un proxy Squid installé sur `srv`, qui journalise tout et bloque une liste de domaines.

Sur `srv` :

- installez `squid` ;
- dans un fichier de `/etc/squid/conf.d/`, autorisez le réseau LAN et **bloquez** le domaine `example.org` et ses sous-domaines ;
- vérifiez la configuration (`sudo squid -k parse`) avant de recharger le service.

Dans pfSense, sur le LAN : remplacez l'autorisation web vers « any » par une autorisation **vers le proxy seulement** (`10.10.20.20`, TCP `3128`). Réinitialisez les états.

Sur `client`, indiquez le proxy au shell, puis testez :

```bash
export https_proxy=http://10.10.20.20:3128 http_proxy=http://10.10.20.20:3128
curl -sI https://www.debian.org | head -1                    # via le proxy : autorisé
curl -sI --noproxy '*' https://www.debian.org | head -1      # direct : refusé
curl -sI https://example.org | head -1                       # bloqué par le proxy (403)
```

Suivez les requêtes en direct sur `srv` : `sudo tail -f /var/log/squid/access.log`.

❓ Sans interception TLS, que voit le proxy d'une connexion HTTPS ? Que faudrait-il pour voir les URL complètes, et quelles questions (techniques, juridiques, éthiques) cela pose-t-il ?

❓ Pourquoi le proxy est-il en DMZ et pas sur le LAN ?

::: astuce
**Pour aller plus loin** : rendez le proxy permanent sur `client`, pour le shell (`/etc/profile.d/`) et pour `apt` (`/etc/apt/apt.conf.d/`). À partir de `access.log`, sortez les 5 domaines les plus visités et le nombre de requêtes refusées, avec un pipeline (`awk`, `sort`, `uniq -c`), comme dans l'enquête du TP1.
:::

# Phase 2 — Accès distant avec WireGuard [1h30]{.points}

## 2.1 Le besoin

Les administrateurs doivent joindre le bastion depuis chez eux.

❓ Pourquoi ne pas simplement publier le port SSH du bastion sur le WAN, comme le site vitrine ?

## 2.2 Le tunnel côté pfSense

- Activez WireGuard (paquet installé avant Noël) et créez un tunnel : port `51820`, clés générées par pfSense, adresse `10.10.99.1/24`.
- **pfSense** : règle WAN autorisant UDP `51820` vers l'adresse WAN (la redirection VirtualBox UDP existe déjà).

## 2.3 Le poste de l'administrateur

Dans le client WireGuard de votre poste (installé avant Noël), créez un tunnel qui :

- utilise l'adresse `10.10.99.2/24` ;
- joint pfSense par `127.0.0.1:51820` ;
- n'envoie dans le tunnel **que le trafic vers le bastion** (`AllowedIPs = 10.10.20.10/32`).

Déclarez votre poste comme pair dans pfSense (clé publique du poste, adresses autorisées `10.10.99.2/32`).

## 2.4 N'autoriser que le nécessaire

- **pfSense** : affectez l'interface du tunnel (*Interfaces › Assignments*), nommez-la `VPN`, et n'y autorisez que `10.10.99.0/24` → bastion (`10.10.20.10`), TCP `22`. Tout le reste : bloqué et journalisé.
- **`gw`** : votre `nftables.conf` n'accepte SSH que depuis le réseau d'administration. Ajoutez SSH depuis `10.10.99.0/24` sur l'interface DMZ, avec le filet de sécurité du TP2.

Activez le tunnel et connectez-vous « comme en télétravail » :

```bash
ssh alice@10.10.20.10                          # le bastion, par le VPN
ssh -J alice@10.10.20.10 alice@10.10.20.20     # srv, par le VPN puis le bastion
```

Vérifiez la poignée de main dans *Status › WireGuard*.

❓ La restriction au bastion existe deux fois : `AllowedIPs` sur le poste et règle sur l'interface `VPN`. Laquelle protège vraiment l'entreprise, et pourquoi garder les deux ?

❓ Un portable d'administrateur est volé. Que faites-vous, et en combien de temps ? Comparez avec les clés SSH du TP1.

## 2.5 Sauvegarder la configuration

Exportez de nouveau `config.xml` vers `srv` (droits `600`).

❓ Que contient maintenant `config.xml` de plus sensible qu'au TP2 ?

::: encadre
**Jalon J6 · pfSense en entreprise**

- le site vitrine de `srv` répond sur `http://localhost:8080` depuis le poste (redirection WAN) ;
- le LAN ne sort en web **que** par le proxy de `srv` ; `example.org` est bloqué ; les accès sont journalisés ;
- tunnel WireGuard établi ; depuis le VPN, seul SSH vers le bastion est autorisé, et `gw` l'accepte ;
- `config.xml` à jour sur `srv`.
:::

::: astuce
**Pour aller plus loin** : ajoutez un deuxième pair pour `bob`, puis révoquez-le. Passez le site vitrine en HTTPS. Montez le même tunnel avec WireGuard **sous Linux** (`wg-quick` sur `gw`) et comparez la configuration avec celle de pfSense.
:::

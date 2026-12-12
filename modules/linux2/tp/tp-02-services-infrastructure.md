---
title: "TP 2 — Services d'infrastructure"
sous-titre: "Travaux pratiques"
numerotation: false
---

::: objectifs
- Déployer un second serveur à partir d'une image de base, et le rendre unique.
- Publier des applications derrière un reverse proxy nginx, et fermer l'accès direct au serveur d'application.
- Durcir le frontal : ralentir, bannir et détecter les attaques, et prouver que ça marche.
- Tenir la zone DNS interne de l'entreprise, sans en faire un résolveur ouvert.
- Faire envoyer les alertes des serveurs par mail.
- Lire la sécurité du mail : SPF, DKIM, DMARC, et l'analyse d'un mail de phishing.
- Lancer et construire des conteneurs, en comprenant ce qu'ils changent pour la sécurité.
:::

::: prerequis
TP1 terminé (jalons J1 à J3) : `app` sert `www` et `intranet` en HTTPS. Notions de filtrage avec nftables (rappelées en 2.1). L'instantané `installation-propre` de `app` (TP1, phase 1).
:::

# Contexte

Les services de Valtorine tournent, mais tout le monde parle directement au serveur d'application : la moindre faille d'Apache ou de WordPress est exposée, et chaque nouveau service ajoute un port ouvert sur `app`. Les noms ne marchent que grâce au fichier `hosts` de votre poste, et quand la sauvegarde de cette nuit échouera, personne ne le saura.

Votre mission dans ce TP : **mettre un frontal devant `app`, donner des noms aux machines, faire remonter les alertes**, puis découvrir les conteneurs, qui serviront au TP3.

| Machine | Rôle | Adresse (réseau host-only) |
|---|---|---|
| votre poste | poste d'administration | `192.168.56.1` |
| `proxy` | frontal : reverse proxy nginx ; messagerie simulée | `192.168.56.40` |
| `app` | serveur d'application : web, base, SFTP, DNS, conteneurs | `192.168.56.50` |

`proxy` n'existe pas encore : vous allez la créer en clonant l'installation de `app`.

::: attention
Vous allez filtrer `app` avec nftables : **gardez une session SSH ouverte**, et la console VirtualBox à portée de main.
:::

::: info
**IA** : mêmes règles qu'au TP1. Les configurations nginx, bind9 et Postfix produites par une IA sont souvent fausses de façon subtile (directives obsolètes, options inventées) : **testez toujours** (`nginx -t`, `named-checkconf`, `postfix check`).
:::

# Phase 1 — Le frontal [1h30]{.points}

## 1.1 Le second serveur, par clonage

Réinstaller Ubuntu pour chaque serveur prendrait une heure à chaque fois. En entreprise, on part d'une **image de base** (*golden image*), qu'on duplique. Votre instantané `installation-propre` en est une : Ubuntu installé, adresse fixe, accès SSH par clé et durci.

Dans VirtualBox, **clonez `app` à partir de l'instantané `installation-propre`** : nom `proxy`, clone **intégral**, et **nouvelles adresses MAC** pour toutes les cartes.

::: attention
Le clone a la même adresse que `app` (`192.168.56.50`) : **éteignez `app`** tant que `proxy` n'a pas sa propre adresse, et travaillez dans la console de VirtualBox.
:::

Le clone est une copie exacte : il faut le rendre **unique**. Sur `proxy` :

- son **nom** : `proxy` (`hostnamectl`, et la ligne `127.0.1.1` de `/etc/hosts`) ;
- son **adresse** : `192.168.56.40/24` (netplan, comme en 1.3 du TP1) ;
- son **identifiant de machine**, avant et après :

```bash
cat /etc/machine-id
sudo rm /etc/machine-id && sudo systemd-machine-id-setup
```

- ses **clés d'hôte SSH** : notez leur empreinte (`ssh-keygen -lf /etc/ssh/ssh_host_ed25519_key.pub`), régénérez-les, vérifiez que l'empreinte a changé :

```bash
sudo rm /etc/ssh/ssh_host_*
sudo ssh-keygen -A
```

Redémarrez `proxy`, rallumez `app`, ajoutez une entrée `Host proxy` à votre `~/.ssh/config`, et connectez-vous.

❓ Votre clé est déjà acceptée par `proxy`, et le mot de passe déjà refusé. Pourquoi ?

❓ Si deux serveurs gardaient les mêmes clés d'hôte SSH, qu'est-ce qu'un attaquant qui vole celles de l'un pourrait faire contre l'autre ? Et que perturbe un `machine-id` en double (pensez au DHCP et aux journaux) ?

## 1.2 Le schéma cible

L'infrastructure à obtenir à la fin du TP :

<div class="schema-reseau">
<svg viewBox="0 0 1000 420" width="100%" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Schéma cible : le poste joint proxy en HTTPS, proxy joint app en HTTPS, app envoie ses alertes à proxy, le poste administre les deux en SSH">
<defs><marker id="fl" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0 L10 5 L0 10 z" fill="#0c3542"/></marker>
<marker id="flg" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0 L10 5 L0 10 z" fill="#3d5f68"/></marker>
<marker id="fla" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0 L10 5 L0 10 z" fill="#b0700e"/></marker></defs>
<rect x="560" y="0" width="200" height="46" rx="23" fill="#fff" stroke="#5f6f75" stroke-width="2" stroke-dasharray="6 5"/>
<text x="660" y="29" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:18px" fill="#5f6f75">Internet</text>
<line x1="610" y1="46" x2="460" y2="140" stroke="#5f6f75" stroke-width="2" stroke-dasharray="5 4"/>
<line x1="710" y1="46" x2="860" y2="140" stroke="#5f6f75" stroke-width="2" stroke-dasharray="5 4"/>
<text x="775" y="30" text-anchor="start" style="font-family:InterVar,sans-serif;font-size:13px" fill="#5f6f75">par la carte NAT de chaque VM</text>
<rect x="0" y="170" width="190" height="80" rx="4" fill="#e7eef0" stroke="#3d5f68" stroke-width="1.5"/>
<text x="95" y="204" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:17px" fill="#0c3542">Votre poste</text>
<text x="95" y="228" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-size:14px;font-weight:600" fill="#b0700e">192.168.56.1</text>
<rect x="340" y="140" width="220" height="140" rx="4" fill="#0c3542"/>
<text x="450" y="178" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-size:22px;font-weight:600" fill="#f2a93b">proxy</text>
<text x="450" y="202" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-size:14px;font-weight:600" fill="#f3f5f2">192.168.56.40</text>
<text x="450" y="232" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:14px" fill="#f3f5f2">nginx :443 · seul exposé</text>
<text x="450" y="254" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:13px" fill="#b3c1c2">fail2ban · Mailpit (phase 4)</text>
<rect x="760" y="140" width="240" height="140" rx="4" fill="#fff" stroke="#0c3542" stroke-width="2"/>
<text x="880" y="178" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-size:22px;font-weight:600" fill="#0c3542">app</text>
<text x="880" y="202" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-size:14px;font-weight:600" fill="#b0700e">192.168.56.50</text>
<text x="880" y="232" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:14px" fill="#0c3542">Apache :443 · MariaDB</text>
<text x="880" y="254" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:13px" fill="#5f6f75">DNS (phase 3) · Docker (phase 5)</text>
<line x1="190" y1="190" x2="334" y2="190" stroke="#0c3542" stroke-width="3" marker-end="url(#fl)"/>
<text x="262" y="180" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-size:13px;font-weight:600" fill="#0c3542">HTTPS 443</text>
<line x1="560" y1="175" x2="754" y2="175" stroke="#0c3542" stroke-width="3" marker-end="url(#fl)"/>
<text x="660" y="165" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-size:13px;font-weight:600" fill="#0c3542">HTTPS 443</text>
<text x="660" y="196" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:12px" fill="#5f6f75">seul web accepté par app</text>
<line x1="760" y1="240" x2="566" y2="240" stroke="#3d5f68" stroke-width="2" stroke-dasharray="4 4" marker-end="url(#flg)"/>
<text x="660" y="230" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-size:12px;font-weight:600" fill="#3d5f68">SMTP 1025</text>
<text x="660" y="261" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:12px" fill="#5f6f75">alertes (phase 4)</text>
<path d="M95 250 L95 340 L880 340 L880 286" fill="none" stroke="#b0700e" stroke-width="2" stroke-dasharray="7 5" marker-end="url(#fla)"/>
<path d="M450 340 L450 286" fill="none" stroke="#b0700e" stroke-width="2" stroke-dasharray="7 5" marker-end="url(#fla)"/>
<text x="250" y="332" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-size:13px;font-weight:600" fill="#b0700e">SSH 22 · administration</text>
<text x="665" y="364" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:14px" fill="#5f6f75">réseau host-only 192.168.56.0/24</text>
<text x="0" y="410" text-anchor="start" style="font-family:InterVar,sans-serif;font-size:13px" fill="#5f6f75">Accès web direct du poste vers app : refusé (phase 2).</text>
</svg>
</div>

Dans le fichier `hosts` de votre poste, faites pointer `www` et `intranet` vers **`proxy`** (`192.168.56.40`).

❓ Avant de commencer, citez trois choses qu'un reverse proxy apporte, en sécurité ou en exploitation, par rapport à un serveur d'application exposé directement.

## 1.3 Le certificat du frontal

`proxy` présente désormais les sites aux navigateurs : il lui faut son certificat. Cette fois, **la clé privée ne quitte pas la machine qui l'utilise** :

1. sur `proxy`, générez la clé et une demande de certificat (CSR) pour les deux noms ;
2. copiez **seulement la demande** sur `app`, signez-la avec la CA de Valtorine, rapportez le certificat sur `proxy` ;
3. installez la CA de Valtorine dans le magasin de confiance de `proxy` (`update-ca-certificates`, comme au TP1).

❓ Au TP1, la clé de `app` a été générée au même endroit que la CA. Pourquoi la méthode de cette phase est-elle la bonne ?

## 1.4 nginx

Installez `nginx` sur `proxy`. Partez de ce modèle, à enregistrer dans `/etc/nginx/sites-available/valtorine` :

```nginx
server_tokens off;                       # pas de version dans les réponses

# 1. Tout nom inconnu : on ferme la connexion, sans rien répondre
server {
    listen 80 default_server;
    listen 443 ssl default_server;
    ssl_reject_handshake on;
    return 444;
}

# 2. HTTP : redirection permanente vers HTTPS
server {
    listen 80;
    server_name www.valtorine.internal intranet.valtorine.internal;
    return 301 https://$host$request_uri;
}

# 3. Le frontal HTTPS
server {
    listen 443 ssl;
    http2 on;
    server_name www.valtorine.internal intranet.valtorine.internal;

    ssl_certificate     /etc/ssl/certs/proxy.crt;
    ssl_certificate_key /etc/ssl/private/proxy.key;
    ssl_protocols       TLSv1.2 TLSv1.3;

    location / {
        proxy_pass https://192.168.56.50;
        # À compléter : vérifier le certificat d'app avec la CA de Valtorine
        #   (proxy_ssl_verify, proxy_ssl_trusted_certificate,
        #    proxy_ssl_server_name, proxy_ssl_name)
        # À compléter : transmettre le nom demandé et l'adresse du client
        #   (proxy_set_header Host, X-Forwarded-For, X-Forwarded-Proto)
    }
}
```

Lisez chaque bloc avant de le copier : vous devez pouvoir expliquer chaque ligne. Activez le site (lien dans `sites-enabled/`), retirez le site `default` livré par le paquet, puis :

```bash
sudo nginx -t && sudo systemctl reload nginx
curl -I https://www.valtorine.internal        # depuis votre poste
```

❓ Si nginx ne transmettait pas l'en-tête `Host`, que recevrait Apache, et quel site servirait-il ?

❓ nginx pourrait parler à `app` en HTTP, plus simplement. Que perdrait-on ? Dans quels cas une entreprise l'accepte-t-elle ?

## 1.5 La vraie adresse du client

Ouvrez le journal d'accès de l'intranet sur `app`.

❓ Quelle adresse IP apparaît pour vos requêtes ? Pourquoi est-ce un problème, par exemple pour fail2ban ou pour une enquête ?

Activez le module Apache `remoteip` pour qu'Apache prenne l'adresse du client dans `X-Forwarded-For`, **seulement** quand la requête vient de `proxy` (`RemoteIPHeader`, `RemoteIPInternalProxy`). Vérifiez que le journal montre maintenant `192.168.56.1`.

❓ Le module propose aussi `RemoteIPTrustedProxy`. Lisez sa documentation : pourquoi ne convient-il pas ici ?

❓ Pourquoi limiter la confiance à l'adresse de `proxy` ? Que ferait un attaquant qui envoie lui-même un en-tête `X-Forwarded-For: 10.0.0.1` ?

::: astuce
**Pour aller plus loin** : mettez en cache les images de l'intranet sur `proxy` (`proxy_cache`) et mesurez la différence. Côté Ansible : `proxy` devient votre poste de contrôle ; écrivez un inventaire avec `app` et `proxy`, et lancez `ansible all -m ping`.
:::

# Phase 2 — Durcir le frontal [1h30]{.points}

Le frontal est maintenant la porte d'entrée de Valtorine : c'est lui qui voit passer les robots, les scans et les attaques par force brute. On ferme les autres portes, puis on lui apprend à **ralentir**, **bannir** et **détecter**, et on vérifie à chaque fois que ça marche.

## 2.1 Fermer l'accès direct

nftables est le pare-feu du noyau Linux. Ses règles sont rangées dans des **tables**, qui contiennent des **chaînes** accrochées à un point de passage des paquets (`input` : paquets destinés à la machine). Chaque chaîne a une **politique par défaut**, appliquée quand aucune règle ne correspond. Point de départ :

```bash
#!/usr/sbin/nft -f
# /etc/nftables.conf — filtrage d'app
table inet filtre
delete table inet filtre          # on ne vide que notre table, pas celles des autres (Docker…)

table inet filtre {
    chain input {
        type filter hook input priority filter; policy drop;
        iif lo accept
        ct state established,related accept
        # À compléter
        limit rate 5/minute log prefix "nft-refus: "     # le reste est jeté par la politique
    }
}
```

Sur `app`, complétez ce fichier `/etc/nftables.conf` :

- politique par défaut : **tout refuser** en entrée, refus journalisés ;
- autorisés : boucle locale, connexions établies, ICMP ;
- **SSH** (et donc SFTP) depuis le réseau host-only ;
- **HTTP et HTTPS depuis `proxy` seulement**.

Testez **depuis votre poste**, pas depuis `app` ni `proxy` :

```bash
# en passant par proxy : doit répondre
curl -I https://www.valtorine.internal
# en s'adressant directement à app : doit échouer (délai dépassé)
curl -kI --max-time 5 --resolve www.valtorine.internal:443:192.168.56.50 https://www.valtorine.internal
```

❓ Lancée sur `app` elle-même, la seconde commande répond. Pourquoi ? Et lancée sur `proxy` ?

Arrêtez Apache sur `app` et rechargez la page dans votre navigateur. Relancez-le.

❓ Quel code HTTP renvoie nginx quand `app` ne répond plus ? Ajoutez-le à votre tableau du TP1.

❓ phpMyAdmin (tunnel SSH vers `127.0.0.1:8081`) et le dépôt SFTP de Transalp fonctionnent-ils toujours ? Pourquoi ?

## 2.2 Ralentir les tentatives de connexion

Une attaque par **force brute** essaie des milliers de mots de passe sur la page de connexion de WordPress (`/wp-login.php`).

❓ WordPress bloque-t-il de lui-même un compte ou une adresse après plusieurs échecs ? Essayez 20 mauvais mots de passe dans le navigateur, puis cherchez la réponse dans la documentation de WordPress.

Sur `proxy`, limitez les requêtes vers `/wp-login.php` à **10 par minute et par adresse IP**, avec une petite marge (`burst`), et un code **429** au-delà :

- la zone de limitation dans `/etc/nginx/conf.d/limites.conf` (`limit_req_zone`) ;
- un bloc `location = /wp-login.php` dans le serveur de l'intranet, qui applique la limite (`limit_req`, `limit_req_status`) et transmet à `app` comme le reste.

Testez depuis votre poste :

```bash
for i in $(seq 1 20); do
  curl -s -o /dev/null -w '%{http_code} ' https://intranet.valtorine.internal/wp-login.php
done; echo
```

❓ Combien de réponses 200 avant le premier 429 ? Pourquoi ? Que se passe-t-il si vous attendez une minute ?

❓ Toute l'entreprise sort parfois sur Internet avec **une seule adresse IP** (NAT). Quel effet aurait une limite trop basse ? Comment choisir la valeur ?

## 2.3 Bannir la force brute

Ralentir ne suffit pas : on veut **bannir** une adresse qui échoue trop souvent. Installez **fail2ban** sur `proxy`.

D'abord, observez le journal d'accès de nginx pendant une connexion **ratée**, puis **réussie**, à l'intranet :

```bash
sudo tail -f /var/log/nginx/access.log | grep wp-login
```

❓ Quel code HTTP renvoie WordPress pour un mot de passe faux ? Et pour un mot de passe juste ? Pourquoi n'est-ce pas un 401 ?

Écrivez :

- un **filtre** `/etc/fail2ban/filter.d/nginx-wp-login.conf` qui repère les échecs de connexion dans le journal d'accès de nginx (pensez aussi aux réponses 429) ;
- une **prison** dans `/etc/fail2ban/jail.d/valtorine.conf` : 5 échecs en 10 minutes, bannissement d'une heure, par **nftables**.

Testez le filtre sur le journal avant d'activer la prison :

```bash
sudo fail2ban-regex /var/log/nginx/access.log /etc/fail2ban/filter.d/nginx-wp-login.conf
```

Puis jouez l'attaquant **depuis `app`**, pas depuis votre poste : vous vous banniriez vous-même.

```bash
# sur app : 10 tentatives ratées vers le frontal
for i in $(seq 1 10); do
  curl -s -o /dev/null -w '%{http_code} ' --resolve intranet.valtorine.internal:443:192.168.56.40 \
       -d "log=admin&pwd=essai$i" https://intranet.valtorine.internal/wp-login.php
done; echo
```

```bash
# sur proxy
sudo fail2ban-client status nginx-wp-login
sudo nft list ruleset | grep -A3 -i f2b
```

Vérifiez que `app` n'obtient plus aucune réponse de `proxy`, puis **levez le bannissement** (`fail2ban-client set … unbanip`) : `app` devra joindre `proxy` en phase 4 pour envoyer ses alertes.

❓ Quelle différence entre la limitation de débit de nginx et fail2ban ? Lequel agit avant que la requête atteigne WordPress, lequel coupe toute connexion de l'attaquant ?

❓ Pourquoi bloquer au frontal plutôt que dans WordPress, avec une extension ? Quelle limite a fail2ban face à un réseau de machines infectées (*botnet*) qui essaie un mot de passe par adresse ?

## 2.4 Détecter les scans

Avant d'attaquer, on **balaie** : un scanner cherche des fichiers oubliés (`.env`, `.git/`, sauvegardes), des interfaces d'administration, des versions vulnérables. Depuis `app`, jouez le scanner :

```bash
sudo apt install nmap
nmap -p 443 --script http-enum --script-args http.host=www.valtorine.internal 192.168.56.40
```

❓ Combien de requêtes le scan a-t-il envoyées (`wc -l` sur les nouvelles lignes du journal) ? Quels codes HTTP dominent ? Qu'est-ce qui trahit l'outil dans le journal ?

Écrivez une seconde prison, `nginx-scan`, qui bannit une adresse qui :

- demande un **chemin sensible** (`.env`, `.git/`, `wp-config.php` suivi d'un suffixe, `phpmyadmin`…) : un seul essai suffit ;
- **ou** accumule les erreurs 404 en peu de temps (à vous de fixer le seuil).

Testez-la sur le journal avec `fail2ban-regex`, relancez le scan depuis `app`, vérifiez le bannissement, puis levez-le.

❓ Donnez un exemple de **faux positif** : un utilisateur légitime banni par cette prison. Comment le réduire, sans laisser passer les scanners ?

::: encadre
**Jalon J4 · Frontal** — à valider avec le formateur

- `www` et `intranet` s'ouvrent sans alerte, servis par `proxy` ; `http://` redirige vers `https://` ;
- nginx vérifie le certificat d'`app` ; un nom inconnu n'obtient aucune réponse ;
- un accès web direct à `app` depuis le poste échoue ; SSH vers `app` fonctionne toujours ;
- les journaux d'Apache montrent l'adresse du poste, pas celle de `proxy` ;
- au-delà de la limite, `/wp-login.php` répond 429 ;
- les prisons `nginx-wp-login` et `nginx-scan` bannissent `app` lors des tests (montrer `fail2ban-client status`), et le bannissement a été levé.
:::

::: astuce
**Pour aller plus loin** : ajoutez les en-têtes de sécurité (`X-Content-Type-Options`, `Content-Security-Policy`, `Referrer-Policy`) et vérifiez-les avec `curl -I`. Remplacez fail2ban par **CrowdSec**, qui partage les adresses malveillantes entre ses utilisateurs. Placez un pare-feu applicatif (WAF : ModSecurity ou Coraza avec les règles OWASP CRS) devant l'intranet. Côté Ansible : déployez les prisons fail2ban avec des templates.
:::


# Phase 3 — Le DNS interne [1h30]{.points}

Fini le fichier `hosts` : `app` devient le **serveur DNS** de Valtorine, avec bind9.

## 3.1 Deux métiers

❓ Quelle différence entre un serveur DNS **faisant autorité** et un **résolveur** ? Lequel interrogez-vous en tapant une adresse dans votre navigateur ? Observez une résolution complète :

```bash
dig +trace www.esiea.fr
```

## 3.2 bind9 en résolveur, pour le réseau interne seulement

Installez `bind9` et `bind9-dnsutils` sur `app`. Dans `/etc/bind/named.conf.options` :

- une `acl` « interne » : la boucle locale et `192.168.56.0/24` ;
- la récursion et les requêtes autorisées **pour cette acl seulement** ;
- les requêtes que `app` ne sait pas résoudre sont transmises (`forwarders`) au DNS de la carte NAT de VirtualBox, `10.0.2.3` ;
- aucun transfert de zone (`allow-transfer`) ;
- la version de bind cachée (`version`).

Ouvrez le port 53 (UDP **et** TCP) au réseau host-only dans le nftables d'`app`.

```bash
sudo named-checkconf
sudo systemctl restart named
dig @192.168.56.50 www.esiea.fr
```

❓ Un résolveur ouvert à tout Internet sert d'arme dans les attaques par **amplification**. Expliquez le principe. Quelle ligne de votre configuration l'empêche ?

❓ Pourquoi le DNS a-t-il besoin de TCP, et pas seulement d'UDP ?

## 3.3 La zone `valtorine.internal`

Déclarez la zone dans `/etc/bind/named.conf.local` et écrivez son fichier `/etc/bind/zones/db.valtorine.internal` :

- un enregistrement **SOA** et un **NS** (`ns.valtorine.internal`) ;
- des enregistrements **A** pour `ns`, `app` et `proxy` ;
- `www` et `intranet` pointent vers `proxy` (A ou CNAME : à vous de choisir, et de justifier).

Puis la **zone inverse** `56.168.192.in-addr.arpa`, avec les **PTR** de `app` et `proxy`.

```bash
sudo named-checkzone valtorine.internal /etc/bind/zones/db.valtorine.internal
sudo rndc reload
dig @192.168.56.50 intranet.valtorine.internal
dig @192.168.56.50 -x 192.168.56.40
```

❓ À quoi sert le numéro de série du SOA ? Que se passe-t-il si vous modifiez la zone sans l'augmenter ? Quelle convention d'écriture permet de ne jamais se tromper ?

❓ `dig axfr valtorine.internal @192.168.56.50` : que renvoie-t-il ? Qu'obtiendrait un attaquant si le transfert de zone était ouvert ?

## 3.4 Les serveurs utilisent le DNS

Configurez `proxy` (et `app` elle-même) pour résoudre par `192.168.56.50`, avec `valtorine.internal` comme domaine de recherche : dans le fichier netplan de la carte host-only (`/etc/netplan/`), puis `sudo netplan apply`.

```bash
resolvectl status enp0s8
ping -c1 app                # le domaine de recherche complète le nom
```

Remplacez l'adresse IP d'`app` par son nom (`app.valtorine.internal`) dans la configuration de nginx.

❓ Le poste garde son fichier `hosts`. Dans une vraie entreprise, comment les postes apprennent-ils l'adresse du DNS interne ?

::: astuce
**Pour aller plus loin** : installez un **second serveur DNS**, secondaire, sur `proxy`, qui reçoit la zone par transfert (autorisé à lui seul, et signé par une clé TSIG). Signez la zone avec **DNSSEC** (`dnssec-policy default;`) et observez les enregistrements `RRSIG`. Côté Ansible : générez le fichier de zone à partir d'un template Jinja2 et d'une liste de machines.
:::

# Phase 4 — Le mail [1h30]{.points}

Comme la plupart des PME, Valtorine n'héberge pas ses boîtes aux lettres : elles sont chez un fournisseur. Dans ce TP, ce fournisseur est simulé sur `proxy` par **Mailpit**, un outil de test qui accepte tous les mails en SMTP et les affiche dans une interface web.

## 4.1 La messagerie simulée

Sur `proxy`, installez Mailpit depuis le dépôt officiel du projet (`github.com/axllent/mailpit`), sous un compte de service :

```bash
cd /tmp
curl -LO https://github.com/axllent/mailpit/releases/latest/download/mailpit-linux-amd64.tar.gz
tar -xzf mailpit-linux-amd64.tar.gz mailpit           # arm64 sur Mac à puce Apple
sudo install -m 755 mailpit /usr/local/bin/mailpit
sudo useradd --system --home-dir /var/lib/mailpit --create-home --shell /usr/sbin/nologin mailpit
```

```ini
# /etc/systemd/system/mailpit.service
[Unit]
Description=Mailpit - messagerie simulée de Valtorine
After=network-online.target

[Service]
User=mailpit
ExecStart=/usr/local/bin/mailpit --smtp 0.0.0.0:1025 --listen 127.0.0.1:8025 --database /var/lib/mailpit/mailpit.db
Restart=on-failure

[Install]
WantedBy=multi-user.target
```

Activez le service, vérifiez les ports en écoute (`ss -tlnp`), puis ouvrez l'interface par un tunnel :

```bash
ssh -N -L 8025:127.0.0.1:8025 proxy     # puis http://localhost:8025 sur le poste
```

❓ La documentation de Mailpit propose aussi une installation en une ligne, `curl … install.sh | sudo bash`. Pourquoi ne l'avons-nous pas utilisée ?

❓ Quel port est ouvert au réseau, lequel ne l'est pas, et pourquoi ce choix ?

## 4.2 Le domaine reçoit du mail

Dans la zone `valtorine.internal`, ajoutez `mail` (vers `proxy`) et l'enregistrement **MX** du domaine.

```bash
dig @192.168.56.50 MX valtorine.internal
```

## 4.3 Les serveurs envoient leurs alertes

Sur `app`, installez **Postfix** en **satellite** : il n'accepte rien du réseau et relaie tout vers le serveur de mail de Valtorine.

- à l'installation, choisissez *Satellite system* ; relais : `[mail.valtorine.internal]:1025` ;
- vérifiez dans `/etc/postfix/main.cf` qu'il n'écoute qu'en local (`inet_interfaces`) et qu'il ne se croit destinataire d'aucun domaine (`mydestination`) ;
- les mails adressés à `root` partent vers `admins@valtorine.internal` (table `virtual_alias_maps`).

```bash
sudo apt install mailutils
echo "Premier mail de app" | mail -s "Test depuis app" root
mailq                                    # file d'attente
sudo journalctl -u postfix@- -n 20       # le relais a-t-il accepté ?
```

❓ Le mail est-il arrivé dans Mailpit ? Pour quel destinataire ? Qu'indique l'en-tête `Received` ?

❓ Pourquoi `inet_interfaces = loopback-only` ? Qu'est-ce qu'un **relais ouvert**, et qu'en font les spammeurs ?

## 4.4 Une alerte quand la sauvegarde échoue

Écrivez une unité générique `alerte-mail@.service`, qui envoie par mail à `admins@valtorine.internal` l'état (`systemctl status --full`) de l'unité dont le nom lui est passé en paramètre (`%i`). Ajoutez dans `sauvegarde-intranet.service` du TP1 :

```ini
[Unit]
OnFailure=alerte-mail@%n.service
```

Provoquez un échec de la sauvegarde (par exemple en retirant le droit d'exécution du script), lancez-la, vérifiez que l'alerte arrive, puis réparez.

Faites aussi envoyer à `admins@valtorine.internal` les rapports des mises à jour automatiques (`Unattended-Upgrade::Mail` dans `/etc/apt/apt.conf.d/50unattended-upgrades`).

❓ Une alerte qui arrive chaque nuit pour rien finit par ne plus être lue. Que faut-il envoyer, et à qui ?

## 4.5 Le mail sur Internet : qui a le droit d'envoyer ?

SMTP ne vérifie pas l'expéditeur : n'importe quel serveur peut envoyer un mail « de » `impots.gouv.fr`. Trois mécanismes publiés **dans le DNS** permettent au destinataire de vérifier :

| Mécanisme | Enregistrement | Il répond à… |
|---|---|---|
| SPF | `TXT` du domaine, `v=spf1 …` | quels serveurs ont le droit d'envoyer pour ce domaine ? |
| DKIM | `TXT` de `<sélecteur>._domainkey.<domaine>` | le mail a-t-il été signé par le domaine, et n'a-t-il pas été modifié ? |
| DMARC | `TXT` de `_dmarc.<domaine>` | que faire si SPF et DKIM échouent, ou ne correspondent pas au domaine affiché ? |

Pour trois domaines, `impots.gouv.fr`, `esiea.fr` et un domaine de votre choix (votre banque, un site marchand), relevez avec `dig` :

```bash
dig +short MX impots.gouv.fr
dig +short TXT impots.gouv.fr | grep spf
dig +short TXT _dmarc.impots.gouv.fr
```

❓ Pour chaque domaine : la politique SPF se termine-t-elle par `-all` ou `~all` ? Quelle est la politique DMARC (`p=none`, `quarantine` ou `reject`) ? Lequel des trois est le mieux protégé contre l'usurpation ?

❓ Pour DKIM, il faut connaître le **sélecteur**. Ouvrez la source d'un mail reçu dans votre propre messagerie, trouvez l'en-tête `DKIM-Signature`, et relevez le domaine (`d=`) et le sélecteur (`s=`). Interrogez ensuite la clé publique correspondante.

## 4.6 Analyser un mail suspect

Sur Internet, les adresses des salariés sont en `@valtorine.example`, le domaine public de Valtorine. L'un d'eux a reçu le mail fourni avec le TP (`mail-suspect.eml`). Ouvrez-le **dans un éditeur de texte**, pas dans un logiciel de messagerie.

❓ **M1** · Quel est le **vrai** serveur d'origine (adresse IP) ? Lisez les en-têtes `Received` dans le bon sens.

❓ **M2** · Quel domaine apparaît dans le `From` affiché, et quel domaine dans le `Return-Path` ? Lequel SPF a-t-il vérifié ?

❓ **M3** · SPF est `pass`, et pourtant DMARC est `fail`. Expliquez cette contradiction apparente : c'est la notion d'**alignement**.

❓ **M4** · Relevez au moins trois autres indices de phishing dans les en-têtes et dans le corps du mail.

❓ **M5** · La politique DMARC de `valtorine.example` est `p=none`. Qu'aurait changé `p=reject` pour ce mail ? Pourquoi une entreprise commence-t-elle quand même par `p=none` ?

## 4.7 La politique mail de Valtorine

Dans votre zone `valtorine.internal`, publiez :

- un **SPF** qui n'autorise que `mail.valtorine.internal`, et refuse tout le reste ;
- un **DMARC** en `p=reject`, avec les rapports agrégés envoyés à `dmarc@valtorine.internal`.

Vérifiez avec `dig @192.168.56.50 TXT …`.

::: encadre
**Jalon J5 · DNS et mail** — à valider avec le formateur

- `app` résout `valtorine.internal` (zone directe et inverse) et Internet pour le réseau interne ; la version de bind est masquée ; le transfert de zone est refusé ;
- `proxy` résout par `app` ; nginx désigne `app` par son nom ;
- un mail envoyé à `root` sur `app` arrive dans Mailpit, adressé à `admins@valtorine.internal` ; un échec de la sauvegarde déclenche une alerte ;
- le MX, le SPF et le DMARC de `valtorine.internal` sont publiés ;
- les réponses M1 à M5 sont dans votre journal.
:::

::: astuce
**Pour aller plus loin** : signez les mails sortants d'`app` avec **DKIM** (OpenDKIM branché sur Postfix), publiez la clé dans la zone, et retrouvez l'en-tête `DKIM-Signature` dans Mailpit. Côté Ansible : le module `community.general.mail` envoie un mail à la fin d'un playbook.
:::

# Phase 5 — Premiers conteneurs [1h30]{.points}

## 5.1 Installer Docker

Sur `app` :

```bash
sudo apt install docker.io docker-compose-v2
sudo docker run hello-world
```

Beaucoup de tutoriels ajoutent l'utilisateur au groupe `docker` pour ne plus taper `sudo`. Avant de le faire, lisez ceci :

```bash
sudo docker run --rm -v /:/hote alpine cat /hote/etc/shadow
```

❓ Que montre cette commande ? Qu'en concluez-vous sur le groupe `docker` ? Vous continuerez donc avec `sudo`.

## 5.2 Un conteneur, ce n'est pas une VM

```bash
sudo docker run -it --rm alpine sh
#   dans le conteneur :
cat /etc/os-release; uname -r; ps; ip -br address; exit
```

❓ Quelle distribution, quel noyau ? Comparez avec `app`. Qu'est-ce que le conteneur partage avec l'hôte, et qu'est-ce qui lui est propre ?

Lancez maintenant un serveur Apache en conteneur, en arrière-plan :

```bash
sudo docker run -d --name essai -p 8080:80 httpd:2.4
sudo docker ps
curl -I http://127.0.0.1:8080
sudo docker logs essai
sudo docker exec -it essai sh
```

## 5.3 La surprise du pare-feu

Depuis **votre poste**, ouvrez `http://192.168.56.50:8080`.

❓ La page s'affiche, alors que votre nftables refuse tout ce qui n'est pas prévu. Regardez `sudo nft list ruleset` : qu'a ajouté Docker ? Pourquoi votre chaîne `input` n'a-t-elle jamais vu ces paquets ?

Supprimez ce conteneur et relancez-le en ne publiant le port **que sur `127.0.0.1`**. Vérifiez depuis le poste que la page ne s'affiche plus, et depuis `app` qu'elle répond toujours.

::: attention
Beaucoup d'exemples de `nftables.conf` commencent par `flush ruleset`, qui vide **toutes** les tables, y compris celles de Docker : au redémarrage de nftables, les conteneurs perdent le réseau jusqu'à un `sudo systemctl restart docker`. C'est pourquoi le point de départ de la phase 1 ne supprime que **votre** table (`delete table inet filtre`).
:::

## 5.4 Construire son image

Valtorine veut une petite page « **état des livraisons** » écrite en PHP. Dans `~/livraisons/`, créez `index.php` :

```php
<?php
$message = getenv('MESSAGE') ?: 'Aucune information';
echo "<h1>Livraisons Transalp</h1>";
echo "<p>" . htmlspecialchars($message) . "</p>";
echo "<p>Servi par le conteneur " . gethostname() . "</p>";
```

Écrivez un `Dockerfile` qui :

- part de l'image officielle `php` en variante `apache`, avec une **version précise** (pas `latest`) ;
- copie `index.php` dans la racine du site de l'image ;
- déclare le port exposé.

Construisez l'image sous le nom `valtorine/livraisons:1.0`, puis lancez-la avec une politique de redémarrage, un message passé par variable d'environnement, et le port publié sur `127.0.0.1:8081`… qui est déjà pris : choisissez-en un autre.

```bash
sudo docker build -t valtorine/livraisons:1.0 ~/livraisons
sudo docker images
sudo docker history valtorine/livraisons:1.0
```

❓ Pourquoi ne jamais utiliser `latest` en production ?

❓ Modifiez `index.php` et reconstruisez : quelles étapes du `build` sont refaites, lesquelles viennent du cache ? Pourquoi place-t-on le `COPY` du code **après** l'installation des paquets ?

❓ Redémarrez `app` : le conteneur est-il revenu ? Quelle option en est responsable ?

::: encadre
**Jalon J6 · Docker** — à valider avec le formateur

- `alice` n'est pas dans le groupe `docker` ;
- l'image `valtorine/livraisons:1.0` est construite depuis votre `Dockerfile`, sur une image de base de version fixée ;
- le conteneur tourne, redémarre avec la machine, et n'est publié que sur `127.0.0.1` ;
- votre `nftables` et Docker cohabitent après un redémarrage d'`app`.
:::

::: astuce
**Pour aller plus loin** : faites tourner le conteneur **sans être root** (directive `USER`, port non privilégié) et en lecture seule (`--read-only`). Analysez votre image avec **Trivy** : combien de vulnérabilités connues contient l'image de base ? Comparez avec une variante `alpine` ou une image distroless. Côté Ansible : le module `community.docker.docker_container`.
:::

# Annexe — Indices {.saut-page}

N'ouvrez un indice qu'après 10 minutes de recherche, et toujours dans l'ordre.

## 1.4 · nginx vers app en HTTPS

1. `proxy_pass https://192.168.56.50;` : nginx ouvre une connexion TLS vers `app`. Pour vérifier le certificat, il doit connaître la CA **et** savoir quel nom attendre.
2. `proxy_ssl_name $host;` attend le nom demandé par le client ; `proxy_ssl_server_name on;` l'envoie en SNI à Apache.
3. `proxy_ssl_trusted_certificate /etc/ssl/certs/ca-certificates.crt;` (le magasin du système, qui contient la CA de Valtorine après `update-ca-certificates`) et `proxy_ssl_verify on;`.

## 2.1 · Le nftables d'app

1. Une règle = un critère (adresse source `ip saddr`, protocole et port `tcp dport`) suivi d'une décision (`accept`). Pour l'ICMP : `meta l4proto { icmp, ipv6-icmp } accept`.
2. `ip saddr 192.168.56.0/24 tcp dport 22 accept` et `ip saddr 192.168.56.40 tcp dport { 80, 443 } accept`.
3. `sudo nft -c -f /etc/nftables.conf` vérifie sans appliquer ; `sudo systemctl enable --now nftables`.

## 2.2 · La limitation de débit

1. Deux directives : la zone (`limit_req_zone`), déclarée une fois dans le contexte `http` (c'est le cas des fichiers de `conf.d/`), et son application (`limit_req`), dans un `location`.
2. La clé de la zone est l'adresse du client sous forme binaire : `$binary_remote_addr`. Le débit s'écrit `rate=10r/m`.
3. `location = /wp-login.php { limit_req zone=connexion burst=5 nodelay; limit_req_status 429; … }`, sans oublier de reprendre le `proxy_pass` et les `proxy_set_header` du `location /`.

## 2.3 · Le filtre fail2ban

1. Un filtre est une section `[Definition]` avec une expression `failregex`, où `<HOST>` marque l'adresse du client.
2. Dans le format `combined` de nginx, la ligne commence par l'adresse, et la requête est entre guillemets : `"POST /wp-login.php HTTP/1.1" 200`.
3. `failregex = ^<HOST> \S+ \S+ \[[^]]*\] "POST /wp-login\.php[^"]*" (200|429)`. Prison : `enabled = true`, `port = http,https`, `logpath = /var/log/nginx/access.log`, `maxretry = 5`, `findtime = 10m`, `bantime = 1h`, `banaction = nftables-multiport`.

## 3.3 · Le fichier de zone

1. Partez de `/etc/bind/db.local`, qui a déjà la bonne structure.
2. Chaque nom sans point final est complété par l'origine de la zone ; avec un point final, il est complet. `ns.valtorine.internal.` (avec le point) et `ns` désignent le même nom.
3. Série au format `AAAAMMJJNN` : `2026120801` pour la première version du 8 décembre 2026.

## 4.3 · root vers admins

1. En satellite, Postfix ne livre rien en local : `/etc/aliases` ne sert plus. Il faut réécrire l'adresse avant l'envoi.
2. `virtual_alias_maps = hash:/etc/postfix/virtual` dans `main.cf`, et une ligne par adresse dans `/etc/postfix/virtual`.
3. L'adresse à réécrire est complète : `root@` suivi du contenu de `/etc/mailname`. Après chaque modification : `sudo postmap /etc/postfix/virtual` et `sudo systemctl reload postfix`.

## 4.6 · Lire les en-têtes

1. Chaque serveur traversé **ajoute** un `Received` **en haut** : on lit du bas vers le haut.
2. Le premier `Received` ajouté par un serveur de confiance (celui de Valtorine) est le seul fiable ; ceux du dessous peuvent être inventés.
3. Dans `Authentication-Results`, `smtp.mailfrom=` donne le domaine vérifié par SPF, `header.from=` le domaine affiché : DMARC exige qu'ils correspondent.

## 5.3 · Docker et nftables

1. Un port publié par Docker est une **traduction d'adresse** (DNAT) faite avant le routage.
2. Après la traduction, le paquet n'est plus destiné à l'hôte mais au conteneur : il passe par la chaîne `forward`, pas `input`.
3. `-p 127.0.0.1:8080:80`. Pour voir le chemin d'un paquet : `sudo nft list ruleset | less`, cherchez `DNAT` et la chaîne `DOCKER`.

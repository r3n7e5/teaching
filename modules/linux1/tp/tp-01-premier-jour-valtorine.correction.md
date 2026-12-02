---
title: "TP 1 — Premier jour chez Valtorine · L'essentiel"
sous-titre: "Correction"
version: "1.1"
numerotation: false
---

::: info
Ce document reprend **la démarche et les notions à retenir** du TP1. Il ne donne pas les réponses de l'enquête (comptes, fichiers, adresses, dates) : elles sont propres à votre serveur et changent d'une session à l'autre. Ce qui compte, c'est de savoir les retrouver.
:::

# Phase 1 — État des lieux et enquête

## La méthode

1. **Regarder avant de toucher.** On dresse la fiche d'identité complète avant la moindre correction : corriger tout de suite ce qu'on voit (un port suspect, par exemple) fait oublier le reste et détruit des indices.
2. **Conserver les preuves.** Avant de modifier ou de retirer un fichier : `cp -a` dans un répertoire réservé à root (`/root/preuves`). `-a` garde les droits, le propriétaire et les dates.
3. **Neutraliser, puis enquêter, puis supprimer.** Un compte suspect se **verrouille et expire** (`usermod --lock --expiredate 1`) ; le supprimer effacerait ses fichiers, son historique, et libérerait son UID pour un futur compte.
4. **Un serveur sur lequel un attaquant est entré est compromis**, pas « mal configuré » : tous les secrets qu'il contenait sont à changer, et tout accès laissé (comptes, clés, tâches planifiées, services) est à chercher.

## Où chercher, et avec quoi

| Question | Commandes |
|---|---|
| Système, noyau, nom | `cat /etc/os-release`, `uname -r`, `hostnamectl` |
| Disques, place libre | `lsblk`, `df -h`, `sudo vgs` |
| Réseau | `ip -br address`, `ip route` |
| Services, tâches planifiées | `systemctl list-units --type=service --state=running`, `systemctl list-timers --all`, `/etc/cron.d/` |
| Ports en écoute, et qui écoute | `sudo ss -tlnp` |
| Qui s'est connecté | `last`, `who`, `journalctl -u ssh` |
| Qui peut devenir root | `getent group sudo` **et** `sudo ls /etc/sudoers.d/`, `sudo -l -U <compte>` |
| Fichiers modifiables par tous | `sudo find / -xdev -type f -perm -o+w 2>/dev/null` |
| Fichiers cachés | `ls -la`, `find <dossier> -name '.*'` |
| Fichiers modifiés à une date | `find / -xdev -newermt AAAA-MM-JJ ! -newermt AAAA-MM-JJ` |

## Les notions à retenir

- **Les droits sudo ne viennent pas seulement du groupe `sudo`** : tout fichier de `/etc/sudoers.d/` peut en donner, à n'importe quel compte. C'est l'endroit où un attaquant cache une règle. Un fichier dont le nom contient un point ou finit par `~` y est **ignoré**, sans aucun message.
- **Un fichier lancé par root et modifiable par un autre** (script de cron, unité systemd) est une **escalade de privilèges** : il suffit d'y ajouter une ligne, root l'exécutera à la prochaine échéance. Un script qui n'est lancé que par root se met en `0700`, et ce qu'il produit (une archive de `/etc` contient `/etc/shadow`) ne doit pas être lisible par tous (`umask 077`).
- **Lire un journal, c'est enchaîner des filtres** : isoler les lignes (`grep`), extraire le champ (`awk`), regrouper et compter (`sort | uniq -c | sort -rn`). `awk '{print $(NF-3)}'` compte les champs **depuis la fin** : utile quand la position change selon les lignes (`for root` / `for invalid user admin`).

## Comptes et privilèges

- `adduser` crée le répertoire personnel et demande un mot de passe ; `useradd` ne fait ni l'un ni l'autre sans options.
- Un administrateur qui se connectera par clé a **quand même besoin d'un mot de passe** : `sudo` le lui demande.
- `usermod -aG <groupe> <compte>` : **jamais `-G` sans `-a`**, qui remplace tous les groupes secondaires.
- Les droits d'administration se donnent **à un groupe**, dans **un fichier dédié** de `sudoers.d`, édité avec `visudo -f` : `visudo` vérifie la syntaxe avant d'enregistrer, et une erreur de syntaxe dans un fichier sudoers casse `sudo` pour tout le monde.
- `sudo` est maintenant **`sudo-rs`** sous Ubuntu 26.04 : mêmes commandes, même syntaxe pour l'essentiel, réécrit en Rust contre une famille de failles mémoire. L'ancien reste disponible sous le nom `sudo.ws`.
- **Compte de service** : système (`--system`), sans shell de connexion (`/usr/sbin/nologin`). `su - <compte>` échoue (il faut un shell), `sudo -u <compte> <commande>` fonctionne (pas de shell de connexion).

# Phase 2 — Accès SSH

## Clés plutôt que mots de passe

- La clé protège contre la **force brute**, la réutilisation et le partage de mot de passe, l'hameçonnage : une clé ne se devine pas, et le secret ne quitte jamais le poste.
- Elle ne protège **pas** contre le vol de la clé privée (d'où la **phrase de passe**), un poste compromis, une clé déposée par quelqu'un d'autre dans un `authorized_keys`, ni une clé d'hôte acceptée sans vérification à la première connexion.
- **Une paire par personne et par poste**, jamais partagée. La même clé publique est installée sur chaque serveur.

## Durcir le serveur

- Les fichiers de `/etc/ssh/sshd_config.d/` sont lus **par ordre alphabétique**, et pour chaque option **la première valeur lue l'emporte** : d'où un préfixe bas (`10-`). La configuration réellement appliquée se lit avec `sudo sshd -T`.
- Fermer le mot de passe, c'est fermer **deux méthodes** : `PasswordAuthentication no` **et** `KbdInteractiveAuthentication no` (sous Ubuntu, PAM demanderait le mot de passe par cette seconde porte).
- **Tester avant d'appliquer** (`sudo sshd -t`), puis `reload` : la configuration est relue sans couper le service. Garder une session ouverte et la console VirtualBox pendant les essais.

## Le bastion et `ProxyJump`

- `AllowUsers <compte>@<adresse>` sur `srv` : seules les connexions venant du bastion sont acceptées.
- `ProxyJump` n'est **pas** un double rebond (se connecter à `gw`, puis de `gw` à `srv`). Le poste ouvre une connexion vers `gw`, lui demande de relayer un flux TCP vers `srv:22`, et ouvre **dans ce flux** une seconde session SSH, chiffrée de bout en bout avec `srv`. `gw` ne voit que du chiffré, et la clé privée reste sur le poste.
- Copier sa clé privée sur le bastion, ou activer `ForwardAgent`, donne à quiconque contrôle le bastion le moyen de se connecter ailleurs en votre nom.

```text
# ~/.ssh/config (Windows : %USERPROFILE%\.ssh\config)
Host <nom-court>
    HostName <adresse>
    User <compte>
    ProxyJump <bastion>
```

Sans fichier de configuration : `ssh -J <compte>@<bastion> <compte>@<serveur>`.

## Tunnel et fermeture des accès

- `ssh -L <port-local>:127.0.0.1:<port-distant> <serveur>` : atteindre un service qui n'écoute qu'en local sur le serveur, sans l'exposer au réseau.
- Retirer les accès d'un ancien intervenant, c'est **tous** ses accès : comptes, **clés** dans tous les `authorized_keys` (`find / -xdev -name authorized_keys -exec grep -H <motif> {} \;`), tâches planifiées, services.
- Verrouiller un compte (`--lock`) bloque son mot de passe, **pas ses clés SSH** : c'est l'**expiration** (`--expiredate 1`) qui bloque toute connexion. Vérifier qu'un autre accès administrateur fonctionne **avant** de fermer le compte partagé.

# Phase 3 — systemd

- **Unités des paquets** dans `/usr/lib/systemd/system/` (remplacées aux mises à jour) ; **unités de l'administrateur** dans `/etc/systemd/system/` (prioritaires). Pour modifier une unité fournie : `systemctl edit`.
- **Explorer** : `systemctl status <PID>` retrouve l'unité d'un processus ; `systemctl cat` affiche une unité ; `systemctl list-timers --all` liste les déclenchements.
- **Neutraliser** : `disable --now` arrête **et** retire du démarrage. Un timer relance son service : désactiver le **timer**. Après toute modification d'un fichier d'unité : `systemctl daemon-reload`.
- Un service exposé est d'autant plus dangereux qu'il tourne **en root**, écoute **sur toutes les interfaces** et donne accès à **beaucoup** de fichiers. Sa version saine : un compte de service, `127.0.0.1`, un seul répertoire.
- **Un filtrage par SSH ne protège que SSH** : il manque un pare-feu réseau (TP2).
- **Résilience** : `Restart=on-failure` relance un service qui plante ; au-delà de 5 échecs en 10 secondes (`StartLimitBurst`, `StartLimitIntervalSec`), systemd abandonne.
- **Durcissement** : chaque directive retire une capacité au service (`NoNewPrivileges`, `ProtectSystem=strict`, `ProtectHome`, `PrivateTmp`, `CapabilityBoundingSet=`…). `systemd-analyze security <unité>` donne un score. Une directive de trop peut casser le service : on la teste.

# Phase 4 — Automatiser

- **Script** : `set -euo pipefail` en tête (arrêt à la première erreur, variable non définie, pipeline en échec), une fonction par contrôle, un code de sortie qui résume (`0` tout va bien). Écrire dans un fichier temporaire puis `mv` : le renommage est atomique, personne ne lit jamais un fichier à moitié écrit. Vérifier avec `shellcheck`.
- **Moindre privilège** : le script tourne sous un compte de service, avec seulement les groupes dont il a besoin (`systemd-journal` pour lire le journal). Le script lui-même appartient à root.
- **Timer plutôt que cron** : sortie dans le journal, rattrapage des exécutions manquées (`Persistent=true`), visibilité (`systemctl list-timers`), durcissement systemd. Un service `Type=oneshot` + un timer `OnCalendar=`.
- **Un service qui sort en erreur à chaque alerte** apparaît en échec dans `systemctl --failed` : choisir sciemment (`SuccessExitStatus=`, ou signaler les alertes autrement).
- **Mises à jour de sécurité automatiques** (`unattended-upgrades`) : indispensables, mais un correctif peut redémarrer un service ou introduire une régression, et un nouveau noyau n'est actif qu'après **redémarrage** (`/var/run/reboot-required`). En production : fenêtre de maintenance et validation préalable.

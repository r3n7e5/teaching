---
title: "TP de Noël — Le gardien de Valtorine · Corrigé"
sous-titre: "Corrigé formateur"
version: "1.0"
numerotation: false
---

::: attention
Document formateur : ne pas distribuer. Le corrigé de référence est en **Python** (bibliothèque standard) ; les étudiants choisissent leur langage. Fichiers dans `modules/linux1/tp/solutions/`.
:::

# Les fichiers du corrigé

| Fichier | Rôle | Installé dans |
|---|---|---|
| `audit-valtorine.py` | l'outil (≈ 320 lignes, 7 familles de contrôles) | `/usr/local/sbin/audit-valtorine` |
| `autorise.conf` | ports, empreintes de clés, unités et binaires SUID autorisés | `/etc/audit-valtorine/autorise.conf` |
| `audit-valtorine.service` | passage quotidien, durci | `/etc/systemd/system/` |
| `audit-valtorine.timer` | chaque jour à 6 h, rattrapage au démarrage | `/etc/systemd/system/` |

```bash
sudo install -o root -g root -m 0755 audit-valtorine.py /usr/local/sbin/audit-valtorine
sudo install -d -o root -g root -m 0755 /etc/audit-valtorine
sudo install -o root -g root -m 0644 autorise.conf /etc/audit-valtorine/
ssh-keygen -lf /home/alice/.ssh/authorized_keys     # empreintes à recopier dans autorise.conf
sudo install -m 0644 audit-valtorine.service audit-valtorine.timer /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now audit-valtorine.timer
sudo systemctl start audit-valtorine.service; journalctl -t audit-valtorine -n 20
```

Testé : sur Ubuntu 22.04 (Python 3.10) en lecture seule, et sur de fausses traces semblables à celles du TP1. **À tester sur `srv`** avant de s'en servir de démonstration, en particulier le service durci (voir 2.4).

# Partie 1 — Le mode ponctuel

## Ce que l'outil trouve sur `srv`

**État de départ du TP1** (image fournie, avant toute correction) : la démonstration la plus parlante, à faire sur un snapshot.

| Niveau | Constat | Trace |
|---|---|---|
| CRITIQUE | `/etc/sudoers.d/99-support : « support ALL=(ALL) NOPASSWD: ALL »` | T1 |
| CRITIQUE | `/usr/local/bin/sauvegarde.sh lancé par root (/etc/cron.d/sauvegarde) : … modifiable par tous` | T2 |
| CRITIQUE | clé non autorisée dans `/home/valtorine/.ssh/authorized_keys` et `/root/.ssh/authorized_keys` : `… presta@infogerance-express` | T5 |
| CRITIQUE | connexion réussie de « support » depuis 198.51.100.23, après 312 échec(s) | T4 |
| ALERTE | `198.51.100.23 : 312 échecs`, puis `203.0.113.77` (95), `192.0.2.14` (41), `198.51.100.200` (12) | T4 |
| ALERTE | `/usr/local/bin/sauvegarde.sh modifiable par tous` | T2 |
| ALERTE | authentification par mot de passe active | point de départ |
| ALERTE | port 4444/tcp ouvert sur 0.0.0.0 (python3) | T7 |
| ALERTE | unités installées à la main : `presta-debug.service`, `sync-presta.service`, `sync-presta.timer` | T6, T7 |
| INFO | comptes humains actifs : `valtorine`, `support` | T1 |

**Fin du TP2** (TP1 corrigé) : il ne doit rester que des INFO, si `autorise.conf` contient la clé d'`alice`, les unités du TP1 (`pme-status`, `controle`) et les ports légitimes.

**Ce qu'il ne trouve pas**, à discuter avec les étudiants :

- **T3**, les notes lisibles par tous, et l'archive `/var/backups/etc-2026-10-20.tar.gz` lisible par tous, qui contient `/etc/shadow`. Le contrôle porte sur les fichiers *modifiables* par tous, pas *lisibles*. Extension : chercher les archives et sauvegardes lisibles par tous dans `/var/backups`, `/opt`, `/srv`.
- **Ce que fait `sync-presta.sh`** (envoyer `/etc/shadow`) : l'outil signale l'unité installée à la main, pas son contenu. Juger qu'un script est malveillant demande un humain, ou une comparaison avec un état de référence connu (intégrité : AIDE).

## Réponses attendues

- **Code de sortie (1.1)** : l'écran n'est lu que par un humain présent. Le timer, une supervision (Nagios, Zabbix), un autre script (`if ! audit-valtorine; then …`) ne lisent que le code. C'est la convention de tous les outils de supervision.
- **Empreinte (1.2)** : le **commentaire** est du texte libre, ajouté à la main : un attaquant écrit `alice@pme` sur sa propre clé. La **clé entière** convient mais est longue et peu lisible. L'**empreinte** est un condensé de la clé : impossible d'en fabriquer une autre clé qui donne la même. C'est la bonne réponse.
- **Fausses alertes (1.3)** : port 68/udp (client DHCP), unités légitimes du TP1, `snap`. Bonne méthode : une **liste autorisée explicite** et précise dans la configuration. Mauvaise méthode : exclure tout un répertoire (`/var`, `/etc/systemd/system`), qui cacherait aussi les vraies traces.

## Pièges fréquents

- **Noms en dur** venant du TP1 (`grep presta`, `99-support`) : refuser, ça ne trouve que ce qu'on connaît déjà.
- **Outil lancé sans root** : `/etc/shadow` et `sudoers.d` sont illisibles, et beaucoup de contrôles disent « rien trouvé » au lieu de « je n'ai pas pu regarder ». L'outil doit refuser de tourner, ou le signaler.
- **Un contrôle qui plante fait tout planter** : en bash avec `set -e`, une commande qui échoue arrête tout le script. Chaque contrôle doit être isolé (fonction et `|| true` maîtrisés, `try` en Python).
- `grep NOPASSWD` qui compte les lignes de **commentaire** de `/etc/sudoers`.
- `find /` sans `-xdev` : parcourt `/proc` et `/sys`, très lent et plein d'erreurs. Sans filtrer `/tmp`, `/var/tmp` et `/dev/shm`, beaucoup de bruit.
- Lignes de cron qui commencent par une variable (`SHELL=/bin/sh`), préfixes de `ExecStart=` (`-`, `@`, `+`), journaux compressés (`auth.log.2.gz`) oubliés.
- **Connexion réussie après échecs** : une seule faute de frappe suivie d'une connexion n'est pas une attaque. Le corrigé exige plus de 10 échecs depuis l'adresse (sinon le formateur qui tape `suport` déclenche une alerte critique).

# Partie 2 — Le gardien quotidien

## Le service et le timer

```ini
# /etc/systemd/system/audit-valtorine.timer
[Timer]
OnCalendar=*-*-* 06:00:00
Persistent=true                 # rattrape un passage manqué (machine éteinte à 6 h)
RandomizedDelaySec=10min        # évite que tous les serveurs lancent l'audit à la même seconde
```

Le service complet est dans `solutions/audit-valtorine.service`. Points clés : `Type=oneshot`, `ExecStart=/usr/local/sbin/audit-valtorine --rapport`, `SuccessExitStatus=1 2`.

## Réponses attendues

- **`/usr/local/sbin` (2.1)** : emplacement standard des programmes d'administration installés à la main, appartenant à root. Un programme lancé par root et modifiable par `alice` donne root à `alice` : c'est exactement la trace T2 du TP1 (`sauvegarde.sh`).
- **Nouveautés (2.2)** : la **fatigue d'alerte**. Un rapport identique chaque matin n'est plus lu au bout d'une semaine, et la vraie nouveauté passe inaperçue. On ne signale que ce qui change ; le rapport complet reste disponible.
- **Code 2 et `failed` (2.3)** : deux réponses acceptables si elles sont justifiées. Sans `SuccessExitStatus`, le service apparaît dans `systemctl --failed` dès qu'il trouve quelque chose : visible par la supervision, mais on ne distingue plus « l'outil a trouvé un problème » de « l'outil est cassé ». Le corrigé choisit `SuccessExitStatus=1 2` (seul le code 3 est un échec) et alerte par le journal.
- **`ProtectHome=yes` (2.4)** : `/home` devient vide pour le service. Le contrôle des `authorized_keys` ne voit plus rien **et ne dit rien** : il ne trouve aucune clé, donc aucune clé suspecte. Option plus fine : `ProtectHome=read-only`.
- **`PrivateNetwork=yes`** : même piège, plus vicieux. Le service a son propre espace réseau, vide : `ss` ne voit plus aucun port ouvert, le contrôle des ports devient muet. C'est la leçon de cette partie : **un durcissement qui rend un contrôle aveugle est pire que pas de durcissement**, parce qu'il donne une fausse assurance. Il faut retester les anomalies de 1.3 après chaque directive ajoutée.
- **Score `systemd-analyze security`** : de l'ordre de 9,6 (`UNSAFE`) sans durcissement ; nettement plus bas avec le service du corrigé. Valeurs exactes à relever sur `srv`.

## Pièges fréquents

- Oubli de `daemon-reload`, ou du `enable` du **timer** (et non du service).
- `ReadWritePaths=` vers un répertoire qui n'existe pas : le service ne démarre pas. `StateDirectory=audit-valtorine` le crée.
- `CapabilityBoundingSet=` trop strict : `/etc/shadow` devient illisible même en root (il faut `CAP_DAC_READ_SEARCH` ou `CAP_DAC_OVERRIDE`), `ss -p` ne montre plus les processus (`CAP_SYS_PTRACE`).
- Rapports qui s'accumulent sans fin (pas de rotation).

# Repères pour apprécier le travail

| Critère | Attendu |
|---|---|
| Contrôles | au moins 12, toutes les catégories, aucun nom en dur, chacun expliqué dans le journal |
| Tests | anomalies créées et toutes détectées ; fausses alertes traitées par la configuration |
| Code | lisible, contrôles isolés, refus de tourner sans root, codes de sortie respectés (`shellcheck` sans avertissement en bash) |
| Service | timer actif, rapport du jour, nouveautés dans le journal |
| Durcissement | score relevé avant et après, contrôles retestés après durcissement |
| Compréhension | savoir réécrire à la main, sans IA, deux contrôles choisis par le formateur |

# Historique des versions

| Version | Date | Modifications |
|--------|----------|--------------------------------------------------------------|
| 1.0 | 30/11/2026 | Première version. |

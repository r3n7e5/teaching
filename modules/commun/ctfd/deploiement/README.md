# Déployer CTFd pour les TP de reverse

> Document formateur. Ce dossier ne contient aucune réponse, mais il sert à déployer la plateforme qui les reçoit : ne pas le distribuer.

Un playbook Ansible installe CTFd sur un serveur Ubuntu, et un script importe les épreuves produites par le générateur du CTF (`modules/reverse1/ctf/generer.py`).

```
deploiement/
  deployer.yml                 le playbook
  inventaire.ini.exemple       le serveur cible           → inventaire.ini
  group_vars/ctfd/vars.yml     les réglages (domaine, mode HTTPS, version)
  group_vars/ctfd/vault.yml.exemple   les secrets         → vault.yml, chiffré
  templates/                   docker-compose, Caddy, script de sauvegarde
  importer-epreuves.py         l'import des épreuves (API de CTFd)
```

## Ce qui est installé

| Service | Rôle | Joignable de l'extérieur |
|---|---|---|
| **Caddy** | frontal web et HTTPS (certificat automatique) | oui : ports 80 et 443 |
| **CTFd** 3.8.9 | la plateforme | non, derrière Caddy |
| **MariaDB** 10.11 | la base | non |
| **Redis** | le cache | non |

Plus : Docker, le pare-feu `ufw` (SSH, 80 et 443 seulement), et une **sauvegarde quotidienne** (base et fichiers déposés) dans `/opt/ctfd/sauvegardes`, gardée 14 jours.

## Prérequis

- **Un serveur** Ubuntu Server 24.04 ou plus récent : VM de l'école ou VPS, 2 Go de mémoire, 20 Go de disque. Un compte qui peut passer root avec `sudo`, et l'accès SSH par clé.
- **Un nom** pour la plateforme. Il doit être public si l'on veut un vrai certificat (mode `public`).
- **Sur le poste du formateur** : Ansible, et la collection `community.general` :

  ```bash
  ansible-galaxy collection install community.general
  ```

## 1. Préparer

```bash
cd modules/commun/ctfd/deploiement
cp inventaire.ini.exemple inventaire.ini                       # le serveur
cp group_vars/ctfd/vault.yml.exemple group_vars/ctfd/vault.yml
openssl rand -hex 32                                           # une fois par secret, à coller dans vault.yml
ansible-vault encrypt group_vars/ctfd/vault.yml
```

Dans `group_vars/ctfd/vars.yml`, renseigner `ctfd_domaine` et choisir le mode HTTPS :

| `ctfd_tls` | Quand | Certificat |
|---|---|---|
| `public` | serveur joignable depuis Internet, nom de domaine public | Let's Encrypt, reconnu partout |
| `interne` | réseau de l'école, pas d'accès depuis Internet | autorité propre à Caddy : avertissement du navigateur la première fois |
| `aucun` | salle isolée, jamais sur Internet | aucun, HTTP seul |

`inventaire.ini` et `vault.yml` sont propres à votre installation : **ne pas les commiter**, même chiffré pour le second.

## 2. Déployer

```bash
ansible-playbook deployer.yml --ask-vault-pass
```

Le playbook se rejoue sans risque : il ne relance les services que si la configuration a changé.

## 3. Configurer CTFd (une fois, dans le navigateur)

Ouvrir `https://<domaine>/setup`, puis :

- **Mode** : *Users* (chacun pour soi), ou *Teams* pour un travail en binôme.
- **Compte administrateur** : le vôtre, avec un mot de passe fort.
- **Visibilité** : défis *Private*, visibles des seuls inscrits ; inscription *Public* le jour de la séance, puis à refermer.
- **Classement** : le masquer (*Score Visibility* : *Hidden* ou *Admins only*), pour suivre la progression sans mettre en concurrence.
- **Jeton d'API** : Paramètres du compte › *Access Tokens* › *Generate*. Il sert à l'étape suivante.

## 4. Importer les épreuves

Le générateur du CTF produit `ctfd.csv`. Le script le lit et crée les épreuves, les drapeaux et les indices payants. Il **chaîne** les étapes d'une épreuve : chacune reste **invisible** tant que la précédente n'est pas résolue, et les étudiants ne peuvent pas compter les étapes.

```bash
python modules/reverse1/ctf/generer.py modules/reverse1/ctf/ctf-2026.toml
export CTFD_JETON=...          # le jeton de l'étape 3 ; PowerShell : $env:CTFD_JETON = "..."
python modules/commun/ctfd/deploiement/importer-epreuves.py https://<domaine> \
       dist/modules/reverse1/ctf/2026/formateur/ctfd.csv --categorie Meridian
```

- `--categorie Meridian` n'importe que Meridian : on ouvre Osterval plus tard, avec `--categorie Osterval`.
- `--remplacer` supprime et recrée les épreuves déjà présentes, par exemple après avoir régénéré les binaires.
- `--certificat-interne` est à ajouter en mode `ctfd_tls: interne`.

Le script se rejoue sans risque : une épreuve déjà présente est laissée telle quelle.

## Après la session

- **Données personnelles** : les comptes étudiants (pseudo, adresse) sont sous votre responsabilité. Demander un pseudo plutôt que le nom complet, et **effacer** les comptes en fin de session : *Admin › Config › Reset*, en gardant ou non les épreuves.
- **Sauvegardes** : `/opt/ctfd/sauvegardes`. Pour restaurer la base :

  ```bash
  gunzip -c ctfd-AAAA-MM-JJ.sql.gz | docker compose exec -T db sh -c 'mariadb -uroot -p"$MARIADB_ROOT_PASSWORD" ctfd'
  ```

- **Changer de version de CTFd** : modifier `ctfd_version`, faire une sauvegarde, puis rejouer le playbook.

## Ce qui a été testé

- **Le script d'import**, contre un vrai CTFd 3.8.9 : création des 10 épreuves de 2026 avec leurs indices ; second import sans doublon ; un étudiant ne voit que la première étape de chaque épreuve ; un mauvais drapeau est refusé ; le bon est accepté, même en majuscules, et fait apparaître l'étape suivante.
- **Le playbook** : vérification de syntaxe, et rendu des gabarits dans les trois modes HTTPS. Les trois configurations de Caddy sont validées par Caddy lui-même.
- **Pas encore testé** : un déploiement complet sur un vrai serveur. À faire une fois avant la première séance, sur la VM ou le VPS retenus.

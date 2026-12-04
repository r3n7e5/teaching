---
title: "TP 0 — Démonstration de la charte"
sous-titre: "Travaux pratiques"
module: "Exemple de module"
client: "ESIEA"
client-logo: "logo/Logo_ESIEA_2020.png"
client-logo-sans-cadre: true
annee: "2026-2027"
---

<!-- Document de référence : montre tous les blocs disponibles. Rendu :
     python scripts/_build/build.py scripts/_build/exemple/exemple-tp.md -->

::: objectifs
- Installer et configurer un serveur Ubuntu dans VirtualBox
- Se connecter à distance en `ssh`
- Gérer les comptes utilisateurs et les groupes
:::

::: prerequis
Commandes de base (`ls`, `cp`, `mv`), droits *user / group / other*, édition de fichiers avec `vim`.
:::

# Installation du serveur

Téléchargez Ubuntu Server 24.04 LTS et créez une VM avec la configuration suivante :

| Ressource | Valeur |
|---|---|
| Disque | 20 Go |
| Mémoire | 2 Go |
| Processeurs | 1 |
| Utilisateur | `alice` |

::: astuce
Faites un **snapshot** de la VM éteinte une fois l'installation terminée (*Machine › Tools › Snapshots*) : vous pourrez y revenir en cas de fausse manipulation.
:::

::: attention
N'oubliez pas de cocher **Install OpenSSH server** pendant l'installation (touche <kbd>Espace</kbd>).
:::

# Prise en main [20 min]{.points}

## Adresse IP et connexion

Affichez la configuration réseau du serveur :

```bash
ip -brief address show
# installer le paquet si la commande est absente
sudo apt install iproute2
```

Sortie attendue :

```{.console}
lo               UNKNOWN        127.0.0.1/8 ::1/128
enp0s3           UP             192.168.56.10/24 fe80::a00:27ff:fe4e:66a1/64
```

Quelle est la ligne de commande qui permet de se connecter au serveur depuis votre machine ?

::: {.reponse lignes=2}
:::

## Utilisateurs et groupes [3 pts]{.points}

- [ ] Créez un second utilisateur `bob`
- [ ] Ajoutez-le au groupe `sudo`
- [ ] Vérifiez avec `getent group sudo`

Exécutez la commande `getent group sudo` et expliquez son résultat :

::: {.reponse lignes=4}
:::

Complétez le tableau (bloc `grille` : cases hautes, à remplir à la main) :

::: grille
| Fichier | Contenu | Lisible par |
|---|---|---|
| `/etc/passwd` | | |
| `/etc/shadow` | | |
:::

::: info
Les comptes sont listés dans `/etc/passwd`, les empreintes des mots de passe dans `/etc/shadow` (lisible par root uniquement).
:::

::: solution
```bash
sudo adduser bob
sudo usermod -aG sudo bob
```
:::

# Pour aller plus loin

Un petit script Python, pour la coloration syntaxique :

```python
import subprocess

def utilisateurs_sudo() -> list[str]:
    """Renvoie la liste des membres du groupe sudo."""
    ligne = subprocess.run(["getent", "group", "sudo"], capture_output=True, text=True).stdout
    return ligne.strip().split(":")[-1].split(",")  # « sudo:x:27:alice,bob »
```

> « Lisez toujours la page de manuel avant de demander ! » — `man man`

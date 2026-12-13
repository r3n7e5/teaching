# Mini CTF de rétro-ingénierie

> Document formateur. Le fichier `ctf-AAAA.toml` contient les réponses de l'année : ne pas distribuer ce dossier.

Les TP du module prennent la forme d'un petit CTF : chaque étape résolue fait afficher un **drapeau**, déposé sur la plateforme (CTFd, voir [`modules/commun/ctfd/`](../../commun/ctfd/README.md)). Le formateur voit en direct où en est chacun, étape par étape.

## Principe

Le source des épreuves **ne contient aucune réponse**. Un fichier de configuration par année fixe l'univers et les réponses ; un générateur en déduit les constantes et les drapeaux, compile, vérifie et écrit le corrigé.

```
ctf/
  ctf-2026.toml         univers, réponses, indices, variantes à compiler        (une copie par année)
  generer.py            calcule les constantes, compile, VÉRIFIE, écrit le corrigé de l'année
  gen_osterval.py       la partie Osterval du générateur
  meridian/meridian.c   l'épreuve Meridian (l'ancien EZ) : aucune réponse dans le source
  osterval/osterval.c   l'épreuve Osterval (l'ancien KEYGENME) : idem
```

```bash
python modules/reverse1/ctf/generer.py modules/reverse1/ctf/ctf-2026.toml
```

Sortie dans `dist/modules/reverse1/ctf/2026/` (non versionné, reproductible) :

| Dossier | Contenu | Pour qui |
|---|---|---|
| `binaires/` | `meridian.exe`, `osterval.exe` et leurs variantes `-O2` | **les étudiants** : rien d'autre ne leur est donné |
| `formateur/reponses-meridian.md`, `reponses-osterval.md` | réponses et drapeaux de l'année, comment les trouver, indices | le formateur |
| `formateur/ctfd.csv` | une épreuve par étape, pour les deux programmes | à importer dans CTFd |
| `formateur/<épreuve>/secrets.h` | les constantes compilées | le formateur |

Chaque épreuve n'a **qu'un seul nom**, `programme` dans le `.toml` : celui des binaires, de la catégorie CTFd et du TP.

## Un drapeau par étape

- Le drapeau d'une étape est l'empreinte **SHA-256** de `sel:numéro:réponse` : 64 chiffres hexadécimaux, tous au même format, sans variantes d'écriture à prévoir dans CTFd.
- Le programme l'**affiche dès que l'étape est franchie**. Un étudiant arrêté à la cinquième a déjà déposé quatre drapeaux : la progression intermédiaire est visible.
- Le drapeau est rangé **chiffré** dans le binaire et déchiffré avec la réponse saisie. Forcer un saut au débogueur affiche un drapeau faux, que la plateforme refuse.
- Le `sel` du `.toml` entre dans le calcul : le changer chaque année suffit à changer tous les drapeaux, même si une réponse est reprise.

## Le nombre d'étapes n'est pas annoncé

Le découvrir fait partie du défi : il se lit dans `main`. Rien ne doit le donner à la place du binaire.

- Le **programme** n'affiche ni compteur ni consigne : il se comporte comme le système attaqué.
- Le **sujet** ne numérote pas les étapes et propose un journal de bord plus long que nécessaire.
- Dans **CTFd**, les épreuves portent un nom sans numéro. Les chaîner par prérequis et masquer celles qui sont verrouillées : la suivante n'apparaît qu'une fois la précédente résolue. À vérifier sur la version installée.

## Le scénario

Un casino, et la prise de contrôle à distance de son centre de sécurité. Le programme est le client de connexion : chaque étape franchie donne la main sur un système de plus (vidéosurveillance, contrôle d'accès, salle des coffres, alarmes). Pas de narration ni de phrase d'ambiance : seulement ce qu'afficherait le système.

## Vérification automatique

Le générateur vérifie chaque binaire avant de rendre la main, et s'arrête au premier défaut :

- les six bonnes réponses affichent les six drapeaux et le message de victoire ;
- une mauvaise réponse au verrou *n* affiche les drapeaux des verrous précédents et aucun des suivants ;
- aucun drapeau n'est lisible en clair dans le fichier.

## Changer d'année

1. Copier `ctf-2026.toml` en `ctf-2027.toml`.
2. Changer `annee`, `dossier`, `sel` ; pour Meridian, les `reponse` et le `rang` de la dernière étape ; pour Osterval, `compte_depart` et les `cles`. Le reste est calculé.
3. Relancer le générateur, distribuer le nouveau dossier `binaires/`, importer le nouveau `ctfd.csv`.

Les réponses et les drapeaux de l'année précédente ne fonctionnent plus.

## Changer d'univers

Tous les textes affichés par le programme sont dans la section `[univers]` et dans les `invite` / `succes` de chaque verrou ; le nom des binaires est `programme`. Deux règles :

- **Univers original.** S'inspirer d'un *genre* (film de casse, enquête, science-fiction…), jamais d'une œuvre : pas de nom, de personnage, de lieu ni de réplique d'un film ou d'un jeu existant. Le matériel est distribué, les droits d'auteur et les marques s'appliquent.
- **Textes en ASCII**, sans accents : la console Windows les afficherait mal. Le générateur refuse les autres caractères.

Le sujet du TP (`tp/tp-01-meridian.md`), son corrigé et une diapo du cours portent le nom du programme : les renommer si `programme` change.

## Meridian : les six étapes

| Étape | Mécanisme | Geste travaillé | Mode |
|---|---|---|---|
| 0 | chaîne en clair, `strncmp` | chaînes, références croisées | statique |
| 1 | entier comparé après `atoi` | lire une constante | statique |
| 2 | `xor` avec une constante, saisie en hexadécimal | inverser un calcul | statique |
| 3 | `srand` puis `rand` | point d'arrêt, lecture d'`eax` | **dynamique** |
| 4 | table de 256 octets permutée par la saisie | comprendre une boucle, lire des données | statique et dynamique |
| 5 | suite de Fibonacci | reconnaître un algorithme | statique ou dynamique |

La graine du verrou 3 est la valeur trouvée au verrou 2 : celui qui note ses résultats la reconnaît.

Les mécanismes sont ceux de l'ancien `EZ` (`_old/EZ.cpp`), à deux différences près : la comparaison du verrou 4 porte sur toute la table, pour qu'une seule phrase de passe soit acceptée, et chaque verrou affiche son drapeau.

## Osterval : des contraintes à découvrir

`osterval.exe <technicien> <licence>` : l'outil de maintenance du fabricant des coffres du casino, suite logique de Meridian. Le programme vérifie des contraintes l'une après l'autre et affiche une empreinte à chacune ; il ne dit jamais laquelle a échoué.

| Palier | Contrainte | Geste travaillé |
|---|---|---|
| 1 | forme du compte (`MT-NNNNNN`) et de la licence (42 chiffres hexadécimaux) | lire des tests en série |
| 2 | la licence, décodée puis démêlée par cinq `xor` qui n'en font qu'un, commence par une valeur magique | simplifier un calcul, construire une entrée |
| 3 | ses 20 premiers octets sont le SHA-1 du compte | reconnaître un algorithme à ses constantes |
| caché | donc le SHA-1 du compte commence par la valeur magique | **déduire** une contrainte écrite nulle part, puis force brute |
| 4 | son dernier octet est une somme de contrôle du compte | lire une petite fonction |

- **Rien à saisir comme réponse dans le `.toml`** : le générateur choisit le compte (le premier convenable à partir de `compte_depart`), en déduit la valeur magique et la licence. Pour changer d'année : changer `compte_depart`, les `cles` et le `sel`.
- **Solution unique, vérifiée** : le générateur calcule le SHA-1 du million de comptes possibles et s'assure qu'un seul commence par la valeur magique. Les empreintes sont donc fixes.
- **Le code de recherche n'est pas l'enjeu** : les étudiants peuvent l'écrire avec une IA, le sujet le dit. Le suivi porte sur les paliers ; l'écart entre le palier 2 et le palier 3 mesure la déduction.
- Mécanismes repris de l'ancien `KEYGENME`, où la contrainte cachée laissait de très nombreux noms possibles et aucune réponse unique. La forme du compte est maintenant imposée, la valeur magique fait trois octets, et la somme de contrôle a son propre octet.

## Variantes de compilation

Un même source, plusieurs binaires : l'étudiant retrouve la même logique sous des formes différentes, pour ne pas s'habituer à un seul compilateur. Les variantes sont déclarées dans le `.toml` (`[[variante]]`, avec un `suffixe` ajouté au nom du programme).

| Variante | État |
|---|---|
| GCC (MinGW) 32 bits, `-O0` | faite : `meridian.exe`, `osterval.exe` |
| GCC (MinGW) 32 bits, `-O2` | faite : `meridian-O2.exe`, `osterval-O2.exe` |
| Visual Studio 32 bits, 64 bits, ELF Linux | **à ajouter** quand les compilateurs seront disponibles |

Le verrou 3 dépend de la bibliothèque C : le générateur reproduit le `rand` de `msvcrt` (MinGW et anciens Visual Studio). Avec un autre environnement d'exécution, la vérification automatique échouera et signalera qu'il faut adapter `rand_msvcrt`.

## À faire

- `CIPHERME` : à passer au même mécanisme (réponses dans le `.toml`, un drapeau par étape).
- L'import dans CTFd : fait par `modules/commun/ctfd/deploiement/importer-epreuves.py` (API, testé sur CTFd 3.8.9, chaînage et masquage des étapes compris).
- Drapeaux propres à chaque étudiant, si le CTF devient noté : un sel par étudiant, donc un binaire par étudiant.

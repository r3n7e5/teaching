# Assembleur x86 — Lire le code que produit le compilateur

**Client :** ESIEA · **Année :** 2026-2027
**Public :** à confirmer (hypothèse : même promotion que le module de rétro-ingénierie, `reverse1`).
**Volume :** à confirmer. Proposition ci-dessous : 1 cours de 1h30 + 2 TP, soit 4 créneaux de 1h30.
**Suite :** `reverse1` (rétro-ingénierie avec IDA), dont ce module est le prérequis.

## But du module

**Savoir lire l'assembleur x86** pour aborder la rétro-ingénierie : devant un listing produit par un désassembleur, retrouver le C qui a été compilé. On n'apprend pas à *écrire* de l'assembleur.

## Objectifs

- situer l'assembleur dans la chaîne de compilation et lire la syntaxe Intel ;
- connaître les registres x86 32 bits, les tailles de données et le *little-endian* ;
- reconnaître les instructions courantes (`mov`, `lea`, arithmétique, logique, décalages) et leur équivalent en C ;
- retrouver les `if` et les boucles derrière `cmp` et les sauts conditionnels, en distinguant signé et non signé ;
- comprendre la pile : *frame*, prologue et épilogue, arguments, variables locales, conventions d'appel ;
- appliquer une méthode pour réécrire une fonction en C, et savoir fabriquer ses propres exemples avec `gcc -S`.

## Prérequis

Les bases du langage C : types, pointeurs, tableaux, chaînes, fonctions. **Le TP1 les révise**, en mettant chaque notion en face de sa forme assembleur.

## Choix pédagogiques

- **Le C à côté de l'assembleur, partout** : chaque diapo et chaque exercice du TP1 donnent l'équivalent C.
- **x86 32 bits, syntaxe Intel** : le plus simple à lire (arguments sur la pile), et celui des exercices de `reverse1`. Le 64 bits est présenté en fin de cours et en bonus du TP2.
- **Code non optimisé** (`-O0`, `/Od`) : la traduction du C est presque ligne à ligne. L'effet de l'optimisation est montré au TP2.
- **Pile dessinée adresses basses en haut**, partout (slides, animations, TP) : c'est une pile, elle monte quand on empile, et c'est l'affichage d'IDA, x64dbg et gdb. On dit « elle grandit vers les adresses basses », jamais « vers le bas ».
- **Listings réels** : sorties de `gcc -m32 -O0` pour le cours et le TP1, listings IDA de programmes Visual Studio pour le TP2, comme dans `reverse1`.

## Plan des séances (proposition)

| Créneau | Contenu | Document |
|---|---|---|
| C1 | Cours, chapitres 1 à 4 : pourquoi l'assembleur, registres et mémoire, instructions, conditions et boucles (1h30) | [`slides/01-lire-assembleur-x86.md`](slides/01-lire-assembleur-x86.md) |
| C2 | Cours, chapitres 5 et 6 : pile et fonctions, animation de la pile, lire un listing (1 h) ; puis début du TP1 | idem, et [`slides/02-animations.md`](slides/02-animations.md) |
| C2-C4 | **TP1 Du C à l'assembleur** : révisions de C, chaque notion face à sa forme assembleur (3 h) | [`tp/tp-01-du-c-a-l-assembleur.md`](tp/tp-01-du-c-a-l-assembleur.md) |
| C5 | **TP2 Lire une fonction** : factorielle récursive, boucle sur un tableau, `gcc -S` ; bonus 64 bits | [`tp/tp-02-lire-une-fonction.md`](tp/tp-02-lire-une-fonction.md) |

**Correction du TP1 à projeter** (deck formateur, exclu de l'archive étudiant) : [`slides/tp-01-du-c-a-l-assembleur.solution.md`](slides/tp-01-du-c-a-l-assembleur.solution.md). Une ou plusieurs diapos par exercice, du 1 au 9, et l'antisèche en conclusion. Les étudiants reçoivent les slides **avec** le TP : ne pas mettre dans le cours ce que le TP demande de trouver.

**Variante pour un grand groupe (60 étudiants) : le TP1 en deux séances de 1h30.** Chaque séance compte 55 min d'exercices, 25 min de correction projetée et 10 min de questions. Les questions non essentielles passent dans une partie « Si vous avez fini », non corrigée en séance.

| Séance | Sujet | Correction à projeter | Exercices |
|---|---|---|---|
| A · les données | [`tp/tp-01a-les-donnees.md`](tp/tp-01a-les-donnees.md) | [`slides/tp-01a-les-donnees.solution.md`](slides/tp-01a-les-donnees.solution.md) (11 diapos) | 1 à 4 : types, signés, mémoire, pointeurs |
| B · les instructions | [`tp/tp-01b-les-instructions.md`](tp/tp-01b-les-instructions.md) | [`slides/tp-01b-les-instructions.solution.md`](slides/tp-01b-les-instructions.solution.md) (13 diapos + 3 « si vous avez fini ») | 5 à 9 : chaînes, calculs, conditions, pile, synthèse |

Archives : `archive.py asm_x86 --slides 01 --tp 1a`, puis `--tp 1b`. Les corrigés écrits (`.solution.md`) donnent la conduite de séance pour 60 et les réponses de « Si vous avez fini ». La version en un seul TP (`tp-01-…`) reste disponible pour les petits groupes.

**Animations**, à projeter à la demande pendant le cours (deck séparé, une diapo par étape) : [`slides/02-animations.md`](slides/02-animations.md).

| Animation | Contenu | Quand |
|---|---|---|
| Un appel de fonction, pas à pas | `inc(10)` : la pile, la frame, l'argument, l'adresse de retour (13 étapes) | chapitre 5, à la place des diapos « Un appel complet » et « Dans la fonction inc » |
| Le cycle du processeur | lire, décoder, exécuter, sur quatre instructions dont un saut (12 étapes) | chapitre 1, après « Des octets et des instructions » |

Le deck et la **page interactive** `dist/modules/asm_x86/slides/animations-interactives.html` (autonome : boutons, clavier, lecture automatique ; à donner aux étudiants) sont **générés** par [`slides/outils/animations.py`](slides/outils/animations.py) : modifier le script, pas le deck. `archive.py` n'embarque pas la page interactive : la joindre à la main.

Variante : donner les parties « En C » des exercices 1 à 5 du TP1 en travail autonome **avant** le cours (révisions), puis reprendre les parties « En assembleur » après.

## Matériel

- Les deux sujets existent en **PDF** (à imprimer) et en **Word à remplir** (`docx: true` dans leur en-tête) : l'étudiant tape ses réponses dans les cadres, indique son nom en tête et rend le fichier. L'archive étudiant ne contient que le Word, l'archive formateur les deux.
- TP1 : se fait à l'écran dans le Word, ou sur papier avec le PDF. Compter 3 h (2h40 d'exercices).
- TP2 : compter 1h45 pour les exercices 1 à 4, plus 30 min pour le bonus 64 bits. Sur un seul créneau de 1h30, finir l'exercice 4 (`gcc -S`) à la maison.
- **TP bonus « L'IA s'est trompée »** ([`tp/tp-bonus-l-ia-s-est-trompee.md`](tp/tp-bonus-l-ia-s-est-trompee.md)), pour les plus rapides, pendant le TP1 ou le TP2 : douze listings et autant d'explications rédigées comme par une IA, dont une seule est juste ; il faut trouver l'erreur et la prouver par une instruction. 1h30 à 2 h. Archive : `archive.py asm_x86 --tp bonus`.
- **Mémo « C ↔ assembleur »** ([`tp/tp-02-lire-une-fonction.memo.md`](tp/tp-02-lire-une-fonction.memo.md)) : `archive.py` le joint au TP2, jamais au TP1, dont il donne des réponses.
- TP2 : les listings de [`assets/tp-02/`](assets/tp-02/), embarqués par `archive.py` dans `tp/fichiers/tp-02/` ; pour l'exercice 4, Compiler Explorer (`godbolt.org`, accès Internet) ou une machine Linux avec `gcc` (`gcc-multilib` pour compiler un programme complet en 32 bits).

```bash
python scripts/_build/slides.py modules/asm_x86/slides/01-lire-assembleur-x86.md
python modules/asm_x86/slides/outils/animations.py                      # régénère 02-animations.md et la page interactive
python scripts/_build/slides.py modules/asm_x86/slides/02-animations.md --html
python scripts/_build/build.py modules/asm_x86/tp/*.md
python scripts/_build/archive.py asm_x86 --slides 01 --tp 1 2
```

## Changements par rapport à 2025

- **Slides** : 35 diapos historiques → un cours de 1h30 centré sur la lecture. L'histoire (Boole, transistor, loi de Moore, portes logiques, générations de processeurs) est réduite à une frise ; ajout de la chaîne de compilation, des tailles de données et du *little-endian*, des modes d'adressage, des sauts conditionnels signés et non signés, des formes compilées de `if` et `while`, du 64 bits et d'une méthode de lecture.
- **TP1** : le questionnaire devient un parcours « En C » / « En assembleur » ; ajout des entiers signés, des pointeurs, des boucles et d'une synthèse (deux fonctions à réécrire en C).
- **TP2** : factorielle guidée pas à pas ; `TP3.asm` (boucle, tableau, canari) et `TP4.asm` (64 bits), qui n'avaient pas de sujet, y sont intégrés.
- Les erreurs relevées dans l'ancien matériel sont listées dans les « Notes pour le formateur » des corrigés.

## À confirmer

- le public et le volume horaire exacts, et la place du TP1 (avant ou après le cours) ;
- l'accès à Internet (Compiler Explorer) ou à une machine Linux pendant le TP2 ;
- l'opportunité d'une évaluation : l'ancien matériel n'en contenait pas.

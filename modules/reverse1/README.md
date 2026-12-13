# Rétro-ingénierie — Comprendre un programme sans son code source

**Client :** ESIEA · **Année :** 2026-2027
**Public :** à confirmer (même promotion que le module `asm_x86`, qui en est le prérequis).
**Volume :** deux jours, dont environ 70 % de TP. Dates à fixer (en 2025-2026 : 10 décembre et 16 janvier).

## But du module

**Découvrir et pratiquer la rétro-ingénierie** de programmes Windows 32 bits : appliquer une méthode d'analyse (statique, puis dynamique), prendre en main IDA, reconnaître des algorithmes connus dans du code compilé et rendre compte de sa démarche.

## Prérequis

Le module [`asm_x86`](../asm_x86/README.md) : lire un listing x86 32 bits en syntaxe Intel, la pile et la frame, les conventions d'appel.

## État de la migration

| Élément | État |
|---|---|
| Slides du cours | **converties** : [`slides/01-methodologie-reverse.md`](slides/01-methodologie-reverse.md) (40 diapos, 1h à 1h15) |
| TP1 Meridian (l'ancien `EZ`) | **refait** en mini CTF : sujet [`tp/tp-01-meridian.md`](tp/tp-01-meridian.md) et corrigé, binaires et réponses de l'année produits par [`ctf/generer.py`](ctf/README.md) |
| TP2 Osterval (l'ancien `KEYGENME`) | **refait** sur le même générateur : sujet [`tp/tp-02-osterval.md`](tp/tp-02-osterval.md) et corrigé. Des contraintes à découvrir une à une, dont une écrite nulle part |
| `CIPHERME` | **à faire** : à passer au même mécanisme. Seule la source (`_old/cipherme.pb`) et des notes existent |
| `HACHOIR`, `AVME`, `AVME2`, `BOMBE` | non donnés ces dernières années ; sources dans `_old/` |

## Variante pour un grand groupe (60) : exo2.exe et EZ.exe, en trois séances

Pour une promotion nombreuse, sur des binaires connus du formateur : `exo2.exe` (la factorielle du TP2 d'assembleur, compilée avec Visual Studio 2012) et l'`EZ.exe` d'origine (TDM-GCC, optimisé). Sources des binaires : `exo/` ; copie distribuée : `assets/tp-01a/`.

| Séance | Début (10 à 40 min) | Travail | Correction projetée |
|---|---|---|---|
| A · Premiers pas | **démonstration guidée** sur `exo2.exe` : [`slides/02-reverser-exo2.md`](slides/02-reverser-exo2.md) | EZ, niveaux 0 et 1 | [`slides/tp-01a-premiers-pas.solution.md`](slides/tp-01a-premiers-pas.solution.md) |
| B · Le débogueur | [`slides/03-le-debogueur.md`](slides/03-le-debogueur.md) | le `switch`, niveaux 2 et 3 (`strtol`, `srand` / `rand`) | [`slides/tp-01b-le-debogueur.solution.md`](slides/tp-01b-le-debogueur.solution.md) |
| C · Boucles et données | [`slides/04-boucles-et-donnees.md`](slides/04-boucles-et-donnees.md) | niveaux 4 et 5 (table de 256 octets, Fibonacci) | [`slides/tp-01c-boucles-et-donnees.solution.md`](slides/tp-01c-boucles-et-donnees.solution.md) |

Sujets : `tp/tp-01a-premiers-pas.md`, `tp/tp-01b-le-debogueur.md`, `tp/tp-01c-boucles-et-donnees.md`, avec leurs corrigés (réponses vérifiées sur les binaires). Archives : `archive.py reverse1 --slides 02 --tp 1a`, puis `--slides 03 --tp 1b`, puis `--slides 04 --tp 1c`.

**Avant la première séance**, sur une VM de la salle : installer le *Visual C++ 2012 Redistributable (x86)*, sans quoi `exo2.exe` ne démarre pas (`MSVCR110.dll`), et vérifier le débogueur local d'IDA Free. Les réponses d'EZ n'ont pas changé depuis des années : à utiliser pour l'entraînement, pas pour une note.

## Les TP : un mini CTF

Chaque étape résolue fait afficher un drapeau, déposé sur la plateforme (CTFd) : on suit la progression de chacun, étape par étape. Les réponses et l'univers de l'année sont dans un fichier de configuration : le source des épreuves n'en contient aucune, et un générateur compile, vérifie et écrit le corrigé. Voir [`ctf/README.md`](ctf/README.md).

```bash
python modules/reverse1/ctf/generer.py modules/reverse1/ctf/ctf-2026.toml   # binaires + réponses + épreuves CTFd
python scripts/_build/build.py modules/reverse1/tp/*.md                     # sujet (PDF + Word) et corrigé
```

Pour ne pas habituer les étudiants à un seul compilateur, le même source est compilé de plusieurs façons (aujourd'hui GCC 32 bits sans et avec optimisation ; Visual Studio, 64 bits et ELF à ajouter).

```bash
python scripts/_build/slides.py modules/reverse1/slides/01-methodologie-reverse.md          # PDF
python scripts/_build/slides.py modules/reverse1/slides/01-methodologie-reverse.md --html   # à projeter, avec les notes
python scripts/_build/slides.py modules/reverse1/slides/01-methodologie-reverse.md --etudiant
```

## Plan du cours

1. **La rétro-ingénierie** : organisation, objectifs, usages, rappel des acquis d'assembleur, de la source au binaire
2. **La méthode** : analyse statique en cinq étapes (points d'entrée, entrées et sorties, fonctions connues, renommage, hypothèses), puis analyse dynamique
3. **Le format PE** : en-têtes, sections, du fichier à la mémoire, les sections vues par IDA
4. **IDA** : fenêtres, vue en graphe, débogage, raccourcis, autres outils
5. **Échauffement** : deux fonctions à réécrire en C (tableau sur la pile, structure sur le tas) ; les réponses sont des diapos formateur
6. **Les TP** : environnement, programme, rapport attendu

## Conventions

Les mêmes que `asm_x86` : syntaxe Intel, titres classiques précédés de `;`, pile dessinée adresses basses en haut. Les captures d'écran de l'ancien support (IDA, éditeur hexadécimal) sont refaites en texte et en schémas, à partir des mêmes valeurs.

## Changements par rapport à 2025

- Les captures d'IDA deviennent des listings et un graphe de flot de contrôle dessiné ; l'extrait hexadécimal et les tables de sections sont repris tels quels, en texte.
- La méthode est développée : une diapo par étape, avec des exemples.
- **Non repris** : les offres de stage de 2018 ; le rappel des conventions d'appel et l'extrait « factorielle » (traités dans `asm_x86`, résumés dans les notes de la diapo « Ce que vous savez déjà ») ; les anciennes consignes de remise (adresse de messagerie, date, barème).
- **Mis à jour** : la liste des outils (x64dbg à la place d'OllyDbg et Immunity Debugger, ajout de Binary Ninja, Rizin et Cutter) ; le raccourci de la liste des fonctions (`Maj`+`F3`, l'ancien support indiquait `F3`).

## À confirmer ou à compléter

Tous ces points sont signalés dans les notes orateur par « À COMPLÉTER », « À CONFIRMER » ou « À VÉRIFIER » :

- les dates, et la forme de l'évaluation ;
- l'édition d'IDA utilisée en TP (et la présence du décompilateur), l'éditeur hexadécimal, la machine virtuelle ;
- la liste des trois TP libres, le barème et les modalités de remise du rapport ;
- les raccourcis d'IDA sur la version installée en salle.

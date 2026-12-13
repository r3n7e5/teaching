---
title: "TP 1A — Premiers pas dans IDA"
sous-titre: "Travaux pratiques"
version: "1.0"
numerotation: false
docx: true          # version Word à remplir et à rendre, en plus du PDF
---

::: objectifs
- Ouvrir un vrai programme dans IDA et s'y repérer : chaînes, références croisées, fonctions.
- Retrouver une fonction connue dans un exécutable, puis la suivre au débogueur.
- Résoudre seul les premiers niveaux d'un crackme.
:::

::: prerequis
Le cours de rétro-ingénierie et le module Assembleur x86. Une machine virtuelle Windows avec **IDA Free**, et les deux programmes fournis : `exo2.exe` et `EZ.exe`.
:::

# Déroulement de la séance

| Temps | |
|---|---|
| **40 min** | **partie guidée** sur `exo2.exe` : on avance **ensemble**, étape par étape, sur l'écran projeté |
| **25 min** | **partie autonome** sur `EZ.exe` |
| **25 min** | la **correction**, projetée |

Pendant la partie guidée, faites chaque manipulation sur votre poste **en même temps** que l'écran, et notez ce que vous observez dans les cadres. Si vous êtes perdu, levez la main tout de suite : il est plus facile de rattraper une étape que trois.

::: attention
Les programmes s'exécutent **dans la machine virtuelle**, jamais sur votre poste. Prenez un instantané avant de commencer.
:::

# Partie guidée — exo2.exe

## Étape 1 : le programme vu de l'extérieur

Ouvrez une invite de commandes dans le dossier du programme, et lancez-le de quatre façons :

```text
exo2.exe
exo2.exe 5
exo2.exe 13
exo2.exe 0
```

Notez ce qu'il affiche dans chaque cas. Que semble-t-il faire ?

::: {.reponse lignes=3}
:::

::: astuce
Si Windows signale qu'il manque `MSVCR110.dll`, prévenez le formateur : la bibliothèque d'exécution de Visual Studio 2012 n'est pas installée dans la machine virtuelle.
:::

## Étape 2 : ouvrir le programme dans IDA

Ouvrez `exo2.exe` dans IDA et acceptez les réglages proposés. Quel format de fichier IDA reconnaît-il ? À quelle adresse commence la section de code `.text` ?

::: {.reponse lignes=2}
:::

## Étape 3 : partir des chaînes

Ouvrez la fenêtre **Strings** (`Maj`+`F12`). Retrouvez le message vu à l'étape 1, puis demandez à IDA **qui l'utilise** (`X`). Remontez ensuite d'un appel, encore avec `X`.

À quelle adresse se trouve la fonction qui affiche le message ? Et celle qui l'appelle ?

::: {.reponse lignes=2}
:::

## Étape 4 : lire main

La fonction que vous venez d'atteindre est `main`. Renommez-la (`N`). Elle reçoit `argc` en `[ebp+8]` et `argv` en `[ebp+0Ch]`.

Que teste-t-elle en premier ? Quelle fonction de la bibliothèque C transforme l'argument ? Quelles valeurs sont acceptées ensuite, et la comparaison est-elle signée ou non signée ?

::: {.reponse lignes=4}
:::

## Étape 5 : la fonction appelée

`main` appelle une seconde fonction avec le nombre saisi. Ouvrez-la (double-clic) et passez en vue graphe (`Espace`). Écrivez-la en C, puis renommez-la.

::: {.reponse lignes=8}
:::

Pourquoi le programme refuse-t-il les nombres supérieurs à 12 ?

::: {.reponse lignes=2}
:::

## Étape 6 : au débogueur

Dans IDA : *Debugger › Process options*, champ **Parameters** : `5`. Posez un point d'arrêt (`F2`) sur la **première instruction** de la fonction de l'étape 5, puis lancez (`F9`).

À chaque arrêt, notez la valeur de l'argument (`[ebp+8]` une fois le prologue passé, ou `[esp+4]` à l'entrée) et la valeur de `esp`, puis continuez (`F9`).

::: grille
| Arrêt | Argument | `esp` |
|---|---|---|
| 1 | | |
| 2 | | |
| 3 | | |
| 4 | | |
| 5 | | |
:::

Comment évolue `esp` d'un arrêt à l'autre ? Que contient la pile entre deux arrêts ?

::: {.reponse lignes=3}
:::

Déplacez le point d'arrêt sur l'instruction `pop ebp` de la fin de la fonction, puis relancez le programme. Que vaut `eax` à chaque arrêt ?

::: {.reponse lignes=2}
:::

# Partie autonome — EZ.exe

`EZ.exe` est un crackme en plusieurs niveaux : il pose des questions, et s'arrête à la première mauvaise réponse. Appliquez la même méthode que sur `exo2.exe`. Le but de cette séance : franchir les **deux premiers niveaux**, sans débogueur.

Quelle est la réponse du premier niveau ? Comment le programme la compare-t-il à votre saisie ? Attention, il n'y a pas d'appel à `strcmp`.

::: {.reponse lignes=4}
:::

Quelle est la réponse du deuxième niveau ? D'où vient-elle dans le listing ?

::: {.reponse lignes=3}
:::

# Si vous avez fini

À traiter dans l'ordre : ce n'est pas corrigé en séance.

Comment `main` choisit-elle la fonction de chaque niveau ? Combien de niveaux y a-t-il ?

::: {.reponse lignes=4}
:::

Renommez toutes les fonctions de niveau (`niveau0`, `niveau1`…). Lisez la troisième : que compare-t-elle ?

::: {.reponse lignes=3}
:::

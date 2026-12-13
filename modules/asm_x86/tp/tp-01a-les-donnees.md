---
title: "TP 1A — Du C à l'assembleur : les données"
sous-titre: "Travaux pratiques"
version: "1.0"
numerotation: false
docx: true          # version Word à remplir et à rendre, en plus du PDF
---

::: objectifs
- Réviser les types, les entiers signés, la mémoire et les pointeurs du C.
- Mettre **chaque notion de C en face de sa forme en assembleur** x86 32 bits.
:::

::: prerequis
Les bases du langage C et les diapos du cours. **Sans compilateur** : on répond dans les cadres de la version Word, ou au stylo sur la version imprimée.
:::

# Déroulement de la séance

| Temps | |
|---|---|
| **55 min** | les exercices, dans l'ordre, chacun à son rythme |
| **25 min** | la **correction**, projetée pour tout le groupe |
| **10 min** | les questions |

- Chaque exercice a deux temps : **En C**, on révise une notion connue ; **En assembleur**, on regarde ce qu'elle devient une fois compilée.
- Tout est en **x86 32 bits, syntaxe Intel** : `mov destination, source`.
- Pendant la correction, **corrigez-vous vous-même**, d'une autre couleur ou dans les marges du Word : c'est votre fiche de révision.
- Vous avez fini avant la correction ? Passez à la partie **« Si vous avez fini »**, à la fin. Elle n'est pas corrigée en séance : sa correction est disponible auprès du formateur.

# Exercice 1 — Les types et leur taille [10 min]{.points}

## En C

Quels sont les types de base du langage C, et combien d'octets occupe chacun sur une architecture **32 bits** ? Pensez aux variantes `short` et `long`.

::: grille
| Type C | Taille (octets) | Ce qu'on y range |
|---|---|---|
| | | |
| | | |
| | | |
| | | |
| | | |
| | | |
| | | |
:::

Quel opérateur du C donne la taille d'un type ou d'une variable ?

::: {.reponse lignes=1}
:::

## En assembleur

::: info
Le processeur ne connaît pas les types : il ne connaît que des **tailles**. Dans un listing, la taille d'un accès mémoire est donnée par un mot-clé :

| Mot-clé | Taille | Registre de cette taille |
|---|---|---|
| `byte ptr` | 1 octet | `al`, `bl`, `cl`, `dl` |
| `word ptr` | 2 octets | `ax`, `bx`, `cx`, `dx` |
| `dword ptr` | 4 octets | `eax`, `ebx`, `ecx`, `edx`… |
:::

`eax` vaut `0x12345678`. Que valent `ax`, `ah` et `al` ?

::: {.reponse lignes=1}
:::

Pour chaque instruction, quel est le type C le plus probable de la variable écrite en mémoire ?

::: grille
| Instruction | Type C probable |
|---|---|
| `mov byte ptr [ebp-1], 41h` | |
| `mov dword ptr [ebp-8], 0` | |
| `mov word ptr [ebp-4], 0FFFFh` | |
:::

# Exercice 2 — Entiers signés et non signés [15 min]{.points}

## En C

Quel bit sert à représenter le signe d'un entier signé ? Comment s'appelle ce codage des nombres négatifs ?

::: {.reponse lignes=2}
:::

Quelle est la différence entre un `signed int` et un `unsigned int` ? Donnez les bornes de chacun sur 32 bits.

::: {.reponse lignes=3}
:::

Comment s'écrit `-1` en hexadécimal dans un `int` de 32 bits ?

::: {.reponse lignes=1}
:::

Que vaut `c` après ces deux lignes ? Pourquoi ?

```c
unsigned char c = 255;
c++;
```

::: {.reponse lignes=2}
:::

## En assembleur

::: info
En mémoire, rien ne distingue un entier signé d'un entier non signé : ce sont les mêmes octets, et `add` et `sub` sont les mêmes pour les deux. C'est le **choix des instructions** qui trahit le type :

| | Signé (`int`) | Non signé (`unsigned`) |
|---|---|---|
| Saut « plus petit » / « plus grand » | `jl` / `jg` | `jb` / `ja` |
| Décalage à droite | `sar` | `shr` |
| Division | `idiv` | `div` |
| Passage de 8 à 32 bits | `movsx` | `movzx` |
:::

`eax` vaut `0xFFFFFFFF` et `ebx` vaut `1`. Après `cmp eax, ebx`, le saut est-il pris…

::: grille
| Saut | Pris ? | Pourquoi |
|---|---|---|
| `jg plus_grand` | | |
| `ja plus_grand` | | |
:::

Dans un listing, vous lisez `cmp eax, [ebp+12]` suivi de `jb erreur`. Que pouvez-vous en déduire sur le type des variables comparées ?

::: {.reponse lignes=2}
:::

# Exercice 3 — Mémoire, tableaux et *little-endian* [20 min]{.points}

## En C

On déclare un tableau, rangé en mémoire à l'adresse `0x42100` :

```c
char tab[20] = "abcdefghijklmnopqrst";
```

À quelle adresse se trouve `tab[19]` ? Attention : l'adresse s'écrit en hexadécimal.

::: {.reponse lignes=1}
:::

Ce tableau peut-il être affiché avec `printf("%s", tab)` sans risque ? Pourquoi ?

::: {.reponse lignes=2}
:::

On relit maintenant la même zone mémoire **par mots de 4 octets**, comme si c'était un tableau d'`int`. Les processeurs x86 sont *little-endian* : l'octet de poids faible est à l'adresse la plus basse. Complétez (le code ASCII de `'a'` est `0x61`) :

::: grille
| Adresse | Octets en mémoire | Valeur de l'entier lu |
|---|---|---|
| `0x42100` | `61 62 63 64` | `0x64636261` |
| `0x42104` | | |
| `0x42108` | | |
| `0x4210C` | | |
| `0x42110` | | |
:::

On déclare `int t[5];` à l'adresse `0x42200`. À quelle adresse se trouve `t[3]` ? Donnez la formule générale de l'adresse de `t[i]`.

::: {.reponse lignes=2}
:::

## En assembleur

::: info
Les crochets `[ ]` désignent **le contenu de la mémoire à l'adresse calculée**. La forme générale est `[base + index * taille + décalage]`, où la taille vaut 1, 2, 4 ou 8 : c'est exactement le calcul de l'adresse de `t[i]`.
:::

Dans les deux instructions suivantes, `edi` contient l'adresse d'un tableau et `ecx` un indice `i`. Écrivez l'instruction C équivalente et le type des cases du tableau.

::: grille
| Instruction | Équivalent C | Type d'une case |
|---|---|---|
| `mov byte ptr [edi+ecx], 0AFh` | | |
| `mov dword ptr [edi+ecx*4], 0AFh` | | |
:::

Expliquez l'instruction `mov dword ptr [eax], 53494541h`. Quels octets sont écrits en mémoire, et dans quel ordre ? Quelle chaîne de caractères lit-on à cette adresse dans un éditeur hexadécimal ?

::: {.reponse lignes=4}
:::

# Exercice 4 — Les pointeurs [10 min]{.points}

## En C

```c
int a = 5;
int *p = &a;
*p = 7;
```

Que vaut `a` à la fin ? Que représentent `p`, `*p` et `&a` ?

::: {.reponse lignes=3}
:::

Quelle est la taille d'un pointeur sur une architecture 32 bits ? Dépend-elle du type pointé ?

::: {.reponse lignes=1}
:::

## En assembleur

Voici ces trois lignes de C compilées sans optimisation (`gcc -m32 -O0`) :

```nasm
mov  dword ptr [ebp-8], 5      ; (1)
lea  eax, [ebp-8]              ; (2)
mov  [ebp-4], eax              ; (3)
mov  eax, [ebp-4]              ; (4)
mov  dword ptr [eax], 7        ; (5)
```

À quelle adresse (par rapport à `ebp`) se trouve la variable `a` ? Et la variable `p` ?

::: {.reponse lignes=1}
:::

Associez chaque ligne de C aux instructions qui la réalisent :

::: grille
| Ligne de C | Instructions (numéros) |
|---|---|
| `int a = 5;` | |
| `int *p = &a;` | |
| `*p = 7;` | |
:::

Expliquez la différence entre `mov eax, [ebp-8]` et `lea eax, [ebp-8]`. À quels opérateurs du C correspondent-ils ?

::: {.reponse lignes=3}
:::


# Si vous avez fini

À traiter **dans l'ordre**, sans attendre : ce n'est pas corrigé en séance.

Quels sont les 8 registres généraux en x86 32 bits ?

::: {.reponse lignes=2}
:::

Comment stocker la valeur `0x1337` dans le registre `edx` ?

::: {.reponse lignes=1}
:::

Comment stocker le contenu du registre `esi` à l'adresse mémoire `0x1000` ? Quel est l'équivalent en C ?

::: {.reponse lignes=2}
:::

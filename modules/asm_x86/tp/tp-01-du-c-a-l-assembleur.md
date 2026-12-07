---
title: "TP 1 — Du C à l'assembleur"
sous-titre: "Travaux pratiques"
version: "2.0"
numerotation: false
docx: true          # version Word à remplir et à rendre, en plus du PDF
---

::: objectifs
- Réviser le C dont on a besoin pour lire de l'assembleur : types, entiers signés, mémoire, pointeurs, chaînes, fonctions.
- Mettre **chaque notion de C en face de sa forme en assembleur** x86 32 bits.
- Lire un premier listing et retrouver le C qui a été compilé.
:::

::: prerequis
Les bases du langage C (variables, `if`, boucles, fonctions, pointeurs) et les diapos du cours. Ce TP se fait **sans compilateur** : on répond dans les cadres de la version Word, ou au stylo sur la version imprimée. Un compilateur n'est utile que pour vérifier (voir « Pour aller plus loin »).
:::

# Comment lire ce TP

Un programme compilé ne contient plus de C : il ne reste que de l'assembleur. Pour le comprendre, il faut reconnaître **le C qui se cache derrière chaque instruction**. C'est le but de tout le module, et ce sera votre quotidien dans le module de rétro-ingénierie.

Chaque exercice a donc deux temps :

- **En C** : on révise une notion que vous connaissez déjà ;
- **En assembleur** : on regarde ce que cette même notion devient une fois compilée.

Tout le TP est en **x86 32 bits, syntaxe Intel** : `mov destination, source`. Un mémo « C ↔ assembleur » est donné en annexe, à la dernière page.

# Exercice 1 — Les types et leur taille [15 min]{.points}

## En C

Quels sont les types de base du langage C ?

::: {.reponse lignes=2}
:::

Complétez le tableau : combien d'octets occupe chaque type sur une architecture **32 bits** ?

::: grille
| Type C | Taille (octets) | | Type C | Taille (octets) |
|---|---|---|---|---|
| `char` | | | `long long` | |
| `short` | | | `float` | |
| `int` | | | `double` | |
| `long` | | | pointeur (`char *`, `int *`…) | |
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

Quels sont les 8 registres généraux en x86 32 bits ?

::: {.reponse lignes=2}
:::

Quelle est la taille du registre `al` ? Quel lien y a-t-il entre `al`, `ax` et `eax` ?

::: {.reponse lignes=2}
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

Dessinez la mémoire, **une case par octet** :

::: grille
| Adresse | Code en C | Valeur |
|---|---|---|
| `0x42100` | `tab[0]` | `'a'` |
| | | |
| | | |
| | | |
| … | … | … |
| | `tab[19]` | |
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

# Exercice 4 — Les pointeurs [15 min]{.points}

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

Comment stocker la valeur `0x1337` dans le registre `edx` ?

::: {.reponse lignes=1}
:::

Comment stocker le contenu du registre `esi` à l'adresse mémoire `0x1000` ? Quel est l'équivalent en C ?

::: {.reponse lignes=2}
:::

# Exercice 5 — Les chaînes de caractères [20 min]{.points}

## En C

Par quoi se termine une chaîne de caractères en C ?

::: {.reponse lignes=1}
:::

Donnez la représentation hexadécimale (ASCII) des chaînes `"ESIEA"` et `"esiea"`. Combien d'octets la chaîne `"ESIEA"` occupe-t-elle en mémoire ?

::: {.reponse lignes=3}
:::

Quelle opération sur le code ASCII transforme une majuscule en minuscule ?

::: {.reponse lignes=1}
:::

En rétro-ingénierie, les fonctions de la bibliothèque standard sont vos meilleurs repères : leur nom reste souvent visible dans le programme. Complétez (aidez-vous de `man 3 strcpy`, par exemple) :

::: grille
| Fonction | Ce qu'elle fait | Valeur de retour |
|---|---|---|
| `strlen` | | |
| `strcpy` | | |
| `strcat` | | |
| `strcmp` | | |
| `memcpy` | | |
| `memcmp` | | |
| `atoi` | | |
| `scanf` | | |
| `fgetc` | | |
| `malloc` / `free` | | |
| `rand` / `srand` | | |
:::

Pourquoi faut-il se méfier de `strcpy` et de `scanf("%s", …)` ?

::: {.reponse lignes=2}
:::

## En assembleur

Dans un désassembleur, vous lisez `mov esi, offset aEsiea`, où `aEsiea` désigne la chaîne `"ESIEA"`. Que contient `esi` après cette instruction ? Quel est l'équivalent en C ?

::: {.reponse lignes=2}
:::

Écrivez en assembleur les instructions qui transforment la lettre `'R'` en `'r'`, la lettre étant dans le registre `al`.

::: {.reponse lignes=2}
:::

Que fait cette suite d'instructions, si `esi` pointe sur la chaîne `"ESIEA"` ? Quel registre contient un `char` ?

```nasm
mov  al, [esi]
or   al, 20h
mov  [esi], al
```

::: {.reponse lignes=2}
:::

# Exercice 6 — Les calculs [15 min]{.points}

## Du C vers l'assembleur

Écrivez les instructions assembleur qui réalisent ces calculs, résultat dans `eax` :

::: grille
| En C | En assembleur |
|---|---|
| `a = 4 + 9;` | |
| `a = 5 - 3;` | |
| `a = 2 * 10;` | |
| `i++;` puis `i--;` (avec `i` dans `ecx`) | |
| `a = 0;` (sans utiliser `mov`) | |
:::

## De l'assembleur vers le C

Quel est le résultat de `xor eax, eax` ? Pourquoi les compilateurs préfèrent-ils cette écriture ?

::: {.reponse lignes=2}
:::

`ax` vaut 10 et `bl` vaut 2. Que fait l'instruction `div bl` ? Dans quels registres se trouvent le quotient et le reste ?

::: {.reponse lignes=2}
:::

Voici une fonction `int f(int a, int b)` compilée ; `[ebp+8]` est `a` et `[ebp+12]` est `b`. Quelle expression C renvoie-t-elle ? (La valeur de retour est dans `eax`.)

```nasm
mov  eax, [ebp+8]
cdq
idiv dword ptr [ebp+12]
mov  eax, edx
```

::: {.reponse lignes=2}
:::

Que valent `eax` et `ecx` à la fin ?

```nasm
mov  eax, 3
mov  ecx, eax
shl  ecx, 4
sub  ecx, eax
inc  eax
```

::: {.reponse lignes=2}
:::

# Exercice 7 — Conditions et boucles [20 min]{.points}

## En C

Écrivez en C une fonction `max` qui renvoie le plus grand de deux `int`.

::: {.reponse lignes=6}
:::

## En assembleur

Quelles instructions remplacent le `if … else` du C ?

::: {.reponse lignes=2}
:::

Complétez. Chaque saut est placé après `cmp a, b`.

::: grille
| Saut | Synonyme | Saute si… | Signé ou non signé ? |
|---|---|---|---|
| `jz` | `je` | | |
| `jnz` | `jne` | | |
| `jb` | `jnae` | | |
| `ja` | `jnbe` | | |
| `jl` | `jnge` | | |
| `jg` | `jnle` | | |
:::

Voici votre fonction `max` compilée. Annotez chaque ligne, puis répondez : le C teste `a > b`, pourquoi lit-on `jle` ?

```nasm
    mov  eax, [ebp+8]
    cmp  eax, [ebp+12]
    jle  sinon
    mov  eax, [ebp+8]
    jmp  fin
sinon:
    mov  eax, [ebp+12]
fin:
    pop  ebp
    ret
```

::: {.reponse lignes=3}
:::

Voici une boucle compilée ; `[ebp-4]` est une variable locale `i`. Écrivez le C équivalent. À quoi reconnaît-on une boucle dans un listing ?

```nasm
    mov  dword ptr [ebp-4], 0
    jmp  test
corps:
    add  dword ptr [ebp-4], 1
test:
    cmp  dword ptr [ebp-4], 9
    jle  corps
```

::: {.reponse lignes=4}
:::

# Exercice 8 — La pile et les fonctions [20 min]{.points}

## En C

Dans quelle zone de la mémoire sont rangées les variables locales d'une fonction ? Et un bloc obtenu avec `malloc` ?

::: {.reponse lignes=2}
:::

Expliquez avec vos mots pourquoi on a besoin du tas.

::: {.reponse lignes=2}
:::

De quel type de liste la pile est-elle ?

::: {.reponse lignes=1}
:::

## En assembleur

Quelles instructions ajoutent ou retirent une valeur de la pile ? Comment évolue `esp` à chaque fois ?

::: {.reponse lignes=2}
:::

Expliquez avec vos mots le rôle du registre `esp`, puis celui du registre `ebp`.

::: {.reponse lignes=3}
:::

Qu'est-ce que la *frame* (ou cadre de pile) d'une fonction ?

::: {.reponse lignes=2}
:::

Quelle instruction appelle une fonction ? Quelles sont les deux actions qu'elle réalise ? Quelle instruction fait le chemin inverse ?

::: {.reponse lignes=3}
:::

Dans une fonction qui commence par `push ebp` / `mov ebp, esp`, complétez :

::: grille
| Emplacement | Contenu |
|---|---|
| `[ebp-4]` | |
| `[ebp]` | |
| `[ebp+4]` | |
| `[ebp+8]` | |
| `[ebp+12]` | |
| `[ebp+16]` | |
:::

Expliquez les conventions d'appel `cdecl` et `stdcall`. Dans quel registre se trouve la valeur de retour d'une fonction ?

::: {.reponse lignes=4}
:::

Traduisez en assembleur l'appel suivant, en convention `cdecl`. La variable `r` est en `[ebp-4]`.

```c
r = addition(2, 3);
```

::: {.reponse lignes=6}
:::

# Exercice 9 — Synthèse : retrouver le C [20 min]{.points}

Deux fonctions compilées avec `gcc -m32 -O0`. Pour chacune : repérez le prologue et l'épilogue, comptez les arguments et les variables locales, puis **écrivez le C**.

::: astuce
`leave` est un raccourci de `mov esp, ebp` suivi de `pop ebp`. `movzx eax, byte ptr [eax]` lit **un octet** et le place dans `eax` en complétant avec des zéros.
:::

## Fonction A

```nasm
fonction_a:
    push  ebp
    mov   ebp, esp
    sub   esp, 16
    mov   dword ptr [ebp-4], 0
    jmp   test
corps:
    add   dword ptr [ebp-4], 1
test:
    mov   edx, [ebp+8]
    mov   eax, [ebp-4]
    add   eax, edx
    movzx eax, byte ptr [eax]
    test  al, al
    jne   corps
    mov   eax, [ebp-4]
    leave
    ret
```

Combien d'arguments, combien de variables locales ? Quel est le type de l'argument ?

::: {.reponse lignes=2}
:::

Écrivez la fonction en C. Quelle fonction de la bibliothèque standard reconnaissez-vous ?

::: {.reponse lignes=8}
:::

## Fonction B

```nasm
fonction_b:
    push  ebp
    mov   ebp, esp
    sub   esp, 16
    mov   dword ptr [ebp-4], 0
    mov   dword ptr [ebp-8], 0
    jmp   test
corps:
    mov   eax, [ebp-8]
    lea   edx, [eax*4]
    mov   eax, [ebp+8]
    add   eax, edx
    mov   eax, [eax]
    add   [ebp-4], eax
    add   dword ptr [ebp-8], 1
test:
    mov   eax, [ebp-8]
    cmp   eax, [ebp+12]
    jl    corps
    mov   eax, [ebp-4]
    leave
    ret
```

Que représentent `[ebp+8]`, `[ebp+12]`, `[ebp-4]` et `[ebp-8]` ? À quoi sert le `*4` ?

::: {.reponse lignes=3}
:::

Écrivez la fonction en C.

::: {.reponse lignes=8}
:::

# Pour aller plus loin

Vérifiez vos réponses avec un vrai compilateur, puis inventez vos propres exemples : c'est la meilleure façon de progresser.

- **En ligne**, sans rien installer : Compiler Explorer (`https://godbolt.org`). Choisissez le langage C, le compilateur *x86-64 gcc*, et les options `-m32 -O0 -masm=intel`. Le C est à gauche, l'assembleur à droite, et chaque ligne de C est coloriée comme les instructions qu'elle produit.
- **Sous Linux** :

```bash
gcc -m32 -O0 -masm=intel -fno-pic -fno-asynchronous-unwind-tables -S exemple.c -o exemple.s
```

::: astuce
Si la compilation échoue sur un `#include`, il manque les bibliothèques 32 bits : `sudo apt install gcc-multilib`.
:::

Idées : remplacez `int` par `unsigned int` dans `max` et regardez quel saut change ; remplacez `-O0` par `-O2` dans la fonction B et essayez de la relire.

# Annexe — Mémo C ↔ assembleur {.saut-page}

| En C | En assembleur x86 (32 bits, syntaxe Intel) |
|---|---|
| `a = b;` | `mov a, b` |
| `a = *p;` / `*p = a;` | `mov eax, [ebx]` / `mov [ebx], eax` |
| `p = &a;` | `lea eax, [ebp-8]` |
| `t[i]` (tableau d'`int`) | `[eax+ecx*4]` |
| `s[i]` (tableau de `char`) | `byte ptr [eax+ecx]` |
| `p->champ` | `[eax+8]` |
| variable locale / argument | `[ebp-4]`, `[ebp-8]`… / `[ebp+8]`, `[ebp+12]`… |
| `a + b`, `a - b`, `a * b` | `add`, `sub`, `imul` |
| `a / b`, `a % b` | `cdq` puis `idiv` : quotient dans `eax`, reste dans `edx` |
| `a++`, `a--`, `-a` | `inc`, `dec`, `neg` |
| `a & b`, `a | b`, `a ^ b`, `~a` | `and`, `or`, `xor`, `not` |
| `a << n`, `a >> n` | `shl` ; `shr` (non signé) ou `sar` (signé) |
| `a = 0;` | `xor eax, eax` |
| `if (a == b)` | `cmp a, b` puis `jne` (on saute si c'est **faux**) |
| `if (a < b)` | `cmp a, b` puis `jge` (signé) ou `jae` (non signé) |
| `if (a == 0)` | `test eax, eax` puis `jne` |
| `while`, `for` | un saut conditionnel **vers l'arrière** |
| `f(a, b);` | `push b` / `push a` / `call f` / `add esp, 8` |
| `return x;` | `mov eax, x` puis `ret` |
| début / fin de fonction | `push ebp` / `mov ebp, esp` … `mov esp, ebp` / `pop ebp` / `ret` |

| Registre | Rôle |
|---|---|
| `eax` | calculs, **valeur de retour** |
| `ebx`, `ecx`, `edx`, `esi`, `edi` | calculs, compteurs, adresses |
| `ebp` | base de la *frame* : arguments en `[ebp+…]`, variables locales en `[ebp-…]` |
| `esp` | sommet de la pile |
| `eip` | adresse de la prochaine instruction |

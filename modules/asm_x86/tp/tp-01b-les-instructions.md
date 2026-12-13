---
title: "TP 1B — Du C à l'assembleur : les instructions"
sous-titre: "Travaux pratiques"
version: "1.0"
numerotation: false
docx: true          # version Word à remplir et à rendre, en plus du PDF
---

::: objectifs
- Réviser les chaînes, les calculs, les conditions, les boucles et les appels de fonction du C.
- Lire un premier listing complet et retrouver le C qui a été compilé.
:::

::: prerequis
La séance A (*les données*) et les diapos du cours. **Sans compilateur** : on répond dans les cadres de la version Word, ou au stylo sur la version imprimée.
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

# Exercice 5 — Les chaînes de caractères [10 min]{.points}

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

# Exercice 6 — Les calculs [10 min]{.points}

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

# Exercice 7 — Conditions et boucles [15 min]{.points}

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

Voici la fonction `max`, qui renvoie le plus grand de deux `int`, compilée. Annotez chaque ligne, puis répondez : le C teste `a > b`, pourquoi lit-on `jle` ?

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

# Exercice 8 — La pile et les fonctions [10 min]{.points}

## En C

Dans quelle zone de la mémoire sont rangées les variables locales d'une fonction ? Et un bloc obtenu avec `malloc` ? Pourquoi a-t-on besoin des deux ?

::: {.reponse lignes=2}
:::

## En assembleur

Quelles instructions ajoutent ou retirent une valeur de la pile ? Comment évolue `esp` à chaque fois ?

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

En convention `cdecl`, qui retire les arguments de la pile après l'appel ? Et en `stdcall` ? Dans quel registre se trouve la valeur de retour ?

::: {.reponse lignes=4}
:::

Traduisez en assembleur l'appel suivant, en convention `cdecl`. La variable `r` est en `[ebp-4]`.

```c
r = addition(2, 3);
```

::: {.reponse lignes=6}
:::

# Exercice 9 — Synthèse : retrouver le C [10 min]{.points}

Une fonction compilée avec `gcc -m32 -O0`. Repérez le prologue et l'épilogue, comptez les arguments et les variables locales, puis **écrivez le C**.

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


# Si vous avez fini

À traiter **dans l'ordre**, sans attendre : ce n'est pas corrigé en séance.

## Fonction B : une seconde synthèse

Même méthode qu'à l'exercice 9.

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

## La division sur 8 bits

`ax` vaut 10 et `bl` vaut 2. Que fait l'instruction `div bl` ? Dans quels registres se trouvent le quotient et le reste ?

::: {.reponse lignes=2}
:::

## La bibliothèque C

En rétro-ingénierie, les fonctions de la bibliothèque standard sont vos meilleurs repères : leur nom reste souvent visible dans le programme. Complétez (aidez-vous de `man 3 strcpy`, par exemple) :

::: grille
| Fonction | Ce qu'elle fait | Valeur de retour |
|---|---|---|
| `strlen` | | |
| `strcpy` | | |
| `strcmp` | | |
| `memcpy` | | |
| `atoi` | | |
| `malloc` / `free` | | |
:::

Pourquoi faut-il se méfier de `strcpy` et de `scanf("%s", …)` ?

::: {.reponse lignes=2}
:::

## Pour aller plus loin

Vérifiez vos réponses avec un vrai compilateur : Compiler Explorer (`https://godbolt.org`), langage C, compilateur *x86-64 gcc*, options `-m32 -O0 -masm=intel`. Le C est à gauche, l'assembleur à droite. Idée : remplacez `int` par `unsigned int` dans `max` et regardez quel saut change.

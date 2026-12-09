---
title: "TP 2 — Lire une fonction"
sous-titre: "Travaux pratiques"
version: "1.0"
numerotation: false
docx: true          # version Word à remplir et à rendre, en plus du PDF
---

::: objectifs
- Reconnaître le squelette d'une fonction : prologue, épilogue, arguments, variables locales.
- Analyser deux fonctions en assembleur x86 32 bits et **écrire leur équivalent en C**.
- Acquérir une méthode pour progresser seul : compiler son propre C et lire le résultat.
:::

::: prerequis
TP 1 terminé, et le mémo « C ↔ assembleur » fourni avec ce TP sous les yeux. Pour l'exercice 4 : un accès à Compiler Explorer (`https://godbolt.org`) ou une machine Linux avec `gcc`.
:::

# Contexte

Les listings de ce TP sont tels que les affiche **IDA**, le désassembleur du module de rétro-ingénierie. Ils proviennent de programmes Windows compilés **sans optimisation**. Ils sont fournis dans le dossier `fichiers/tp-02/` : ouvrez-les dans un éditeur de texte et **annotez-les**, c'est le vrai travail.

::: info
**Lire un listing IDA**

- `sub_401000` : une fonction sans nom connu, située à l'adresse `0x401000`.
- `loc_40100D` : une étiquette, la destination d'un saut.
- `arg_0 = dword ptr 8` : IDA nomme les décalages par rapport à `ebp`. `[ebp+arg_0]` se lit `[ebp+8]` : un **argument**. `[ebp+var_4]` se lit `[ebp-4]` : une **variable locale**.
- `; CODE XREF: …` : d'où l'on arrive à cette ligne (référence croisée). `↑j` : par un saut ; `↓p` : par un appel.
- `retn` : c'est `ret`. `64h` : c'est `0x64`.
:::

La méthode, à suivre pour chaque fonction :

1. délimiter la fonction : prologue et épilogue ;
2. compter les arguments (`arg_…`) et les variables locales (`var_…`) ;
3. repérer les appels (`call`) ;
4. repérer les sauts : vers l'avant, une condition ; vers l'arrière, une boucle ;
5. suivre `eax` jusqu'au `retn` : c'est la valeur de retour ;
6. réécrire en C.

# Exercice 1 — Le squelette d'une fonction [15 min]{.points}

À quoi servent ces deux instructions en début de fonction ? Comment les appelle-t-on ?

```nasm
push    ebp
mov     ebp, esp
```

::: {.reponse lignes=3}
:::

Écrivez les instructions inverses, qui terminent une fonction. Comment les appelle-t-on, et à quoi servent-elles ?

::: {.reponse lignes=4}
:::

Dans une fonction qui possède ce squelette, IDA affiche `arg_0 = dword ptr 8`. À quoi correspond `[ebp+arg_0]` dans l'instruction `cmp [ebp+arg_0], 0` ?

::: {.reponse lignes=2}
:::

Analysez ces trois instructions, sachant que `eax` vaut 4. Écrivez l'équivalent en C. Quelle est la convention d'appel utilisée ?

```nasm
push    eax
call    sub_401000
add     esp, 4
```

::: {.reponse lignes=4}
:::

# Exercice 2 — Une première fonction [30 min]{.points}

Fichier `fonction1.asm` :

```nasm
sub_401000      proc near               ; CODE XREF: sub_401000+21↓p
                                        ; sub_401050+45↓p

arg_0           = dword ptr  8

                push    ebp
                mov     ebp, esp
                cmp     [ebp+arg_0], 0
                jnz     short loc_40100D
                xor     eax, eax
                jmp     short loc_40102D
; ---------------------------------------------------------------------------

loc_40100D:                             ; CODE XREF: sub_401000+7↑j
                cmp     [ebp+arg_0], 1
                jnz     short loc_40101A
                mov     eax, 1
                jmp     short loc_40102D
; ---------------------------------------------------------------------------

loc_40101A:                             ; CODE XREF: sub_401000+11↑j
                mov     eax, [ebp+arg_0]
                sub     eax, 1
                push    eax
                call    sub_401000
                add     esp, 4
                imul    eax, [ebp+arg_0]

loc_40102D:                             ; CODE XREF: sub_401000+B↑j
                                        ; sub_401000+18↑j
                pop     ebp
                retn
sub_401000      endp
```

Combien la fonction a-t-elle d'arguments ? De variables locales ? Qu'est-ce qui vous permet de le dire ?

::: {.reponse lignes=2}
:::

La fonction contient trois blocs, séparés par les étiquettes. Dans quel cas chacun est-il exécuté, et que vaut `eax` à sa sortie ?

::: grille
| Bloc | Exécuté si… | Valeur de `eax` en sortie |
|---|---|---|
| début → `loc_40100D` | | |
| `loc_40100D` → `loc_40101A` | | |
| `loc_40101A` → `loc_40102D` | | |
:::

Quelle fonction est appelée dans le troisième bloc, et avec quel argument ? Comment appelle-t-on une fonction de ce genre ?

::: {.reponse lignes=2}
:::

Calculez à la main la valeur renvoyée :

::: grille
| Argument | 0 | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|---|
| Valeur renvoyée | | | | | | |
:::

Écrivez la fonction en C.

::: {.reponse lignes=8}
:::

Quel calcul mathématique reconnaissez-vous ? Le programmeur a commis une erreur : laquelle ?

::: {.reponse lignes=3}
:::

# Exercice 3 — Une boucle et un tableau [30 min]{.points}

Fichier `fonction2.asm` :

```nasm
sub_401000      proc near               ; CODE XREF: sub_401060+3↓p

var_198         = dword ptr -198h
var_194         = dword ptr -194h
var_4           = dword ptr -4

                push    ebp
                mov     ebp, esp
                sub     esp, 198h
                mov     eax, ___security_cookie
                xor     eax, ebp
                mov     [ebp+var_4], eax
                mov     [ebp+var_198], 0
                jmp     short loc_40102E
; ---------------------------------------------------------------------------

loc_40101F:                             ; CODE XREF: sub_401000+4A↓j
                mov     eax, [ebp+var_198]
                add     eax, 1
                mov     [ebp+var_198], eax

loc_40102E:                             ; CODE XREF: sub_401000+1D↑j
                cmp     [ebp+var_198], 64h
                jnb     short loc_40104C
                mov     ecx, [ebp+var_198]
                mov     edx, [ebp+var_198]
                mov     [ebp+ecx*4+var_194], edx
                jmp     short loc_40101F
; ---------------------------------------------------------------------------

loc_40104C:                             ; CODE XREF: sub_401000+35↑j
                mov     ecx, [ebp+var_4]
                xor     ecx, ebp
                call    @__security_check_cookie@4 ; __security_check_cookie(x)
                mov     esp, ebp
                pop     ebp
                retn
sub_401000      endp
```

::: info
`___security_cookie` et `__security_check_cookie` ne font pas partie du code écrit par le programmeur : c'est une protection ajoutée par le compilateur de Visual Studio. Mettez-les de côté pour l'instant, la dernière question y revient.
:::

Combien d'octets la fonction réserve-t-elle sur la pile pour ses variables locales ? Donnez la valeur en décimal.

::: {.reponse lignes=1}
:::

Où est le saut vers l'arrière ? Retrouvez les quatre parties de la boucle :

::: grille
| Partie de la boucle | Adresses ou instructions | En C |
|---|---|---|
| Initialisation | | |
| Test | | |
| Corps | | |
| Incrément | | |
:::

La boucle s'arrête avec `jnb`. Qu'en déduisez-vous sur le type de `var_198` ? Que vaut `64h` ?

::: {.reponse lignes=2}
:::

Que fait l'instruction `mov [ebp+ecx*4+var_194], edx` ? Que représente `var_194`, et quelle est sa taille ? (Indice : que reste-t-il des octets réservés une fois retirés `var_198` et `var_4` ?)

::: {.reponse lignes=4}
:::

Écrivez la fonction en C.

::: {.reponse lignes=8}
:::

Revenez au *security cookie* : une valeur est rangée en `var_4`, juste avant l'ancien `ebp` et l'adresse de retour (aux adresses immédiatement inférieures), puis vérifiée avant le `retn`. Contre quelle attaque cette protection défend-elle ?

::: {.reponse lignes=3}
:::

# Exercice 4 — Fabriquer ses propres listings [30 min]{.points}

La meilleure façon d'apprendre à lire l'assembleur : écrire du C, **prédire** ce que le compilateur va produire, puis vérifier.

Écrivez en C une petite fonction de votre choix (un calcul, une condition ou une boucle), et vérifiez qu'elle fonctionne dans un programme.

::: {.reponse lignes=8}
:::

**Avant de compiler**, écrivez l'assembleur x86 que vous attendez pour cette fonction.

::: {.reponse lignes=12}
:::

Recherchez l'option de `gcc` qui produit le fichier assembleur au lieu de l'exécutable, puis écrivez la ligne de commande complète pour obtenir de l'assembleur **32 bits**, **en syntaxe Intel**, **sans optimisation**.

::: {.reponse lignes=2}
:::

::: astuce
Sous Linux, ajoutez `-fno-pic -fno-asynchronous-unwind-tables` : le listing est débarrassé du code de positionnement et des directives `.cfi_…`, qui gênent la lecture. Si un `#include` fait échouer la compilation, installez les bibliothèques 32 bits : `sudo apt install gcc-multilib`. Sur Compiler Explorer, choisissez *x86-64 gcc* et saisissez les options dans le champ prévu.
:::

Comparez le fichier obtenu avec votre prédiction. Relevez trois différences entre le style de `gcc` et celui des listings IDA des exercices 2 et 3.

::: {.reponse lignes=4}
:::

Remplacez `-O0` par `-O2` et comparez de nouveau. Que sont devenus le prologue, les variables locales, les accès par `ebp` ?

::: {.reponse lignes=4}
:::

::: astuce
Recommencez avec des fonctions de plus en plus riches : un `switch`, une structure, un appel à `printf`, une fonction récursive. Quelques minutes de cet exercice chaque jour valent mieux que n'importe quel cours.
:::

# Exercice 5 — Pour aller plus loin : le 64 bits [30 min]{.points}

Fichier `fonction3-x64.asm` : trois fonctions d'un programme Windows **64 bits**, compilé avec `gcc` (MinGW) sans optimisation. Chaque ligne commence par son adresse.

::: info
En 64 bits, les registres s'appellent `rax`, `rbx`… `rsp`, `rbp`, et huit registres s'ajoutent : `r8` à `r15`. `eax` désigne toujours les 32 bits bas de `rax`, et `r8d` ceux de `r8`. Les arguments ne passent plus par la pile mais d'abord par des **registres**.
:::

Commencez par `sub_401550`. Dans quels registres arrivent ses trois arguments ? De quelle convention d'appel s'agit-il : celle de Windows ou celle de Linux ?

::: {.reponse lignes=2}
:::

Au début de chaque fonction, les registres d'arguments sont recopiés en `[rbp+arg_0]`, `[rbp+arg_8]`… Pourquoi, à votre avis ?

::: {.reponse lignes=2}
:::

Écrivez `sub_401550` en C, puis `sub_40158F`.

::: {.reponse lignes=12}
:::

Que fait `sub_4015B3` ? Combien de tours fait sa boucle, et que passe-t-elle à `printf` ?

::: {.reponse lignes=4}
:::

Quelle suite mathématique ce programme affiche-t-il ?

::: {.reponse lignes=2}
:::

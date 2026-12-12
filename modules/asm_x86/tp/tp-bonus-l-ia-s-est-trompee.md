---
title: "TP bonus — L'IA s'est trompée"
sous-titre: "Travaux pratiques"
version: "1.0"
numerotation: false
docx: true          # version Word à remplir et à rendre
---

::: objectifs
- Relire une explication d'assembleur **sans la croire sur parole**.
- Trouver une erreur précise et la **prouver** par une instruction du listing.
- Acquérir le réflexe de l'analyste : le décompilateur et l'IA proposent, c'est vous qui vérifiez.
:::

::: prerequis
Le cours et le TP 1. Le TP 2 aide pour les derniers exercices.
:::

# Règles du jeu

Pour chaque fonction, vous disposez de son listing, compilé par `gcc` en 32 bits sans optimisation, et d'une explication rédigée dans le style d'un assistant IA.

- **La plupart des explications contiennent une erreur**, parfois une seule ligne fausse au milieu de choses justes.
- **Au moins une explication est entièrement juste.** Ne cherchez pas une erreur à tout prix.
- Pour chacune : **où est l'erreur**, **quelle instruction la prouve**, et **quel est le C correct**. Si l'explication est juste, dites-le et justifiez-le.

::: info
Ces explications ont été **écrites pour l'exercice** : les erreurs sont volontaires, et les listings sont de vraies sorties de `gcc`. Vous pouvez soumettre les listings à une vraie IA : comparez sa réponse à la vôtre, et notez quand elle se trompe.
:::


# Exercice 1 — `raz`

::: bloc
```nasm
raz:
    push  ebp
    mov   ebp, esp
    mov   eax, dword ptr [ebp+8]
    mov   dword ptr [eax], 0
    nop
    pop   ebp
    ret
```

**Explication proposée :**

> La fonction reçoit un entier, met 0 dans `eax` et le renvoie. C'est une fonction qui renvoie toujours 0 :
> 
> ```c
> int raz(int p) { return 0; }
> ```
:::

Où est l'erreur ? Citez l'instruction qui la prouve, puis écrivez le C correct.

::: {.reponse lignes=6}
:::


# Exercice 2 — `second`

::: bloc
```nasm
second:
    push  ebp
    mov   ebp, esp
    mov   eax, dword ptr [ebp+8]
    mov   eax, dword ptr [eax+4]
    pop   ebp
    ret
```

**Explication proposée :**

> Le premier argument est l'adresse d'un tableau d'entiers. La fonction renvoie la case d'indice 4 :
> 
> ```c
> int second(int *t) { return t[4]; }
> ```
:::

Où est l'erreur ? Citez l'instruction qui la prouve, puis écrivez le C correct.

::: {.reponse lignes=6}
:::


# Exercice 3 — `borne`

::: bloc
```nasm
borne:
    push  ebp
    mov   ebp, esp
    mov   eax, dword ptr [ebp+8]
    cmp   eax, dword ptr [ebp+12]
    jle   .L5
    mov   eax, dword ptr [ebp+12]
    jmp   .L6
.L5:
    mov   eax, dword ptr [ebp+8]
.L6:
    pop   ebp
    ret
```

**Explication proposée :**

> La fonction compare `x` à `max`. Le saut `jle` est pris si `x <= max` : dans ce cas, elle renvoie `max`. Sinon, elle renvoie `x`.
> 
> ```c
> int borne(int x, int max) { if (x <= max) return max; return x; }
> ```
:::

Où est l'erreur ? Citez l'instruction qui la prouve, puis écrivez le C correct.

::: {.reponse lignes=6}
:::


# Exercice 4 — `diff`

::: bloc
```nasm
diff:
    push  ebp
    mov   ebp, esp
    mov   eax, dword ptr [ebp+8]
    sub   eax, dword ptr [ebp+12]
    pop   ebp
    ret
```

**Explication proposée :**

> La fonction soustrait ses deux arguments et renvoie le résultat :
> 
> ```c
> int diff(int a, int b) { return b - a; }
> ```
:::

Où est l'erreur ? Citez l'instruction qui la prouve, puis écrivez le C correct.

::: {.reponse lignes=6}
:::


# Exercice 5 — `plafond`

::: bloc
```nasm
plafond:
    push  ebp
    mov   ebp, esp
    cmp   dword ptr [ebp+8], 100
    jbe   .L10
    mov   eax, 100
    jmp   .L11
.L10:
    mov   eax, dword ptr [ebp+8]
.L11:
    pop   ebp
    ret
```

**Explication proposée :**

> La fonction limite un entier signé à 100. Si `x` dépasse 100, elle renvoie 100 ; un `x` négatif, en revanche, est renvoyé tel quel :
> 
> ```c
> int plafond(int x) { if (x > 100) return 100; return x; }
> ```
:::

Où est l'erreur ? Citez l'instruction qui la prouve, puis écrivez le C correct.

::: {.reponse lignes=6}
:::


# Exercice 6 — `premier`

::: bloc
```nasm
premier:
    push  ebp
    mov   ebp, esp
    mov   eax, dword ptr [ebp+8]
    movzx eax, byte ptr [eax]
    movsx eax, al
    pop   ebp
    ret
```

**Explication proposée :**

> La fonction reçoit l'adresse d'un tableau d'`int` et renvoie son premier élément :
> 
> ```c
> int premier(int *t) { return t[0]; }
> ```
:::

Où est l'erreur ? Citez l'instruction qui la prouve, puis écrivez le C correct.

::: {.reponse lignes=6}
:::


# Exercice 7 — `saisie`

::: bloc
```nasm
saisie:
    push  ebp
    mov   ebp, esp
    sub   esp, 4
    lea   eax, [ebp-4]
    push  eax
    call  lire
    add   esp, 4
    mov   eax, dword ptr [ebp-4]
    leave
    ret
```

**Explication proposée :**

> La fonction déclare une variable locale `n`, la passe à `lire` sans l'avoir initialisée, puis la renvoie. C'est un bug : `lire` reçoit une valeur aléatoire.
> 
> ```c
> int saisie(void) { int n; lire(n); return n; }
> ```
:::

Où est l'erreur ? Citez l'instruction qui la prouve, puis écrivez le C correct.

::: {.reponse lignes=6}
:::


# Exercice 8 — `appel`

::: bloc
```nasm
appel:
    push  ebp
    mov   ebp, esp
    push  7
    push  2
    push  dword ptr [ebp+8]
    call  g
    add   esp, 12
    leave
    ret
```

**Explication proposée :**

> La fonction appelle `g` avec trois arguments et renvoie son résultat. Ils sont empilés dans l'ordre, 7, puis 2, puis `x` :
> 
> ```c
> int appel(int x) { return g(7, 2, x); }
> ```
:::

Où est l'erreur ? Citez l'instruction qui la prouve, puis écrivez le C correct.

::: {.reponse lignes=6}
:::


# Exercice 9 — `moitie`

::: bloc
```nasm
moitie:
    push  ebp
    mov   ebp, esp
    mov   eax, dword ptr [ebp+8]
    shr   eax
    pop   ebp
    ret
```

**Explication proposée :**

> La fonction divise un `int` par 2 grâce à un décalage d'un bit vers la droite :
> 
> ```c
> int moitie(int x) { return x / 2; }
> ```
:::

Où est l'erreur ? Citez l'instruction qui la prouve, puis écrivez le C correct.

::: {.reponse lignes=6}
:::


# Exercice 10 — `reste`

::: bloc
```nasm
reste:
    push  ebp
    mov   ebp, esp
    mov   eax, dword ptr [ebp+8]
    mov   edx, 0
    div   dword ptr [ebp+12]
    mov   eax, edx
    pop   ebp
    ret
```

**Explication proposée :**

> Division non signée : `edx` est mis à zéro, puis `div` divise `edx:eax` par `b`. La fonction renvoie le quotient :
> 
> ```c
> unsigned reste(unsigned a, unsigned b) { return a / b; }
> ```
:::

Où est l'erreur ? Citez l'instruction qui la prouve, puis écrivez le C correct.

::: {.reponse lignes=6}
:::


# Exercice 11 — `somme`

::: bloc
```nasm
somme:
    push  ebp
    mov   ebp, esp
    sub   esp, 8
    mov   dword ptr [ebp-4], 0
    mov   dword ptr [ebp-8], 0
    jmp   .L23
.L24:
    mov   eax, dword ptr [ebp-8]
    add   dword ptr [ebp-4], eax
    add   dword ptr [ebp-8], 1
.L23:
    mov   eax, dword ptr [ebp-8]
    cmp   eax, dword ptr [ebp+8]
    jle   .L24
    mov   eax, dword ptr [ebp-4]
    leave
    ret
```

**Explication proposée :**

> La boucle parcourt `i` de 0 à `n - 1` et additionne : la fonction renvoie 0 + 1 + … + (n - 1).
> 
> ```c
> int somme(int n) { int s = 0; for (int i = 0; i < n; i++) s += i; return s; }
> ```
:::

Où est l'erreur ? Citez l'instruction qui la prouve, puis écrivez le C correct.

::: {.reponse lignes=6}
:::


# Exercice 12 — `compte`

::: bloc
```nasm
compte:
    push  ebp
    mov   ebp, esp
    sub   esp, 12
    mov   eax, dword ptr [ebp+12]
    mov   byte ptr [ebp-12], al
    mov   dword ptr [ebp-4], 0
    mov   dword ptr [ebp-8], 0
    jmp   .L27
.L29:
    mov   edx, dword ptr [ebp-8]
    mov   eax, dword ptr [ebp+8]
    add   eax, edx
    movzx eax, byte ptr [eax]
    cmp   byte ptr [ebp-12], al
    jne   .L28
    add   dword ptr [ebp-4], 1
.L28:
    add   dword ptr [ebp-8], 1
.L27:
    mov   edx, dword ptr [ebp-8]
    mov   eax, dword ptr [ebp+8]
    add   eax, edx
    movzx eax, byte ptr [eax]
    test  al, al
    jne   .L29
    mov   eax, dword ptr [ebp-4]
    leave
    ret
```

**Explication proposée :**

> La fonction parcourt la chaîne `s` jusqu'à son `'\0'` final et compte combien de fois elle contient le caractère `c` :
> 
> ```c
> int compte(const char *s, char c)
> {
>     int n = 0;
>     for (int i = 0; s[i] != '\0'; i++)
>         if (s[i] == c)
>             n++;
>     return n;
> }
> ```
:::

Où est l'erreur ? Citez l'instruction qui la prouve, puis écrivez le C correct.

::: {.reponse lignes=6}
:::


# Synthèse — Votre liste de vérification

Les erreurs de ces exercices se ressemblent. Écrivez la liste des **vérifications** que vous ferez désormais avant de croire une explication d'assembleur, qu'elle vienne d'une IA, d'un décompilateur ou d'un camarade.

::: {.reponse lignes=8}
:::

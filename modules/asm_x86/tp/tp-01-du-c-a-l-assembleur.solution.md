---
title: "TP 1 — Du C à l'assembleur"
sous-titre: "Corrigé"
version: "1.0"
numerotation: false
---

::: info
Corrigé **formateur**. Les listings sont des sorties réelles de `gcc -m32 -O0 -masm=intel` (gcc 11), étiquettes renommées. Durée indicative : 2h30 à 3h, soit deux créneaux. Les exercices 1 à 5 peuvent être donnés avant le cours si l'on masque les parties « En assembleur ».
:::

# Exercice 1 — Les types et leur taille

## En C

**Types de base et tailles en 32 bits.**

| Type C | Taille (octets) | Ce qu'on y range |
|---|---|---|
| `char` | 1 | un caractère, en réalité un petit entier |
| `short` | 2 | un entier court |
| `int` | 4 | un entier |
| `long` | 4 | un entier (même taille qu'`int` en 32 bits) |
| `long long` | 8 | un grand entier |
| `float` | 4 | un nombre à virgule flottante |
| `double` | 8 | un nombre à virgule flottante, plus précis |

`signed` et `unsigned` changent la lecture d'un entier, pas sa taille : c'est l'exercice 2. `void` n'a pas de valeur, donc pas de taille utile. La taille d'un pointeur est demandée à l'exercice 4.

**Opérateur.** `sizeof` : `sizeof(int)`, `sizeof tab`.

::: astuce
À dire en correction : la norme C ne fixe que des tailles minimales. En 64 bits, un pointeur fait 8 octets, `int` reste à 4, et `long` vaut 8 sous Linux mais 4 sous Windows.
:::

## En assembleur

**Registres généraux.** `eax`, `ebx`, `ecx`, `edx`, `esi`, `edi`, `ebp`, `esp`.

**`al`.** 8 bits (1 octet). `al` est l'octet de poids faible de `ax` (16 bits), lui-même la moitié basse de `eax` (32 bits) : c'est le même registre, vu sur trois tailles.

**`eax = 0x12345678`.** `ax = 0x5678`, `ah = 0x56`, `al = 0x78`.

| Instruction | Type C probable |
|---|---|
| `mov byte ptr [ebp-1], 41h` | `char` (ici `'A'`) |
| `mov dword ptr [ebp-8], 0` | `int` (ou pointeur mis à `NULL`) |
| `mov word ptr [ebp-4], 0FFFFh` | `short` (`-1`) ou `unsigned short` (`65535`) |

# Exercice 2 — Entiers signés et non signés

## En C

**Bit de signe.** Le bit de poids fort (bit 31 d'un `int`). Les négatifs sont codés en **complément à deux** : `-x` s'obtient en inversant tous les bits de `x` puis en ajoutant 1.

**`signed` / `unsigned`.** Mêmes 32 bits, interprétés différemment. `signed int` : de −2 147 483 648 à 2 147 483 647 (−2³¹ à 2³¹ − 1). `unsigned int` : de 0 à 4 294 967 295 (2³² − 1).

**`-1`.** `0xFFFFFFFF`.

**`c++`.** `c` vaut `0` : un `unsigned char` va de 0 à 255, et 255 + 1 = 256 = `0x100` ne tient pas sur 8 bits. Seul l'octet de poids faible est conservé (calcul modulo 256).

## En assembleur

| Saut | Pris ? | Pourquoi |
|---|---|---|
| `jg plus_grand` | non | en signé, `0xFFFFFFFF` vaut −1, et −1 n'est pas plus grand que 1 |
| `ja plus_grand` | oui | en non signé, `0xFFFFFFFF` vaut 4 294 967 295 |

**`jb`.** *Below* : comparaison **non signée**. Les variables sont des `unsigned` (ou des tailles, des indices, des adresses). Avec des `int`, le compilateur aurait produit `jl`.

::: astuce
Lien avec la sécurité : un contrôle de taille écrit avec une variable signée (`if (taille > MAX) erreur`) laisse passer −1, qui devient ensuite une taille gigantesque pour `memcpy`. C'est une famille classique de vulnérabilités.
:::

# Exercice 3 — Mémoire, tableaux et *little-endian*

## En C

| Adresse | Code en C | Valeur |
|---|---|---|
| `0x42100` | `tab[0]` | `'a'` (`0x61`) |
| `0x42101` | `tab[1]` | `'b'` |
| `0x42102` | `tab[2]` | `'c'` |
| `0x42103` | `tab[3]` | `'d'` |
| … | … | … |
| `0x42113` | `tab[19]` | `'t'` (`0x74`) |

L'adresse de `tab[19]` est `0x42100 + 19 = 0x42100 + 0x13 = 0x42113`.

**`printf("%s", tab)`.** Non : les 20 lettres remplissent les 20 cases, il n'y a **pas de place pour le `'\0'` final**. `printf` continuera à lire la mémoire après le tableau jusqu'à rencontrer un octet nul. Il aurait fallu `char tab[21]`.

**Par mots de 4 octets.**

| Adresse | Octets en mémoire | Valeur de l'entier lu |
|---|---|---|
| `0x42100` | `61 62 63 64` | `0x64636261` (« dcba ») |
| `0x42104` | `65 66 67 68` | `0x68676665` (« hgfe ») |
| `0x42108` | `69 6A 6B 6C` | `0x6C6B6A69` (« lkji ») |
| `0x4210C` | `6D 6E 6F 70` | `0x706F6E6D` (« ponm ») |
| `0x42110` | `71 72 73 74` | `0x74737271` (« tsrq ») |

La mémoire n'a pas changé : c'est la **lecture** d'un entier de 4 octets qui place l'octet de l'adresse la plus basse en poids faible.

**`int t[5]` à `0x42200`.** `t[3]` est à `0x42200 + 3 × 4 = 0x4220C`. En général : adresse de `t[i]` = adresse de `t` + `i × sizeof(int)`.

## En assembleur

| Instruction | Équivalent C | Type d'une case |
|---|---|---|
| `mov byte ptr [edi+ecx], 0AFh` | `tab[i] = 0xAF;` | `char` (1 octet) |
| `mov dword ptr [edi+ecx*4], 0AFh` | `t[i] = 0xAF;` | `int` (4 octets) |

**`mov dword ptr [eax], 53494541h`.** Écrit l'entier `0x53494541` sur 4 octets à l'adresse contenue dans `eax` : en C, `*p = 0x53494541;` avec `int *p`. En *little-endian*, les octets écrits sont, dans l'ordre des adresses croissantes : `41 45 49 53`, soit la chaîne **« AEIS »**. Les caractères apparaissent à l'envers dans la constante : pour écrire « ESIE », il aurait fallu `45495345h`.

::: astuce
C'est ainsi que les compilateurs (et les codes malveillants, pour cacher leurs chaînes) initialisent de petites chaînes sur la pile : par paquets de 4 octets, constantes « à l'envers ».
:::

# Exercice 4 — Les pointeurs

## En C

**Valeur de `a`.** 7. `p` est une variable qui contient **l'adresse** de `a` ; `&a` est cette adresse ; `*p` est la **case pointée**, c'est-à-dire `a` elle-même. Écrire dans `*p` modifie donc `a`.

**Taille.** 4 octets en 32 bits, quel que soit le type pointé : une adresse est toujours une adresse.

## En assembleur

**Emplacements.** `a` est en `[ebp-8]`, `p` en `[ebp-4]` : deux variables locales.

| Ligne de C | Instructions |
|---|---|
| `int a = 5;` | (1) |
| `int *p = &a;` | (2) et (3) |
| `*p = 7;` | (4) et (5) |

**`mov` / `lea`.** `mov eax, [ebp-8]` copie dans `eax` le **contenu** de la case : `eax = a`. `lea eax, [ebp-8]` calcule l'**adresse** de la case sans lire la mémoire : `eax = &a`. Le `mov` avec crochets correspond à l'étoile `*` (déréférencement), `lea` à l'esperluette `&`.

**`0x1337` dans `edx`.** `mov edx, 1337h`

**`esi` à l'adresse `0x1000`.**

```nasm
mov  [1000h], esi
```

ou, en passant par un registre :

```nasm
mov  edi, 1000h
mov  [edi], esi
```

En C : `*(int *)0x1000 = x;`

# Exercice 5 — Les chaînes de caractères

## En C

**Fin de chaîne.** Par le caractère nul `'\0'` : un octet à 0.

**Hexadécimal.** `"ESIEA"` = `45 53 49 45 41` ; `"esiea"` = `65 73 69 65 61`. En mémoire : **6 octets** (5 lettres et le `00` final).

**Majuscule vers minuscule.** Ajouter `0x20` (32) : `'A'` = `0x41`, `'a'` = `0x61`. Cela revient à mettre à 1 le bit 5.

| Fonction | Ce qu'elle fait | Valeur de retour |
|---|---|---|
| `strlen(s)` | compte les caractères avant le `'\0'` | la longueur |
| `strcpy(dst, src)` | copie `src` dans `dst`, `'\0'` compris | `dst` |
| `strcat(dst, src)` | ajoute `src` à la fin de `dst` | `dst` |
| `strcmp(a, b)` | compare deux chaînes | 0 si égales, négatif ou positif sinon |
| `memcpy(dst, src, n)` | copie `n` octets | `dst` |
| `memcmp(a, b, n)` | compare `n` octets | 0 si identiques |
| `atoi(s)` | convertit une chaîne en entier | l'entier (0 si la conversion échoue) |
| `scanf(format, …)` | lit des valeurs au clavier selon un format | le nombre de valeurs lues |
| `fgetc(f)` | lit un caractère dans un fichier | le caractère, ou `EOF` |
| `malloc(n)` / `free(p)` | réserve `n` octets sur le tas / les libère | l'adresse du bloc, ou `NULL` / rien |
| `rand()` / `srand(g)` | nombre pseudo-aléatoire / initialise le générateur | entier entre 0 et `RAND_MAX` / rien |

**`strcpy`, `scanf("%s")`.** Elles ne connaissent pas la taille du tampon de destination : si la source est plus longue, elles écrivent au-delà (débordement de tampon). On leur préfère `strncpy`, `snprintf`, `fgets`.

::: astuce
`strcmp` renvoie **0 quand les chaînes sont égales** : en assembleur, un contrôle de mot de passe se lit `call strcmp` / `test eax, eax` / `jne mauvais`. À faire remarquer, on le retrouve dans le module de rétro-ingénierie. De même, `srand(time(NULL))` suivi de `rand()` est un motif à reconnaître.
:::

## En assembleur

**`mov esi, offset aEsiea`.** `esi` reçoit **l'adresse** de la chaîne (là où se trouve le `'E'`), pas ses caractères. En C : `char *s = "ESIEA";`.

**`'R'` vers `'r'`.**

```nasm
mov  al, 52h      ; 'R'
add  al, 20h      ; 'r' = 0x72
```

`or al, 20h` convient aussi.

**Les trois instructions.** Elles lisent le premier caractère de la chaîne dans `al`, le passent en minuscule, et le réécrivent : `s[0] = s[0] | 0x20;`. La chaîne devient « eSIEA ». Le `char` est dans `al`, registre de 8 bits.

# Exercice 6 — Les calculs

## Du C vers l'assembleur

| En C | En assembleur |
|---|---|
| `a = 4 + 9;` | `mov eax, 4` puis `add eax, 9` |
| `a = 5 - 3;` | `mov eax, 5` puis `sub eax, 3` |
| `a = 2 * 10;` | `mov eax, 2` puis `imul eax, 10` |
| `i++;` puis `i--;` | `inc ecx` puis `dec ecx` (ou `add ecx, 1` / `sub ecx, 1`) |
| `a = 0;` | `xor eax, eax` |

Pour la multiplication, `mov eax, 2` / `mov ecx, 10` / `mul ecx` est aussi juste : le résultat est alors dans `edx:eax`.

::: astuce
Un vrai compilateur calcule lui-même les constantes : `a = 4 + 9;` donne directement `mov eax, 13`. À montrer sur Compiler Explorer.
:::

## De l'assembleur vers le C

**`xor eax, eax`.** Met `eax` à zéro (un nombre « ou exclusif » lui-même donne toujours 0). L'instruction tient sur 2 octets, contre 5 pour `mov eax, 0`.

**`div bl`.** Division **non signée** de `ax` par `bl`. Quotient dans `al` : 5 ; reste dans `ah` : 0.

**La fonction `f`.** `cdq` étend le signe de `eax` dans `edx`, `idiv` divise `edx:eax` par `b` : quotient dans `eax`, **reste dans `edx`**. Le `mov eax, edx` renvoie le reste : `return a % b;`.

**Le calcul.** `eax = 3` ; `ecx = 3` ; `ecx = 3 << 4 = 48` ; `ecx = 48 − 3 = 45` ; `eax = 4`. À la fin : **`eax = 4`, `ecx = 45`** (`0x2D`). Le couple `shl` / `sub` calcule `3 × 15`.

# Exercice 7 — Conditions et boucles

## En C

```c
int max(int a, int b)
{
    if (a > b)
        return a;
    else
        return b;
}
```

## En assembleur

**`if … else`.** Une comparaison (`cmp`, ou `test`) qui positionne les drapeaux, suivie d'un **saut conditionnel** (`je`, `jne`, `jl`…) qui les lit ; un `jmp` saute par-dessus le bloc `else`.

| Saut | Synonyme | Saute si… | Signé ou non signé ? |
|---|---|---|---|
| `jz` | `je` | `a == b` (ZF = 1) | les deux |
| `jnz` | `jne` | `a != b` (ZF = 0) | les deux |
| `jb` | `jnae` | `a < b` | non signé |
| `ja` | `jnbe` | `a > b` | non signé |
| `jl` | `jnge` | `a < b` | signé |
| `jg` | `jnle` | `a > b` | signé |

**`max` annotée.**

```nasm
    mov  eax, [ebp+8]      ; eax = a
    cmp  eax, [ebp+12]     ; compare a et b
    jle  sinon             ; si a <= b : aller au else
    mov  eax, [ebp+8]      ; return a
    jmp  fin               ; saute le else
sinon:
    mov  eax, [ebp+12]     ; return b
fin:
    pop  ebp               ; épilogue
    ret
```

Le compilateur **inverse la condition** : il saute par-dessus le bloc du `if` quand la condition est fausse. `a > b` faux, c'est `a <= b`, d'où `jle`. Le saut est signé car `a` et `b` sont des `int`.

**La boucle.**

```c
int i = 0;
while (i < 10)      /* ou : for (i = 0; i < 10; i++) ; */
    i++;
```

`i <= 9` et `i < 10` sont équivalents : on retrouve **un** C possible, pas forcément celui d'origine. On reconnaît une boucle à un **saut vers l'arrière** : le `jle corps` remonte dans le code.

# Exercice 8 — La pile et les fonctions

## En C

**Zones.** Les variables locales sont sur la **pile** ; un bloc obtenu avec `malloc` est sur le **tas**.

**Le tas.** Pour les données dont la taille n'est connue qu'à l'exécution, ou qui doivent survivre à la fonction qui les crée : la pile est libérée à chaque retour de fonction, le tas seulement par `free`.

**La pile.** Une liste **LIFO** (*last in, first out*) : dernier entré, premier sorti.

## En assembleur

**Instructions.** `push` empile : `esp` diminue de 4, puis la valeur est écrite en `[esp]`. `pop` dépile : la valeur est lue en `[esp]`, puis `esp` augmente de 4. On peut aussi réserver ou libérer de la place directement avec `sub esp, N` et `add esp, N`.

**`esp`, `ebp`.** `esp` (*stack pointer*) contient l'adresse du **sommet** de la pile ; il bouge à chaque `push`, `pop`, `call` et `ret`. `ebp` (*base pointer*) contient l'adresse de **base de la frame** de la fonction en cours ; il ne bouge pas pendant la fonction et sert de repère fixe pour atteindre arguments et variables locales.

**Frame.** La portion de pile qui appartient à un appel de fonction : ses arguments, l'adresse de retour, l'ancien `ebp` sauvegardé et ses variables locales.

**Appel.** `call` : 1) empile l'adresse de retour (celle de l'instruction qui suit le `call`) ; 2) place dans `eip` l'adresse de la fonction. `ret` fait l'inverse : il dépile l'adresse de retour dans `eip`.

| Emplacement | Contenu |
|---|---|
| `[ebp-4]` | 1re variable locale |
| `[ebp]` | `ebp` de la fonction appelante |
| `[ebp+4]` | adresse de retour |
| `[ebp+8]` | 1er argument |
| `[ebp+12]` | 2e argument |
| `[ebp+16]` | 3e argument |

**Conventions.** Dans les deux, les arguments sont passés **sur la pile, de droite à gauche**, et la valeur de retour est dans **`eax`**. En `cdecl`, c'est l'**appelant** qui retire les arguments de la pile (`add esp, N` après le `call`) ; en `stdcall`, c'est la fonction **appelée** (`ret N`). `stdcall` est la convention de l'API Windows.

**L'appel.**

```nasm
push 3               ; 2e argument
push 2               ; 1er argument
call addition
add  esp, 8          ; l'appelant retire les 2 arguments
mov  [ebp-4], eax    ; r = valeur de retour
```

# Exercice 9 — Synthèse : retrouver le C

## Fonction A

Un argument (`[ebp+8]`) et une variable locale (`[ebp-4]`). L'argument est additionné à un indice, puis on lit **un octet** à l'adresse obtenue : c'est un pointeur sur des caractères, `char *`.

```c
unsigned int longueur(const char *s)
{
    unsigned int n = 0;

    while (s[n] != '\0')
        n++;
    return n;
}
```

C'est **`strlen`**. Points à faire remarquer : `movzx eax, byte ptr [eax]` lit `s[n]` ; `test al, al` / `jne` teste `!= 0` ; le résultat est mis dans `eax` avant `leave` / `ret`.

## Fonction B

`[ebp+8]` : 1er argument, l'adresse d'un tableau ; `[ebp+12]` : 2e argument, le nombre d'éléments ; `[ebp-4]` : le total ; `[ebp-8]` : l'indice `i`. Le `*4` est la taille d'une case : c'est un tableau d'`int`.

```c
int somme(int *tab, int n)
{
    int total = 0;

    for (int i = 0; i < n; i++)
        total += tab[i];
    return total;
}
```

`lea edx, [eax*4]` calcule `i * 4`, ajouté à l'adresse du tableau : c'est l'adresse de `tab[i]`. Le `jl` (signé) montre que `i` et `n` sont des `int`.

# Notes pour le formateur

- **Pour aller plus loin.** Avec `unsigned int`, le `jle` de `max` devient `jbe`. En `-O2`, la fonction B n'a plus de prologue, lit ses arguments par `esp`, et l'indice `i` disparaît au profit d'un pointeur qui avance de 4 en 4 : le code est plus court mais ne se lit plus ligne à ligne, ce qui est précisément le message.
- **Compiler Explorer** demande un accès à Internet depuis la salle. Solution de repli : `gcc -m32 -O0 -masm=intel -fno-pic -fno-asynchronous-unwind-tables -S` sur une VM Linux ; `-S` fonctionne sans `gcc-multilib` tant que le fichier n'inclut pas d'en-tête de la bibliothèque standard.
- **Corrections par rapport au corrigé 2025** : l'adresse de `tab[19]` est `0x42113` (et non `0x42114`) ; le 4e mot se lit « ponm » (et non « opnm ») ; `mov esi, offset …` charge bien `esi` (et non `edi`) ; `div bl` donne 5, sans ambiguïté de base ; `jb` et `ja` sont précisés comme comparaisons **non signées** ; `mov [1000h], esi` est possible directement.
- **Question modifiée** : l'ancien `mov byte ptr [edi+ecx*4], 0AFh` (un octet écrit avec un pas de 4) menait à la conclusion discutable « tableau d'entiers ». Il est remplacé par deux instructions sans ambiguïté, `byte ptr [edi+ecx]` et `dword ptr [edi+ecx*4]`.

# Historique des versions

| Version | Date | Modifications |
|---|---|---|
| 1.0 | Décembre 2026 | Première version sous cette forme, refonte du TP 2025-2026 (`_old/TP 1.docx`) : passage au format Markdown ; chaque exercice confronte le C et l'assembleur ; ajout des entiers signés, des pointeurs, des boucles et d'une synthèse (deux fonctions à retrouver) ; erreurs du corrigé 2025 corrigées. |

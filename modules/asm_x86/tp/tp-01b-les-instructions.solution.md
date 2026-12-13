---
title: "TP 1B — Du C à l'assembleur : les instructions"
sous-titre: "Corrigé"
version: "1.0"
numerotation: false
---

::: info
Corrigé **formateur**. La correction à projeter est le deck `slides/tp-01b-les-instructions.solution.md`. Les réponses de la partie « Si vous avez fini », non corrigée en séance, sont à la fin.
:::

# Conduite de la séance (groupe de 60)

- **55 min de travail**, puis **25 min de correction projetée**, puis 10 min de questions. Annoncer l'heure de la correction dès le début : elle a lieu même si tout le monde n'a pas fini.
- **Point de synchronisation** : au bout de 25 minutes, la plupart doivent avoir commencé l'exercice 7. Les retardataires sautent alors à l'exercice suivant pour ne rien manquer de la correction.
- **Auto-correction** pendant la projection, d'une autre couleur : avec 60 étudiants, c'est la seule correction individuelle réaliste.
- **Questions** : faire répondre la salle (main levée, ou CTFd si les réponses courtes y sont saisies) avant d'afficher chaque diapo.
- **« Si vous avez fini »** occupe les plus rapides ; sa correction est ci-dessous, à remettre à la demande.

# Exercice 5 — Les chaînes de caractères

## En C

**Fin de chaîne.** Par le caractère nul `'\0'` : un octet à 0.

**Hexadécimal.** `"ESIEA"` = `45 53 49 45 41` ; `"esiea"` = `65 73 69 65 61`. En mémoire : **6 octets** (5 lettres et le `00` final).

**Majuscule vers minuscule.** Ajouter `0x20` (32) : `'A'` = `0x41`, `'a'` = `0x61`. Cela revient à mettre à 1 le bit 5.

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

**La fonction `f`.** `cdq` étend le signe de `eax` dans `edx`, `idiv` divise `edx:eax` par `b` : quotient dans `eax`, **reste dans `edx`**. Le `mov eax, edx` renvoie le reste : `return a % b;`.

**Le calcul.** `eax = 3` ; `ecx = 3` ; `ecx = 3 << 4 = 48` ; `ecx = 48 − 3 = 45` ; `eax = 4`. À la fin : **`eax = 4`, `ecx = 45`** (`0x2D`). Le couple `shl` / `sub` calcule `3 × 15`.

# Exercice 7 — Conditions et boucles

## La fonction `max`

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

## En assembleur

**Instructions.** `push` empile : `esp` diminue de 4, puis la valeur est écrite en `[esp]`. `pop` dépile : la valeur est lue en `[esp]`, puis `esp` augmente de 4. On peut aussi réserver ou libérer de la place directement avec `sub esp, N` et `add esp, N`.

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

# Si vous avez fini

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

## La division sur 8 bits

**`div bl`.** Division **non signée** de `ax` par `bl`. Quotient dans `al` : 5 ; reste dans `ah` : 0.


## La bibliothèque C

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

# Historique des versions

| Version | Date | Modifications |
|---|---|---|
| 1.0 | Décembre 2026 | Première version : le TP 1 découpé en deux séances de 1h30 (55 min de travail, 25 min de correction projetée), pour un groupe de 60 ; questions non essentielles reportées dans « Si vous avez fini ». |

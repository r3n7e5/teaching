---
title: "TP 2 — Lire une fonction"
sous-titre: "Corrigé"
version: "2.0"
numerotation: false
---

::: info
Corrigé **formateur**. Durée indicative : 2h à 2h30 ; l'exercice 5 est un bonus pour les plus rapides. Les listings fournis sont dans `assets/tp-02/` (copies de `_old/TP2.asm`, `TP3.asm` et `TP4.asm`).
:::

# Exercice 1 — Le squelette d'une fonction

**`push ebp` / `mov ebp, esp`.** C'est le **prologue**. `push ebp` sauvegarde la base de la frame de la fonction appelante ; `mov ebp, esp` fait du sommet de pile actuel la base de la nouvelle frame. Un `sub esp, N` suit souvent, pour réserver les variables locales.

**Fin de fonction.** C'est l'**épilogue** :

```nasm
mov     esp, ebp        ; libère les variables locales (absent s'il n'y en a pas)
pop     ebp             ; restaure la frame de la fonction appelante
retn                    ; dépile l'adresse de retour dans eip
```

Il remet la pile et `ebp` dans l'état où la fonction appelante les avait laissés, puis lui rend la main.

**`[ebp+arg_0]`.** `arg_0` vaut 8 : `[ebp+8]` est le **premier argument** de la fonction (`[ebp]` contient l'ancien `ebp`, `[ebp+4]` l'adresse de retour). L'instruction compare le premier argument à 0.

**Les trois instructions.** `push eax` empile l'argument (4) ; `call` appelle la fonction ; `add esp, 4` retire l'argument de la pile. En C : `sub_401000(4);`. C'est l'appelant qui nettoie la pile : convention **`cdecl`**.

# Exercice 2 — Une première fonction

**Arguments, variables locales.** Un seul argument : IDA ne déclare que `arg_0`, et un seul `push` précède l'appel récursif. Aucune variable locale : pas de `var_…`, pas de `sub esp, N`, et l'épilogue n'a pas de `mov esp, ebp`.

| Bloc | Exécuté si… | Valeur de `eax` en sortie |
|---|---|---|
| début → `loc_40100D` | l'argument vaut 0 | 0 (`xor eax, eax`) |
| `loc_40100D` → `loc_40101A` | l'argument vaut 1 | 1 |
| `loc_40101A` → `loc_40102D` | tous les autres cas | `sub_401000(n - 1) * n` |

**L'appel.** La fonction s'appelle **elle-même**, avec `n - 1` : c'est une fonction **récursive**. Les deux premiers blocs sont ses cas d'arrêt.

| Argument | 0 | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|---|
| Valeur renvoyée | 0 | 1 | 2 | 6 | 24 | 120 |

```c
int f(int n)
{
    if (n == 0)
        return 0;
    if (n == 1)
        return 1;
    return n * f(n - 1);
}
```

**Le calcul.** La **factorielle** : n! = n × (n − 1) × … × 1. L'erreur : par convention 0! = 1, or la fonction renvoie 0 pour 0. Le premier `if` aurait dû renvoyer 1 (ou disparaître, avec un test `n <= 1`).

::: astuce
Deux points à faire remarquer en correction. La valeur de retour de l'appel récursif arrive dans `eax`, et `imul eax, [ebp+arg_0]` la multiplie aussitôt par `n` : le résultat est déjà dans le bon registre pour le `retn`. Et le listing ne dit rien du nom de la fonction ni de l'intention du programmeur : on ne retrouve le « bug » qu'en calculant.
:::

# Exercice 3 — Une boucle et un tableau

**Taille réservée.** `sub esp, 198h` : `0x198` = **408 octets**.

**La boucle.** Le saut vers l'arrière est le `jmp short loc_40101F`, à la fin du corps.

| Partie de la boucle | Adresses ou instructions | En C |
|---|---|---|
| Initialisation | `mov [ebp+var_198], 0` puis `jmp` vers le test | `i = 0` |
| Test | `loc_40102E` : `cmp [ebp+var_198], 64h` / `jnb` | `i < 100` |
| Corps | les trois `mov` avant `jmp short loc_40101F` | `tab[i] = i;` |
| Incrément | `loc_40101F` : `mov` / `add eax, 1` / `mov` | `i++` |

C'est la forme d'un `for` : l'incrément est placé avant le test, et l'initialisation saute directement au test.

**`jnb`.** *Not below* : comparaison **non signée**, donc `var_198` est un `unsigned int`. On sort de la boucle quand `i >= 100` (`64h` = 100) : la boucle tourne tant que `i < 100`.

**`mov [ebp+ecx*4+var_194], edx`.** `ecx` et `edx` valent tous deux `i`. L'adresse est `ebp - 0x194 + i * 4` : la case `i` d'un tableau d'éléments de 4 octets qui commence en `var_194`. L'instruction fait `tab[i] = i;`. Taille du tableau : 408 − 4 (`var_198`) − 4 (`var_4`) = **400 octets**, soit **100 `int`**. Le tableau occupe de `ebp-0x194` à `ebp-5`, juste avant le *cookie*.

```c
void remplir(void)
{
    int tab[100];
    unsigned int i;

    for (i = 0; i < 100; i++)
        tab[i] = i;
}
```

La fonction ne renvoie rien d'utile (`void`) : `eax` n'est pas préparé avant le `retn`.

***Security cookie*.** C'est un **canari** de pile (option `/GS` de Visual Studio, équivalent de `-fstack-protector` pour `gcc`). Une valeur secrète est placée entre les variables locales et l'adresse de retour. Un **débordement de tampon** qui écrit au-delà du tableau pour atteindre l'adresse de retour écrase d'abord cette valeur : la vérification avant le `retn` le détecte et arrête le programme. Le compilateur l'a ajoutée ici parce que la fonction contient un tableau.

::: astuce
Le cookie est combiné à `ebp` par un `xor` avant d'être rangé, et de nouveau avant d'être vérifié : une illustration de la réversibilité du `xor` vue en cours.
:::

# Exercice 4 — Fabriquer ses propres listings

**Exemple de fonction.**

```c
int main(void)
{
    int a = 0x10;
    a = a + 0x10;
    return 0;
}
```

**Ligne de commande.** L'option est `-S` :

```bash
gcc -m32 -O0 -masm=intel -fno-pic -fno-asynchronous-unwind-tables -S test.c -o test.s
```

- `-S` : s'arrêter après la génération de l'assembleur ;
- `-m32` : cible 32 bits ;
- `-masm=intel` : syntaxe Intel (AT&T par défaut) ;
- `-O0` : sans optimisation (c'est la valeur par défaut).

**Résultat pour l'exemple** (gcc 11) :

```nasm
main:
        push    ebp
        mov     ebp, esp
        sub     esp, 16
        mov     DWORD PTR [ebp-4], 16
        add     DWORD PTR [ebp-4], 16
        mov     eax, 0
        leave
        ret
```

**Différences de style entre `gcc` et IDA / Visual Studio.**

- `leave` au lieu de `mov esp, ebp` / `pop ebp` ; `ret` au lieu de `retn` ;
- les décalages sont écrits en clair (`[ebp-4]`) au lieu d'être nommés (`var_4`), et la taille est toujours précisée (`DWORD PTR`) ;
- les constantes sont en décimal (`16`) et non en hexadécimal (`10h`) ;
- les étiquettes s'appellent `.L2`, `.L3` au lieu de `loc_…`, et les fonctions gardent leur nom ;
- `gcc` réserve 16 octets pour une seule variable (alignement de la pile) et écrit `mov eax, 0` là où Visual Studio écrit `xor eax, eax`.

**Avec `-O2`.** Le prologue disparaît : plus de `push ebp`, les arguments sont lus par rapport à `esp` (`[esp+4]`). Les variables locales vivent dans les registres et non plus sur la pile. Les calculs inutiles sont supprimés : le `main` de l'exemple se réduit à `xor eax, eax` / `ret`, puisque `a` ne sert à rien. Une boucle sur un tableau perd son indice au profit d'un pointeur qui avance de 4 en 4, et une fonction récursive simple comme la factorielle est transformée en boucle.

::: astuce
Message à faire passer : un programme réel est compilé avec optimisation. Le code est plus court mais ne se lit plus ligne à ligne ; la méthode reste la même (arguments, appels, sauts, valeur de retour), et c'est là que le décompilateur devient utile.
:::

# Exercice 5 — Pour aller plus loin : le 64 bits

**Registres d'arguments.** `ecx`, `edx` et `r8d` : ce sont les trois premiers registres de la convention **Windows x64** (`rcx`, `rdx`, `r8`, `r9`, puis la pile). Sous Linux, on aurait vu `edi`, `esi`, `edx`.

**Recopie en `[rbp+arg_…]`.** Le programme est compilé sans optimisation : le compilateur range chaque argument en mémoire pour le traiter comme une variable ordinaire. La convention Windows réserve d'ailleurs sur la pile, avant chaque appel, 32 octets pour cela (*shadow space*) : c'est l'origine des `sub rsp, 20h`.

**`sub_401550` et `sub_40158F`.**

```c
int suite(int n, int a, int b)       /* sub_401550 */
{
    if (n == 0)
        return b;
    return suite(n - 1, b, a + b);
}

int f(int n)                         /* sub_40158F */
{
    return suite(n, 1, 0);
}
```

Dans `sub_401550`, `lea ecx, [rdx+rax]` calcule `b + a` : un `lea` utilisé comme addition. Les registres sont ensuite chargés pour l'appel récursif : `ecx = n - 1`, `edx = b`, `r8d = a + b`.

**`sub_4015B3`.** C'est la fonction `main` (elle reçoit `argc` dans `ecx` et `argv` dans `rdx`). L'appel à `sub_4016C0` est l'initialisation ajoutée par MinGW (`__main`), à ignorer. La boucle fait **100 tours**, de `i = 0` à `i = 99` (`cmp [rbp+var_4], 63h` / `jle`), et appelle à chaque tour :

```c
for (i = 0; i <= 99; i++)
    printf("%d = %x\n", i, f(i));
```

Les arguments de `printf` sont dans `rcx` (le format), `edx` (`i`) et `r8d` (`f(i)`).

**La suite.** La **suite de Fibonacci** : 0, 1, 1, 2, 3, 5, 8, 13… affichée en hexadécimal, sous une forme récursive terminale. À partir de `f(48)`, le résultat ne tient plus sur 32 bits : les valeurs affichées sont tronquées.

# Notes pour le formateur

- **Listing de l'exercice 2.** Le sujet 2025 (`_old/TP 2.docx`) remplaçait à la main le `xor eax, eax` du premier bloc par `mov eax, 1` pour obtenir une factorielle exacte, sans corriger les adresses (l'instruction fait 5 octets au lieu de 2). Le listing fourni est désormais celui d'IDA, sans retouche (`_old/TP2.asm`), et le cas `f(0) = 0` devient une question.
- **Exercices 3 et 5.** `_old/TP3.asm` et `_old/TP4.asm` existaient sans sujet associé : ils sont intégrés ici. À retirer si le TP est trop long pour la séance.
- **Exercice 4.** Vérifié avec gcc 11 sous Ubuntu 22.04 : sans `-fno-pic`, le listing contient un appel à `__x86.get_pc_thunk.ax` et les accès mémoire sont écrits `-4[ebp]`, ce qui déroute les étudiants. `-S` fonctionne sans `gcc-multilib` tant que le fichier n'inclut aucun en-tête de la bibliothèque standard.

# Historique des versions

| Version | Date | Modifications |
|---|---|---|
| 2.0 | Décembre 2026 | Refonte pour 2026-2027 : passage au format Markdown ; méthode de lecture et légende des listings IDA ; exercice 2 guidé pas à pas, sur le listing d'origine ; ajout de l'exercice 3 (boucle, tableau, canari de pile) et du bonus 64 bits ; options `gcc` complétées. |
| 1.0 | 2025-2026 | Version d'origine (`_old/TP 2.docx`). |

---
title: "TP 1A — Du C à l'assembleur : les données"
sous-titre: "Corrigé"
version: "1.0"
numerotation: false
---

::: info
Corrigé **formateur**. La correction à projeter est le deck `slides/tp-01a-les-donnees.solution.md`. Les réponses de la partie « Si vous avez fini », non corrigée en séance, sont à la fin.
:::

# Conduite de la séance (groupe de 60)

- **55 min de travail**, puis **25 min de correction projetée**, puis 10 min de questions. Annoncer l'heure de la correction dès le début : elle a lieu même si tout le monde n'a pas fini.
- **Point de synchronisation** : au bout de 25 minutes, la plupart doivent avoir commencé l'exercice 3. Les retardataires sautent alors à l'exercice suivant pour ne rien manquer de la correction.
- **Auto-correction** pendant la projection, d'une autre couleur : avec 60 étudiants, c'est la seule correction individuelle réaliste.
- **Questions** : faire répondre la salle (main levée, ou CTFd si les réponses courtes y sont saisies) avant d'afficher chaque diapo.
- **« Si vous avez fini »** occupe les plus rapides ; sa correction est ci-dessous, à remettre à la demande.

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

# Si vous avez fini

**Registres généraux.** `eax`, `ebx`, `ecx`, `edx`, `esi`, `edi`, `ebp`, `esp`.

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

# Historique des versions

| Version | Date | Modifications |
|---|---|---|
| 1.0 | Décembre 2026 | Première version : le TP 1 découpé en deux séances de 1h30 (55 min de travail, 25 min de correction projetée), pour un groupe de 60 ; questions non essentielles reportées dans « Si vous avez fini ». |

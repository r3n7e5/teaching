---
title: "TP 1A — Premiers pas dans IDA"
sous-titre: "Corrigé"
version: "1.0"
numerotation: false
---

::: info
Corrigé **formateur**. Adresses relevées sur les binaires fournis (`assets/tp-01a/`), qui n'utilisent pas l'ASLR : elles sont identiques dans IDA et au débogueur, à chaque lancement. La démonstration de la partie guidée suit le deck `slides/02-reverser-exo2.md` ; la correction de la partie autonome, le deck `slides/tp-01a-premiers-pas.solution.md`.
:::

# Les deux binaires

| | `exo2.exe` | `EZ.exe` |
|---|---|---|
| Compilateur | Visual Studio 2012 (éditeur de liens 11.0) | TDM-GCC 5.1.0 (MinGW, 32 bits) |
| Optimisation | non | **oui** (`-O2` probable) : fonctions intégrées, `switch` en table de sauts |
| Bibliothèque C | `MSVCR110.dll` : **à installer** (Visual C++ 2012 Redistributable, x86) | `msvcrt.dll`, présente sur tout Windows |
| ASLR | non : `ImageBase` 0x400000 fixe | non |
| Entrée | **argument** de la ligne de commande | **clavier** (`fgets`) |
| Pile réservée | 1 Mo : avant l'exécutable, comme sur le schéma du cours | 2 Mo : **après** l'exécutable |

# Partie guidée — exo2.exe

**Étape 1.** Sans argument, avec 13 ou avec 0 : `usage: 1 arg (<=12)`. Avec 5 : `120`. Le programme calcule la factorielle de son argument, entre 1 et 12.

**Étape 2.** IDA reconnaît un *Portable executable for 80386 (PE)*. `.text` commence en `0x401000` ; `ImageBase` vaut `0x400000`.

**Étape 3.** Chaîne `usage: 1 arg (<=12)` en `0x4020C8`. Elle est utilisée par la fonction `0x401030` (un `printf` du message). Celle-ci est appelée deux fois, depuis `0x401050` : c'est `main`, appelée par le code de démarrage en `0x4012D1` avec trois arguments (`argc`, `argv`, l'environnement).

**Étape 4.**

```nasm
cmp  dword ptr [ebp+8], 2      ; argc == 2 ?
jnz  short loc_4010BB          ; sinon : usage
mov  eax, 4
shl  eax, 0                    ; 1 * sizeof(char *) : code non optimisé
mov  ecx, [ebp+0Ch]            ; argv
mov  edx, [ecx+eax]            ; argv[1]
push edx
call ds:atoi
add  esp, 4
mov  [ebp-4], eax              ; n
cmp  dword ptr [ebp-4], 0
jbe  short loc_4010B4          ; n <= 0 : usage
cmp  dword ptr [ebp-4], 0Ch
ja   short loc_4010B4          ; n > 12 : usage
```

Un seul argument exigé (`argc == 2` : le nom du programme, plus un), converti par `atoi`, accepté de 1 à 12. Les sauts `jbe` et `ja` sont **non signés** : `n` est un `unsigned int`. Un argument négatif devient un très grand nombre, refusé par `ja`.

**Étape 5.** La fonction `0x401000` est la factorielle du TP2 d'assembleur, au listing près :

```c
int fact(int n)
{
    if (n == 0)
        return 0;        /* l'erreur du TP2 : 0! vaut 1 */
    if (n == 1)
        return 1;
    return n * fact(n - 1);
}
```

L'erreur sur 0 n'a pas de conséquence : `main` refuse 0 avant d'appeler la fonction. **Pourquoi 12 au plus** : 12! = 479 001 600 tient sur 32 bits ; 13! = 6 227 020 800 dépasse 4 294 967 295.

**Étape 6.** À chaque arrêt, l'argument diminue : 5, 4, 3, 2, 1. `esp` **diminue de 12 octets** d'un arrêt à l'autre : l'argument empilé, l'adresse de retour, l'ancien `ebp`. Les cinq frames s'empilent. Sur `pop ebp`, `eax` vaut successivement 1, 2, 6, 24, 120 : les frames se dépilent dans l'ordre inverse.

::: astuce
Les valeurs exactes d'`esp` dépendent de la machine ; seul l'écart de 12 compte. Sur la pile, en remontant depuis `esp` : l'ancien `ebp`, l'adresse de retour `0x401026` (l'instruction qui suit le `call` récursif), l'argument.
:::

# Partie autonome — EZ.exe

**Premier niveau (niveau 0) : `TANK`.** Fonction `0x401350`. La longueur de la saisie doit valoir 4 (`strlen`, `cmp eax, 4`), puis :

```nasm
mov  edi, offset aTank   ; "TANK"
mov  ecx, 4
repz cmpsb               ; compare 4 octets de esi (la saisie) et edi
setz dl                  ; dl = 1 si tout est égal
```

`strncmp` a été **remplacé** par l'instruction de comparaison de chaînes `repz cmpsb` : c'est l'optimisation du compilateur. La chaîne est visible dans la fenêtre Strings.

**Deuxième niveau (niveau 1) : `412`.** Fonction `0x401390` : longueur supérieure à 1, puis `atoi` et `cmp eax, 19Ch`. 0x19C = 412. L'invite (« Helicopter B- ») est un indice : le Bell 412.

# Si vous avez fini

**Le `switch`.** `main` (`0x401ED0`) contient un compteur de 0 à 5 et `jmp dword ptr [edi*4+4041D8h]` : une **table de sauts** de 6 adresses. Six niveaux. Détail en séance B.

**Le troisième niveau (niveau 2)** compare la saisie, lue en hexadécimal, à `0x6B6370F3` : voir le corrigé de la séance B.

# Notes pour le formateur

- **Avant la séance** : vérifier sur une VM que `exo2.exe` démarre (*Visual C++ 2012 Redistributable x86* installé) et que le débogueur local d'IDA Free fonctionne. Avec 60 étudiants, un poste qui ne lance pas le programme bloque toute la partie guidée.
- **Partie guidée** : avancer au rythme du dernier tiers de la salle ; l'étape 6 (débogueur) est celle où l'on perd du monde.
- **IDA Free et `main`** : selon la version, IDA peut nommer `main` tout seul (signatures de la bibliothèque de Visual Studio). La méthode par les chaînes marche dans tous les cas : c'est elle qu'on montre.
- **`IsDebuggerPresent`** apparaît dans les imports d'`exo2.exe` : il vient du code de démarrage de Visual Studio, ce n'est pas une protection. À dire si la question vient.
- **Univers d'EZ** : citations et noms tirés de *Matrix*. Usage pédagogique interne ; ne pas le publier hors du cours.

# Historique des versions

| Version | Date | Modifications |
|---|---|---|
| 1.0 | Décembre 2026 | Première version : TP de reverse en trois séances pour un groupe de 60, sur les binaires `exo2.exe` et `EZ.exe` des années précédentes. |

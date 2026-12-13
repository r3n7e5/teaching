---
title: "TP 1B — Le débogueur"
sous-titre: "Corrigé"
version: "1.0"
numerotation: false
---

::: info
Corrigé **formateur**. Adresses d'`EZ.exe` (pas d'ASLR). La correction à projeter est le deck `slides/tp-01b-le-debogueur.solution.md`.
:::

# Exercice 1 — Le switch de main

`jmp dword ptr [edi*4+4041D8h]` lit une adresse dans une **table** de 4 octets par case, à l'indice `edi` (le numéro du niveau), et y saute. C'est la forme compilée d'un `switch` dense. Le `cmp edi, 5` / `ja` qui précède écarte les valeurs hors table : **6 cas**.

| Niveau | Adresse dans `main` | Fonction de niveau | Réponse |
|---|---|---|---|
| 0 | `0x402150` | `0x401350` | `TANK` |
| 1 | `0x402090` | `0x401390` | `412` |
| 2 | `0x4020F0` | `0x4013C0` | `6b6370f3` |
| 3 | `0x402035` | `0x401400` | `31445` |
| 4 | `0x401FF5` | `0x401460` | `Nebuchadnezzar` |
| 5 | `0x401F92` | `0x401550` | `987` |

Le niveau 0 est aussi le cas par défaut. Après chaque fonction, `test al, al` : à 0, le compteur s'arrête et le programme affiche « Good-bye, Mr. Anderson. ».

# Exercice 2 — Le troisième niveau (niveau 2)

```nasm
mov  dword ptr [esp+8], 10h    ; base 16
mov  dword ptr [esp+4], 0      ; endptr = NULL
mov  [esp], ebx                ; la saisie
call strtol
cmp  eax, 6B6370F3h
setz dl
```

`strtol(saisie, NULL, 16)` : la réponse est un nombre **hexadécimal**. Réponse : `6b6370f3` (ou `6B6370F3`, ou `0x6b6370f3` : `strtol` accepte le préfixe).

::: astuce
Source d'origine : `j = strtol(…) ^ 0xBAADBAAD; if (j == 0xD1CECA5E)`. Le compilateur a calculé `0xD1CECA5E ^ 0xBAADBAAD = 0x6B6370F3` une fois pour toutes. Montrer le source après coup : c'est la meilleure illustration de « le code lu n'est pas le code écrit ».
:::

# Exercice 3 — Le quatrième niveau (niveau 3)

```nasm
call atoi
mov  dword ptr [esp], 6B6370F3h
mov  ebx, eax                  ; la saisie convertie
call srand                     ; graine : la réponse du niveau précédent
call rand
cmp  ebx, eax
setz dl
```

Ordre : `atoi`, `srand(0x6B6370F3)`, `rand`. La graine est la réponse du niveau 2. La valeur attendue n'est **pas** dans le listing : elle est **calculée** par `rand` à l'exécution.

Point d'arrêt sur `cmp ebx, eax` (après `call rand`) : `eax = 0x7AD5` = **31445**. La saisie passe par `atoi` : elle se donne en **décimal**. Réponse : `31445`.

::: attention
Le piège le plus fréquent : saisir `7AD5`. `atoi("7AD5")` vaut 7 : refusé. IDA affiche les registres en hexadécimal.
:::

# Si vous avez fini

**Toujours la même réponse** : `rand` est déterministe, même graine, même suite. Un « secret » tiré ainsi se recalcule : `srand(time(NULL))` ne vaut guère mieux, l'heure se devine.

```python
etat = 0x6B6370F3
etat = (etat * 214013 + 2531011) & 0xFFFFFFFF
print((etat >> 16) & 0x7FFF)        # 31445
```

# Notes pour le formateur

- **Démarrer `EZ.exe` au débogueur** : la fenêtre console s'ouvre à côté d'IDA ; c'est là qu'on tape les réponses. Elle passe souvent derrière IDA : le dire avant.
- **Numérotation** : les niveaux sont numérotés de 0 à 5 dans le binaire, les étudiants parlent du « premier » au « sixième ». Toujours préciser.

# Historique des versions

| Version | Date | Modifications |
|---|---|---|
| 1.0 | Décembre 2026 | Première version. |

---
marp: true
theme: eliden
paginate: true
title: "Rétro-ingénierie : correction du TP 1B"
version: "1.0"
lang: fr-FR
---

<style>
code, pre, pre code { font-variant-ligatures: none; }
h2::before { content: "; "; }
</style>

<!-- _class: titre -->
<!-- _paginate: skip -->

### Correction du TP 1B

# Le débogueur

**Renan DARCEL**

<!--
Deck FORMATEUR, à projeter dans les 25 dernières minutes de la séance B : il contient les réponses d'EZ.
-->

---

## Le switch de main

`jmp dword ptr [edi*4+4041D8h]` : une **table de sauts** de 6 adresses.

| Niveau | Saut dans `main` | Fonction | Réponse |
|---|---|---|---|
| 0 | `0x402150` | `0x401350` | `TANK` |
| 1 | `0x402090` | `0x401390` | `412` |
| 2 | `0x4020F0` | `0x4013C0` | *(cette séance)* |
| 3 | `0x402035` | `0x401400` | *(cette séance)* |
| 4 | `0x401FF5` | `0x401460` | séance C |
| 5 | `0x401F92` | `0x401550` | séance C |

Après chaque niveau, `test al, al` : à 0, « Good-bye, Mr. Anderson. ».

<!--
Le cmp edi, 5 / ja qui précède le jmp écarte les valeurs hors de la table. Le niveau 0 est aussi le cas par défaut.
-->

---

## Troisième niveau : 6b6370f3

<div class="colonnes">
<div class="log">

```nasm
mov  dword ptr [esp+8], 10h
mov  dword ptr [esp+4], 0
mov  [esp], ebx
call strtol
cmp  eax, 6B6370F3h
setz dl
```

</div>
<div>

- `strtol(saisie, NULL, 16)` : un nombre **hexadécimal**
- comparé directement à **`0x6B6370F3`**

Réponse : **`6b6370f3`**

</div>
</div>

<!--
Montrer le source d'origine après la réponse : j = strtol(…) ^ 0xBAADBAAD ; if (j == 0xD1CECA5E). Le compilateur a précalculé 0xD1CECA5E ^ 0xBAADBAAD = 0x6B6370F3 : le xor a disparu du binaire. Le code lu n'est pas le code écrit.
strtol accepte aussi les majuscules et le préfixe 0x.
-->

---

## Quatrième niveau : la valeur n'est pas écrite

<div class="colonnes">
<div class="log">

```nasm
call atoi
mov  dword ptr [esp], 6B6370F3h
mov  ebx, eax            ; la saisie
call srand
call rand
cmp  ebx, eax            ; ← F2 ici
setz dl
```

</div>
<div>

- `srand(0x6B6370F3)` : la graine est **la réponse précédente**
- `rand()` **calcule** la valeur attendue : elle n'est nulle part dans le listing
- au point d'arrêt : **`eax = 0x7AD5`**

</div>
</div>

---

## Quatrième niveau : 31445

| | |
|---|---|
| `eax` au point d'arrêt | `0x7AD5` |
| en décimal (`H`) | **31445** |
| la saisie passe par | **`atoi`** : décimal |

Réponse : **`31445`**

<div class="attention">

`7AD5` est refusé : `atoi("7AD5")` vaut **7**. Les registres sont affichés en hexadécimal, la saisie attendue est en décimal.

</div>

<!--
rand est déterministe : même graine, même résultat, à chaque lancement. Calcul sans débogueur (si vous avez fini) : état = graine × 214013 + 2531011, résultat (état >> 16) & 0x7FFF.
Message sécurité : un secret tiré par rand, même avec srand(time(NULL)), se recalcule.
-->

---

## Ce qu'il faut retenir

- Un binaire **optimisé** ne ressemble pas à son source : calculs faits à l'avance, fonctions intégrées, `switch` en table
- Une valeur **calculée à l'exécution** ne se lit pas : elle se **regarde**, au débogueur
- Toujours vérifier **la forme** attendue de la saisie : `atoi`, `strtol` base 16…

Séance C : les deux derniers niveaux, une **table de données** et une **boucle**.

---
marp: true
theme: eliden
paginate: true
title: "Rétro-ingénierie : correction du TP 1A"
version: "1.0"
lang: fr-FR
---

<style>
code, pre, pre code { font-variant-ligatures: none; }
h2::before { content: "; "; }
</style>

<!-- _class: titre -->
<!-- _paginate: skip -->

### Correction du TP 1A

# Premiers pas dans IDA

**Renan DARCEL**

<!--
Deck FORMATEUR, à projeter dans les 25 dernières minutes de la séance A : il contient les réponses d'EZ. Le suffixe .solution l'exclut de l'archive étudiant.
La partie guidée sur exo2.exe a déjà été corrigée en direct (deck 02-reverser-exo2) : une seule diapo de rappel ici.
-->

---

## exo2.exe : ce qu'il fallait retenir

| Étape | Résultat |
|---|---|
| Chaînes → `X` → `X` | `main` en `0x401050` |
| `main` | un argument, `atoi`, accepté de 1 à 12 (`jbe` / `ja` : **non signé**) |
| `0x401000` | la **factorielle** du TP2 d'assembleur |
| Débogueur | la pile grandit de **12 octets** par appel ; `eax` remonte 1, 2, 6, 24, 120 |

La méthode est la même pour tout programme : **observer, partir des chaînes, remonter, renommer, vérifier au débogueur.**

---

## EZ.exe : s'y retrouver

- Pas de chaîne « mot de passe » : les **messages** du programme (« Good-bye, Mr. Anderson. », « Tank, I need a pilot program… »)
- **`X`** sur un message → **`main`** en `0x401ED0`
- `main` appelle **une fonction par niveau** : `0x401350`, `0x401390`… à renommer
- Le code est **optimisé** : pas de `push ebp` / `mov ebp, esp` partout, des fonctions intégrées

<!--
Le binaire est compilé avec TDM-GCC 5.1.0, en mode optimisé : c'est différent d'exo2 (Visual Studio, sans optimisation). Bon moment pour le dire : le même C ne donne pas le même assembleur selon le compilateur et ses options.
-->

---

## Premier niveau : TANK

<div class="colonnes">
<div class="log">

```nasm
call strlen
cmp  eax, 4
jz   short suite
...
suite:
mov  edi, offset aTank   ; "TANK"
mov  ecx, 4
repz cmpsb
setz dl
```

</div>
<div>

- longueur **4**, puis comparaison avec **`TANK`**
- **pas de `strcmp`** : le compilateur l'a remplacé par **`repz cmpsb`**, qui compare octet par octet tant que c'est égal
- `setz dl` : 1 si tout était égal

La chaîne était dans **Strings** dès le début.

</div>
</div>

<!--
Fonction 0x401350, appelée pour le niveau 0, qui est aussi le cas par défaut du switch.
repz cmpsb : compare [esi] et [edi], avance les deux, décrémente ecx, et recommence tant que ZF = 1 et ecx != 0.
-->

---

## Deuxième niveau : 412

<div class="colonnes">
<div class="log">

```nasm
call strlen
cmp  eax, 1
jbe  echec
mov  [esp], ebx
call atoi
cmp  eax, 19Ch
setz dl
```

</div>
<div>

- saisie d'au moins 2 caractères
- **`atoi`** : un nombre
- **`0x19C` = 412**

Indice dans l'invite : « Helicopter **B-** », le Bell 412.

</div>
</div>

<!--
Fonction 0x401390. Touche H dans IDA pour voir 412 au lieu de 19Ch.
Pour la suite (si vous avez fini) : main choisit la fonction de chaque niveau par une table de sauts, 6 niveaux. Corrigé en séance B.
-->

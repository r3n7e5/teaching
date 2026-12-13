---
marp: true
theme: eliden
paginate: true
title: "Rétro-ingénierie : reverser exo2.exe"
version: "1.0"
lang: fr-FR
---

<style>
code, pre, pre code { font-variant-ligatures: none; }
h2::before { content: "; "; }
</style>

<!-- _class: titre -->
<!-- _paginate: skip -->

### Démonstration guidée

# Reverser exo2.exe, pas à pas

**Renan DARCEL**

<!--
Support de la partie guidée de la séance A (40 min). Le formateur manipule IDA Free en direct sur l'écran projeté ; les étudiants reproduisent chaque étape sur leur poste et notent dans le sujet. Les diapos servent de repère et de résumé : passer à la suivante quand le dernier tiers de la salle a suivi.
Ce deck est distribué : il ne contient que la démonstration sur exo2.exe, rien sur EZ.exe.
-->

---

## Le plan

1. Le programme vu **de l'extérieur**
2. Ouvrir le programme dans **IDA**
3. Partir des **chaînes**, remonter les **références croisées**
4. Lire **`main`**
5. Reconnaître la **fonction appelée**
6. La suivre au **débogueur**

C'est la méthode du cours, appliquée à un programme dont vous connaissez déjà la fonction.

---

## 1 · De l'extérieur

<div class="log">

```text
> exo2.exe
usage: 1 arg (<=12)
> exo2.exe 5
120
> exo2.exe 13
usage: 1 arg (<=12)
```

</div>

- Un **argument** sur la ligne de commande, et un **nombre** en sortie
- Une **limite** : 12
- Une **hypothèse** à vérifier : la factorielle ?

<!--
Avant d'ouvrir un désassembleur, on observe : entrées, sorties, messages. Les messages sont des chaînes, donc des points d'entrée pour la suite.
Si MSVCR110.dll manque : Visual C++ 2012 Redistributable x86 à installer dans la VM.
-->

---

## 2 · Ouvrir dans IDA

- *File › Open* : IDA reconnaît un **PE pour 80386**, garder les réglages proposés
- Attendre la fin de l'analyse automatique (en bas à gauche : *idle*)
- **`.text` commence en `0x401000`** : `ImageBase` 0x400000, plus 0x1000
- Le programme démarre ailleurs que dans `main` : le code de démarrage du compilateur s'exécute d'abord

<div class="astuce">

Le travail est enregistré dans une base `.i64` à côté du programme : renommages et commentaires sont conservés d'une séance à l'autre.

</div>

<!--
Faire repérer les fenêtres : Functions (gauche), IDA View (centre), Hex View, Imports.
Imports d'exo2 : atoi, printf (MSVCR110), et des fonctions de KERNEL32 qui viennent du code de démarrage, dont IsDebuggerPresent : ce n'est pas une protection.
-->

---

## 3 · Des chaînes à main

| Geste | Résultat |
|---|---|
| `Maj`+`F12` : fenêtre **Strings** | `usage: 1 arg (<=12)` en `0x4020C8` |
| double-clic, puis **`X`** sur la chaîne | utilisée par la fonction `0x401030` |
| **`X`** sur `0x401030` | appelée deux fois par `0x401050` |
| **`X`** sur `0x401050` | appelée par le démarrage, avec trois arguments |

`0x401050` est **`main`** : la renommer avec **`N`**.

<!--
Montrer que 0x401030 ne fait qu'afficher le message : la renommer « usage ».
L'appel de main en 0x4012D1 empile trois valeurs : argc, argv, l'environnement. C'est la signature de main.
-->

---

## 4 · Lire main

<div class="colonnes">
<div class="log">

```nasm
cmp  dword ptr [ebp+8], 2
jnz  usage
...
mov  edx, [ecx+eax]     ; argv[1]
push edx
call ds:atoi
mov  [ebp-4], eax
cmp  dword ptr [ebp-4], 0
jbe  usage
cmp  dword ptr [ebp-4], 0Ch
ja   usage
```

</div>
<div>

- `argc == 2` : **un** argument
- `atoi` : l'argument devient un nombre
- `jbe` / `ja` : de **1 à 12**, comparaison **non signée**
- puis appel de `0x401000`, et `printf("%d\n", …)`

</div>
</div>

<!--
Faire poser la question : pourquoi jbe et ja, et pas jle / jg ? La variable est un unsigned : un argument négatif devient un grand nombre, refusé par ja.
Commenter dans IDA (touche :) les lignes clés : c'est le réflexe à prendre.
-->

---

## 5 · La fonction appelée

<style scoped>
pre { font-size: 17px; line-height: 1.25; }
</style>

<div class="colonnes">
<div class="log">

```nasm
cmp  [ebp+arg_0], 0
jnz  short loc_40100D
xor  eax, eax
jmp  short fin
loc_40100D:
cmp  [ebp+arg_0], 1
jnz  short loc_40101A
mov  eax, 1
jmp  short fin
loc_40101A:
mov  eax, [ebp+arg_0]
sub  eax, 1
push eax
call sub_401000
add  esp, 4
imul eax, [ebp+arg_0]
```

</div>
<div>

**Vous l'avez déjà lue** : c'est le listing du TP2 d'assembleur.

- elle s'appelle **elle-même** avec n − 1
- elle multiplie le résultat par n

C'est la **factorielle** : renommer `fact`.

**Pourquoi 12 au plus ?** 12! tient sur 32 bits, 13! non.

</div>
</div>

<!--
12! = 479 001 600 ; 13! = 6 227 020 800 > 4 294 967 295.
Le cas 0 renvoie 0 (erreur du TP2) mais main ne laisse jamais passer 0 : une erreur dans le code n'est pas forcément un bug du programme.
Passer en vue graphe (Espace) pour montrer les trois blocs.
-->

---

## 6 · Au débogueur

<div class="colonnes">
<div>

1. *Debugger › Process options* : **Parameters** = `5`
2. **`F2`** sur la première instruction de `fact`
3. **`F9`** : lancer, puis continuer à chaque arrêt
4. Relever l'argument et **`esp`**

</div>
<div>

| Arrêt | Argument | `esp` |
|---|---|---|
| 1 | 5 | X |
| 2 | 4 | X − 12 |
| 3 | 3 | X − 24 |
| 4 | 2 | X − 36 |
| 5 | 1 | X − 48 |

</div>
</div>

À chaque appel, la pile s'agrandit de **12 octets** : l'argument, l'adresse de retour, l'ancien `ebp`.

<!--
X dépend de la machine : seul l'écart compte.
Montrer la pile dans la fenêtre Stack view : l'adresse de retour 0x401026, l'instruction qui suit le call récursif.
Puis point d'arrêt sur pop ebp : eax vaut 1, 2, 6, 24, 120. Les frames se dépilent dans l'ordre inverse. C'est l'animation de la pile du cours d'assembleur, en vrai.
-->

---

## Les gestes à retenir

| Touche | Pour |
|---|---|
| `Maj`+`F12` | les **chaînes** |
| `X` | **qui utilise** ceci ? |
| `N` | **renommer** |
| `:` | **commenter** |
| `Espace` | **graphe** ou listing |
| `F2` / `F9` / `F7` / `F8` | point d'arrêt / lancer / pas à pas en entrant / sans entrer |

À vous, sur **`EZ.exe`** : les deux premiers niveaux, sans débogueur.

<!--
Transition vers la partie autonome (25 min). Les raccourcis peuvent varier selon la version d'IDA Free : À VÉRIFIER sur la version installée en salle.
-->

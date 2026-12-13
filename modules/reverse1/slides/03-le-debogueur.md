---
marp: true
theme: eliden
paginate: true
title: "Rétro-ingénierie : le débogueur pour trouver une valeur"
version: "1.0"
lang: fr-FR
---

<style>
code, pre, pre code { font-variant-ligatures: none; }
h2::before { content: "; "; }
</style>

<!-- _class: titre -->
<!-- _paginate: skip -->

### Séance B

# Le débogueur pour trouver une valeur

**Renan DARCEL**

<!--
⏱ 10 min en début de séance B. Méthode seulement : ce deck est distribué, il ne contient aucune réponse d'EZ. Les exemples viennent d'exo2.exe, déjà vu.
-->

---

## Le code lu n'est pas le code écrit

<div class="colonnes">
<div>

**Ce que le programmeur a écrit**

```c
if ((saisie ^ 0x11111111) == 0x22222222)
    return 1;
```

</div>
<div>

**Ce que le compilateur optimise**

```nasm
cmp  eax, 33333333h
setz dl
```

</div>
</div>

En mode optimisé, le compilateur **calcule à l'avance** tout ce qu'il peut. Il **intègre** les petites fonctions, et remplace des appels par des instructions.

On ne lit pas le source d'origine : on lit **ce que fait le programme**.

<!--
Exemple inventé, sans rapport avec EZ : 0x11111111 ^ 0x22222222 = 0x33333333.
Autres effets à connaître : strncmp remplacé par repz cmpsb (vu en séance A) ; un switch compilé en table de sauts ; des fonctions qui disparaissent.
-->

---

## Le switch en table de sauts

```nasm
cmp  edi, 5
ja   defaut
jmp  dword ptr [edi*4+TABLE]
```

- **`TABLE`** : un tableau d'**adresses**, 4 octets par case
- `edi` choisit la case : le processeur **saute** à l'adresse qu'elle contient
- le `cmp` / `ja` qui précède écarte les valeurs hors du tableau

Pour la lire : **`G`**, l'adresse de `TABLE`, puis touche **`D`** jusqu'à afficher des `dd` (mots de 4 octets).

<!--
Forme compilée d'un switch dont les cas sont serrés (0, 1, 2…). Avec des cas épars, le compilateur fait plutôt une suite de cmp / je.
Selon la version, IDA reconnaît la table seul et commente « switch 6 cases » : c'est l'occasion de le faire constater.
-->

---

## Quand la valeur n'est pas dans le listing

Certaines valeurs n'existent qu'**à l'exécution** :

- le retour d'une **fonction de la bibliothèque** : `rand`, `time`, `GetTickCount`…
- une valeur **calculée** dans une boucle compliquée
- une donnée **déchiffrée** juste avant d'être comparée

On ne la **calcule** pas : on la **regarde**, au bon moment.

<!--
C'est la phase 2 de la méthode du cours : l'analyse dynamique valide ou fournit ce que la lecture ne donne pas.
-->

---

## Lire une valeur, en quatre gestes

1. Repérer l'**appel** qui fournit la valeur, et la **comparaison** qui la suit
2. **`F2`** sur l'instruction **juste après** l'appel
3. **`F9`**, puis répondre aux questions dans la **console** du programme
4. À l'arrêt, lire le **registre** : la valeur de retour d'une fonction est dans **`eax`**

<div class="attention">

IDA affiche les registres en **hexadécimal**. Si la saisie passe par `atoi`, la réponse se donne en **décimal** : touche **`H`**, ou une calculatrice.

</div>

<!--
Exemple sur exo2.exe : point d'arrêt juste après call fact dans main, paramètre 5 : eax = 0x78 = 120.
La console d'EZ.exe s'ouvre à côté d'IDA et passe souvent derrière : le dire.
-->

---

## Exemple sur exo2.exe

<div class="colonnes">
<div class="log">

```nasm
push eax
call fact
add  esp, 4         ; ← F2 ici
mov  [ebp-8], eax
```

</div>
<div>

Paramètre `5`, puis `F9` :

- `eax = 00000078`
- `H` : **120**

La valeur est la même que celle affichée, mais on l'obtient **sans attendre** la fin du programme, et **avant** qu'il s'en serve.

</div>
</div>

À vous : `EZ.exe`, le `switch` de `main`, puis les niveaux 3 et 4.

<!--
Transition vers les exercices (55 min). Rappeler : niveaux numérotés à partir de 0 dans main, « troisième niveau » = niveau 2.
-->

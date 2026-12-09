---
marp: true
theme: eliden
paginate: true
title: "Assembleur x86 : correction du TP 1"
version: "1.0"
lang: fr-FR
---

<style>
/* Pas de ligatures dans le code. Titres classiques : l'invite « $ » du thème devient « ; ». */
code, pre, pre code { font-variant-ligatures: none; }
h2::before { content: "; "; }
</style>

<!-- _class: titre -->
<!-- _paginate: skip -->

### Correction du TP 1

# Du C à l'assembleur

**Renan DARCEL**

<!--
Deck FORMATEUR, à projeter après le TP : il contient des réponses. Le suffixe .solution l'exclut de l'archive étudiant.
Pour l'instant, seuls les exercices 1 (tailles), 2 et 6 (divisions) y sont traités ; les autres réponses sont dans le corrigé écrit (tp/tp-01-du-c-a-l-assembleur.solution.md).
-->

---

## Exercice 1 : des types du C aux tailles

| Type C (32 bits) | Taille | Mot-clé assembleur | Registre typique |
|---|---|---|---|
| `char` | 1 octet | `byte ptr` | `al` |
| `short` | 2 octets | `word ptr` | `ax` |
| `int`, `long`, `float` | 4 octets | `dword ptr` | `eax` |
| pointeur (`char *`, `int *`…) | 4 octets | `dword ptr` | `eax` |
| `long long`, `double` | 8 octets | `qword ptr` | `edx:eax` |

Un pointeur fait **4 octets** quel que soit le type pointé : c'est une adresse.

<!--
L'opérateur demandé est sizeof.
Plusieurs types pour une même taille : dans un listing, dword ptr ne suffit pas à trancher entre int et pointeur, c'est l'usage qui le dit.
En 64 bits : les pointeurs passent à 8 octets ; int reste à 4 ; long vaut 8 sous Linux et 4 sous Windows.
Les flottants passent par des registres à part (x87, SSE) : hors programme.
-->

---

## Exercice 2 : 255 + 1

<div class="colonnes">
<div>

```c
unsigned char c = 255;
c++;
```

`c` vaut **0**.

</div>
<div>

- 255 + 1 = 256 = `0x100` : il faut **9 bits**
- un `unsigned char` n'en a que 8 : il reste `0x00`
- le bit perdu n'est pas oublié : il va dans un **drapeau**

</div>
</div>

<!--
Partir des réponses de la salle : 256 ? une erreur ? 0 ? Puis enchaîner sur ce que le processeur garde comme trace.
-->

---

## Déborder : CF et OF

**Déborder** : le résultat exact ne tient pas dans le registre. Les bits en trop sont perdus.

Sur 8 bits (`al`) : de 0 à 255 en non signé, de -128 à 127 en signé.

| Calcul | `al` | Lu en non signé | Lu en signé | `CF` | `OF` |
|---|---|---|---|---|---|
| `0x05 + 0x03` | `0x08` | 5 + 3 = 8 | 5 + 3 = 8 | 0 | 0 |
| `0xFF + 0x01` | `0x00` | 255 + 1 = **0** : faux | -1 + 1 = 0 | **1** | 0 |
| `0x7F + 0x01` | `0x80` | 127 + 1 = 128 | 127 + 1 = **-128** : faux | 0 | **1** |
| `0x03 - 0x05` | `0xFE` | 3 - 5 = **254** : faux | 3 - 5 = -2 | **1** | 0 |

Le processeur ignore le type : il calcule **une fois** et positionne **les deux** drapeaux.

<!--
Image du compteur kilométrique : après 999 vient 000. Le registre fait pareil, il « repasse par zéro » ; le drapeau signale que c'est arrivé.
CF (carry, la retenue) : en addition, la retenue qui sort du bit de poids fort ; en soustraction, l'emprunt, quand on retire plus grand que ce qu'on a (3 - 5).
OF (overflow) : le signe du résultat est impossible. Positif + positif donne négatif (0x7F + 1), ou négatif + négatif donne positif (0x80 + 0x80, qui met d'ailleurs CF et OF à 1 tous les deux).
Sur 32 bits, même chose : CF quand on dépasse 4 294 967 295, OF quand on dépasse 2 147 483 647.
C'est le compilateur qui choisit quel drapeau regarder, selon le type C : après un cmp, jb / ja lisent CF (unsigned), jl / jg comparent SF et OF (int). C'est la diapo suivante.
Détail : inc et dec ne modifient pas CF.
Ne pas confondre : débordement d'entier (ici, un calcul) et débordement de tampon (écrire après la fin d'un tableau). Le premier provoque parfois le second, quand une taille calculée déborde.
-->

---

## Exercice 2 : jg ou ja ?

`eax = 0xFFFFFFFF`, `ebx = 1`, puis `cmp eax, ebx`

| Saut | `eax` est lu… | Question posée | Pris ? |
|---|---|---|---|
| `jg` | signé : -1 | -1 > 1 ? | **non** |
| `ja` | non signé : 4 294 967 295 | 4 294 967 295 > 1 ? | **oui** |

Mêmes octets, même `cmp`, mêmes drapeaux : seul le **saut** choisit la lecture.

Dans un listing, `jb` ou `ja` trahit donc des variables **non signées**.

<!--
Pour ceux qui veulent le détail : cmp calcule 0xFFFFFFFF - 1 = 0xFFFFFFFE. ZF = 0, SF = 1, CF = 0, OF = 0.
ja saute si CF = 0 et ZF = 0 : oui. jg saute si ZF = 0 et SF = OF : ici SF = 1 et OF = 0, donc non.
Lien avec la sécurité : un contrôle « if (taille > MAX) » écrit avec un int laisse passer -1, qui devient une taille gigantesque pour memcpy.
-->

---

## Exercice 6 : quotient ou reste ?

<div class="colonnes">
<div>

```nasm
mov  eax, [ebp+8]         ; a
cdq
idiv dword ptr [ebp+12]   ; / b
mov  eax, edx
```

La fonction renvoie **`a % b`**.

</div>
<div>

- après `idiv` : quotient dans `eax`, **reste dans `edx`**
- la valeur de retour est dans `eax`
- `mov eax, edx` remplace le quotient par le **reste**

Un `mov eax, edx` juste après une division : le programme voulait le **modulo**.

</div>
</div>

<!--
Sans la dernière ligne, la même fonction renverrait a / b : une seule instruction sépare les deux.
-->

---

## Exercice 6 : la même chose sur 8 bits

`ax = 10`, `bl = 2`, puis `div bl`

| Diviseur | Nombre divisé | Quotient | Reste |
|---|---|---|---|
| 32 bits : `div ecx` | `edx:eax` | `eax` | `edx` |
| 8 bits : `div bl` | `ax` | `al` | `ah` |

Ici : **`al = 5`**, **`ah = 0`**.

La **taille du diviseur** décide des registres utilisés.

<!--
Non signé : div, et non idiv. Le nombre divisé est toujours deux fois plus large que le diviseur : 16 bits pour un diviseur de 8 bits, 64 pour 32.
-->

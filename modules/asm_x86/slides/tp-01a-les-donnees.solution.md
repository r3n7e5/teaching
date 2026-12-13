---
marp: true
theme: eliden
paginate: true
title: "Assembleur x86 : correction du TP 1A"
version: "1.0"
lang: fr-FR
---

<style>
/* Pas de ligatures dans le code. Titres classiques : l'invite « $ » du thème devient « ; ». */
code, pre, pre code { font-variant-ligatures: none; }
h2::before { content: "; "; }
/* Rappel de la question du TP, sous le titre */
.enonce { font-size: 18px; line-height: 1.35; color: var(--gris); border-left: 4px solid var(--ambre); padding: 2px 0 2px 14px; margin: -6px 0 16px; }
.enonce p { margin: 0; }
.enonce code { font-size: 16px; }
.enonce p:first-child::before { content: "Énoncé  "; font-weight: 700; color: var(--ambre-fonce); }
</style>

<!-- _class: titre -->
<!-- _paginate: skip -->

### Correction du TP 1A

# Les données

**Renan DARCEL**

<!--
Deck FORMATEUR, à projeter dans les 25 dernières minutes de la séance : il contient des réponses. Le suffixe .solution l'exclut de l'archive étudiant.
⏱ 25 min pour 11 diapos : environ 2 minutes par diapo. Les deux dernières questions de « Si vous avez fini » (0x1337, esi à l'adresse 0x1000) sont dans la diapo « mov ou lea ? ».
Faire répondre la salle avant d'afficher chaque diapo. Les diapos « Si vous avez fini » sont en fin de deck : à sauter, ou à montrer s'il reste du temps.
-->

---

## Exercice 1 : des types du C aux tailles

<div class="enonce">

Quels sont les types de base du C et leur taille en 32 bits ? Quel opérateur donne la taille d'un type ?

</div>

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

## Exercice 1 : en assembleur

<div class="enonce">

`eax = 0x12345678` : que valent `ax`, `ah` et `al` ? Quel type C probable pour chaque instruction ? *Si vous avez fini* : les 8 registres généraux ?

</div>

<div class="colonnes">
<div>

**Les 8 registres généraux**

`eax` `ebx` `ecx` `edx` `esi` `edi` `ebp` `esp`

**`al`** : 8 bits, l'octet bas de `ax`

| `eax = 0x12345678` | |
|---|---|
| `ax` | `0x5678` |
| `ah` | `0x56` |
| `al` | `0x78` |

</div>
<div>

| Instruction | Type C probable |
|---|---|
| `mov byte ptr [ebp-1], 41h` | `char` (ici `'A'`) |
| `mov dword ptr [ebp-8], 0` | `int`, ou pointeur mis à `NULL` |
| `mov word ptr [ebp-4], 0FFFFh` | `short` (-1) ou `unsigned short` (65535) |

La taille donne le **type probable**, l'usage le **confirme**.

</div>
</div>

<!--
al, ax et eax sont le même registre : écrire dans al ne touche pas aux 24 bits du haut de eax.
Le 41h est le code ASCII de 'A' : premier réflexe devant un octet entre 20h et 7Eh, se demander si c'est un caractère (touche R dans IDA).
-->

---

## Exercice 2 : signé ou non signé

<div class="enonce">

Quel bit porte le signe, et comment s'appelle ce codage ? Les bornes d'un `int` et d'un `unsigned int` sur 32 bits ? `-1` en hexadécimal ?

</div>

<div class="colonnes">
<div>

**Le bit de signe** : le bit de poids fort, le bit 31 d'un `int`

**Le complément à deux** : pour obtenir -x, on inverse tous les bits de x, puis on ajoute 1

`-1` = `0xFFFFFFFF`

</div>
<div>

| Type (32 bits) | De | À |
|---|---|---|
| `int` | -2 147 483 648 | 2 147 483 647 |
| `unsigned int` | 0 | 4 294 967 295 |

Mêmes 32 bits, **deux lectures** différentes.

</div>
</div>

<!--
Exemple du complément à deux sur 8 bits : 1 = 0000 0001 ; inversé : 1111 1110 ; plus 1 : 1111 1111 = 0xFF = -1.
Question fréquente : le complément à deux sert-il à passer de signé à non signé ? NON. « Inverser puis ajouter 1 » calcule l'OPPOSÉ (5 → -5, et -5 → 5 ; c'est l'instruction neg ; seule exception, -128 sur 8 bits n'a pas d'opposé). Passer de signé à non signé ne change AUCUN bit : on lit autrement les mêmes octets. 1111 1011 = -5 en signed char, 251 en unsigned char (-5 + 256). Sur 32 bits, on ajoute 2^32 : -1 se lit 4 294 967 295. C'est pourquoi un (unsigned) en C ne produit aucune instruction : seuls les sauts changent (jb au lieu de jl).
Pourquoi ce codage : l'addition est la même que pour les non signés. 0xFF + 1 = 0x00, soit -1 + 1 = 0 : le processeur n'a besoin que d'un seul additionneur.
-->

---

## Exercice 2 : 255 + 1

<div class="enonce">

Que vaut `c` après `unsigned char c = 255; c++;` ? Pourquoi ?

</div>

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

<div class="enonce">

`eax = 0xFFFFFFFF`, `ebx = 1`, puis `cmp eax, ebx` : `jg` est-il pris ? Et `ja` ? Que déduire de `cmp eax, [ebp+12]` suivi de `jb erreur` ?

</div>

| Saut | `eax` est lu… | Question posée | Pris ? |
|---|---|---|---|
| `jg` | signé : -1 | -1 > 1 ? | **non** |
| `ja` | non signé : 4 294 967 295 | 4 294 967 295 > 1 ? | **oui** |

Mêmes octets, même `cmp`, mêmes drapeaux : seul le **saut** choisit la lecture.

Dans un listing, `jb` ou `ja` trahit donc des variables **non signées**.

<!--
Pour ceux qui veulent le détail : cmp calcule 0xFFFFFFFF - 1 = 0xFFFFFFFE. ZF = 0, SF = 1, CF = 0, OF = 0.
ja saute si CF = 0 et ZF = 0 : oui. jg saute si ZF = 0 et SF = OF : ici SF = 1 et OF = 0, donc non.
Dernière question de l'exercice : cmp eax, [ebp+12] suivi de jb erreur → les deux valeurs sont des unsigned (ou des tailles, des indices, des adresses).
Lien avec la sécurité : un contrôle « if (taille > MAX) » écrit avec un int laisse passer -1, qui devient une taille gigantesque pour memcpy.
-->

---

## Exercice 3 : le tableau en mémoire

<div class="enonce">

`tab` est rangé en `0x42100` : à quelle adresse est `tab[19]` ? Peut-on l'afficher avec `printf("%s", tab)` sans risque ?

</div>

<div class="colonnes">
<div>

```c
char tab[20] = "abcdefghijklmnopqrst";
```

| Adresse | En C | Valeur |
|---|---|---|
| `0x42100` | `tab[0]` | `'a'` (`0x61`) |
| `0x42101` | `tab[1]` | `'b'` |
| … | … | … |
| `0x42113` | `tab[19]` | `'t'` (`0x74`) |

</div>
<div>

**`tab[19]`** : `0x42100 + 19`, soit `+ 0x13` en hexadécimal

**`printf("%s", tab)` : non !** Les 20 lettres remplissent les 20 cases : il n'y a **pas de place pour le `'\0'`**.

`printf` lit au-delà du tableau, jusqu'au premier octet nul.

</div>
</div>

<!--
Erreur fréquente : 0x42100 + 19 = 0x42119. Non : 19 en décimal vaut 0x13.
Il aurait fallu char tab[21]. En C, l'initialisation d'un char[20] par une chaîne de 20 caractères est autorisée, sans '\0' ; en C++ c'est une erreur.
Lire au-delà d'un tableau : c'est déjà une fuite d'information, cousine du débordement de tampon.
-->

---

## Exercice 3 : la même mémoire, par 4 octets

<style scoped>
table { font-size: 19px; }
td, th { padding: 6px 14px; }
</style>

<div class="enonce">

Relire la zone par mots de 4 octets (*little-endian*) : quel entier à chaque adresse ? `int t[5]` en `0x42200` : adresse de `t[3]`, formule de `&t[i]` ?

</div>

| Adresse | Octets en mémoire | Entier lu | Comme texte |
|---|---|---|---|
| `0x42100` | `61 62 63 64` | `0x64636261` | « dcba » |
| `0x42104` | `65 66 67 68` | `0x68676665` | « hgfe » |
| `0x42108` | `69 6A 6B 6C` | `0x6C6B6A69` | « lkji » |
| `0x4210C` | `6D 6E 6F 70` | `0x706F6E6D` | « ponm » |
| `0x42110` | `71 72 73 74` | `0x74737271` | « tsrq » |

La mémoire **n'a pas changé** : c'est la **lecture** d'un entier qui met l'octet de l'adresse basse en poids faible.

**`int t[5]` à `0x42200`** : `t[3]` est en `0x42200 + 3 × 4 = 0x4220C`, et `&t[i] = t + i × sizeof(int)`.

<!--
Little-endian : le « petit bout » en premier, à l'adresse la plus basse.
Piège : 0x42100 + 0x0C = 0x4210C, pas 0x42112.
-->

---

## Exercice 3 : en assembleur

<div class="enonce">

`edi` = le tableau, `ecx` = `i` : le C de chaque instruction et le type d'une case ? Quels octets écrit `mov dword ptr [eax], 53494541h`, et quelle chaîne lit-on ?

</div>

<div class="colonnes">
<div>

| Instruction | En C | Une case |
|---|---|---|
| `mov byte ptr [edi+ecx], 0AFh` | `tab[i] = 0xAF;` | `char` |
| `mov dword ptr [edi+ecx*4], 0AFh` | `t[i] = 0xAF;` | `int` |

</div>
<div>

```nasm
mov dword ptr [eax], 53494541h
```

Octets écrits, adresses croissantes :

**`41 45 49 53`**, soit **« AEIS »**

Pour écrire « ESIE » : `45495345h`

</div>
</div>

<!--
En C : *p = 0x53494541; avec int *p.
C'est ainsi que les compilateurs, et les codes malveillants pour cacher leurs chaînes, initialisent de petites chaînes sur la pile : par paquets de 4 octets, constantes « à l'envers ». Réflexe en reverse : touche R dans IDA sur la constante.
-->

---

## Exercice 4 : les pointeurs

<div class="enonce">

Que vaut `a` ? Que représentent `p`, `*p` et `&a` ? Où sont `a` et `p` par rapport à `ebp` ? Quelles instructions pour chaque ligne de C ?

</div>

<div class="colonnes">
<div>

```c
int a = 5;
int *p = &a;
*p = 7;
```

`a` vaut **7**

- `&a` : l'**adresse** de `a`
- `p` : une variable qui **contient** cette adresse
- `*p` : la **case pointée**, c'est-à-dire `a`

</div>
<div>

```nasm
mov dword ptr [ebp-8], 5   ; (1)
lea eax, [ebp-8]           ; (2)
mov [ebp-4], eax           ; (3)
mov eax, [ebp-4]           ; (4)
mov dword ptr [eax], 7     ; (5)
```

| En C | Instructions |
|---|---|
| `int a = 5;` | (1) : `a` en `[ebp-8]` |
| `int *p = &a;` | (2) et (3) : `p` en `[ebp-4]` |
| `*p = 7;` | (4) et (5) |

</div>
</div>

<!--
Taille d'un pointeur : 4 octets en 32 bits, quel que soit le type pointé.
-->

---

## Exercice 4 : mov ou lea ?

<div class="enonce">

La différence entre `mov eax, [ebp-8]` et `lea eax, [ebp-8]` ? *Si vous avez fini* : `0x1337` dans `edx` ? `esi` à l'adresse `0x1000` ?

</div>

| Instruction | `eax` reçoit | En C |
|---|---|---|
| `mov eax, [ebp-8]` | le **contenu** de la case | `eax = a;` |
| `lea eax, [ebp-8]` | l'**adresse** de la case | `eax = &a;` |

<div class="colonnes">
<div>

**`0x1337` dans `edx`**

```nasm
mov edx, 1337h
```

</div>
<div>

**`esi` à l'adresse `0x1000`**

```nasm
mov [1000h], esi      ; ou
mov edi, 1000h
mov [edi], esi
```

En C : `*(int *)0x1000 = x;`

</div>
</div>

<!--
Les crochets sont l'étoile du C ; lea est l'esperluette.
Les deux écritures pour 0x1000 sont justes : x86 accepte une adresse constante entre crochets.
-->

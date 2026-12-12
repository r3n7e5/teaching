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
Une ou plusieurs diapos par exercice, dans l'ordre du TP. Le détail complet est dans le corrigé écrit (tp/tp-01-du-c-a-l-assembleur.solution.md).
Faire venir les réponses de la salle avant d'afficher chaque diapo.
-->

---

## Sommaire

<div class="colonnes">
<div>

1. Les types et leur taille
2. Entiers signés et non signés
3. Mémoire, tableaux et *little-endian*
4. Les pointeurs
5. Les chaînes de caractères

</div>
<div>

6. Les calculs
7. Conditions et boucles
8. La pile et les fonctions
9. Synthèse : retrouver le C

</div>
</div>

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

## Exercice 1 : en assembleur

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
Dernière question de l'exercice : cmp eax, [ebp+12] suivi de jb erreur → les deux valeurs sont des unsigned (ou des tailles, des indices, des adresses).
Lien avec la sécurité : un contrôle « if (taille > MAX) » écrit avec un int laisse passer -1, qui devient une taille gigantesque pour memcpy.
-->

---

## Exercice 3 : le tableau en mémoire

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

---

## Exercice 5 : les chaînes

<div class="colonnes">
<div>

Une chaîne se termine par **`'\0'`** : un octet à 0.

| | Octets |
|---|---|
| `"ESIEA"` | `45 53 49 45 41 00` |
| `"esiea"` | `65 73 69 65 61 00` |

`"ESIEA"` occupe **6 octets** : 5 lettres et le 0 final.

</div>
<div>

**Majuscule → minuscule** : ajouter `0x20`

`'A'` = `0x41`, `'a'` = `0x61`

C'est mettre à 1 le **bit 5** : `or al, 20h` marche aussi.

</div>
</div>

<!--
Moyen mnémotechnique : 'A' = 0x41 = 65, 'a' = 0x61 = 97, '0' = 0x30 = 48, l'espace = 0x20.
-->

---

## Exercice 5 : la bibliothèque C

<style scoped>
table { font-size: 18px; }
</style>

| Fonction | Ce qu'elle fait | Renvoie |
|---|---|---|
| `strlen(s)` | compte les caractères avant le `'\0'` | la longueur |
| `strcpy(dst, src)` | copie `src` dans `dst`, `'\0'` compris | `dst` |
| `strcat(dst, src)` | ajoute `src` à la fin de `dst` | `dst` |
| `strcmp(a, b)` | compare deux chaînes | **0 si égales** |
| `memcpy(dst, src, n)` / `memcmp(a, b, n)` | copie / compare `n` octets | `dst` / 0 si identiques |
| `atoi(s)` | chaîne → entier | l'entier (0 si échec) |
| `scanf(format, …)` | lit au clavier selon un format | le nombre de valeurs lues |
| `fgetc(f)` | lit un caractère | le caractère, ou `EOF` |
| `malloc(n)` / `free(p)` | réserve / libère `n` octets sur le tas | l'adresse, ou `NULL` / rien |
| `rand()` / `srand(g)` | nombre pseudo-aléatoire / graine | un entier / rien |

**Dangereux** : `strcpy` et `scanf("%s")` ignorent la taille de la destination.

<!--
strcmp renvoie 0 quand les chaînes sont ÉGALES : en assembleur, un contrôle de mot de passe se lit call strcmp / test eax, eax / jne mauvais. On le retrouvera dans le module de rétro-ingénierie, comme srand(time(NULL)) suivi de rand().
Alternatives plus sûres : strncpy, snprintf, fgets.
-->

---

## Exercice 5 : en assembleur

<div class="colonnes">
<div>

```nasm
mov esi, offset aEsiea
```

`esi` reçoit l'**adresse** de la chaîne, pas ses caractères

En C : `char *s = "ESIEA";`

**`'R'` → `'r'`**

```nasm
mov al, 52h     ; 'R'
add al, 20h     ; 'r' = 72h
```

</div>
<div>

```nasm
mov al, [esi]
or  al, 20h
mov [esi], al
```

- lit le **premier caractère** dans `al`
- le passe en **minuscule**
- le réécrit : `s[0] = s[0] | 0x20;`

La chaîne devient **« eSIEA »**.

</div>
</div>

<!--
Le char est dans al : registre de 8 bits pour une donnée de 1 octet.
-->

---

## Exercice 6 : du C vers l'assembleur

<div class="colonnes">
<div>

| En C | En assembleur |
|---|---|
| `a = 4 + 9;` | `mov eax, 4` / `add eax, 9` |
| `a = 5 - 3;` | `mov eax, 5` / `sub eax, 3` |
| `a = 2 * 10;` | `mov eax, 2` / `imul eax, 10` |
| `i++;` / `i--;` | `inc ecx` / `dec ecx` |
| `a = 0;` | **`xor eax, eax`** |

</div>
<div>

**`xor eax, eax`** : un nombre « ou exclusif » lui-même donne toujours 0

**2 octets**, contre 5 pour `mov eax, 0`

</div>
</div>

<!--
Pour la multiplication, mov ecx, 10 / mul ecx est aussi juste : résultat dans edx:eax.
Un vrai compilateur calcule les constantes lui-même : a = 4 + 9; donne mov eax, 13. À montrer sur Compiler Explorer.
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

---

## Exercice 6 : suivre les registres

| Instruction | `eax` | `ecx` |
|---|---|---|
| `mov eax, 3` | **3** | ? |
| `mov ecx, eax` | 3 | **3** |
| `shl ecx, 4` | 3 | **48** |
| `sub ecx, eax` | 3 | **45** |
| `inc eax` | **4** | 45 |

À la fin : **`eax = 4`**, **`ecx = 45`** (`0x2D`).

<!--
shl ecx, 4 multiplie par 16 ; puis on retire une fois eax : 3 × 16 - 3 = 3 × 15. Un compilateur multiplie souvent ainsi par une constante.
Méthode à faire retenir : une colonne par registre, une ligne par instruction.
-->

---

## Exercice 7 : max

<div class="colonnes">
<div>

```c
int max(int a, int b)
{
    if (a > b)
        return a;
    else
        return b;
}
```

Le C dit `>`, l'assembleur dit **`jle`** (`<=`) : le saut **évite** le bloc quand la condition est **fausse**.

</div>
<div class="log">

```nasm
  mov  eax, [ebp+8]    ; a
  cmp  eax, [ebp+12]   ; compare a et b
  jle  sinon           ; if (a <= b) goto sinon
  mov  eax, [ebp+8]    ; return a
  jmp  fin             ; saute le else
sinon:
  mov  eax, [ebp+12]   ; return b
fin:
  pop  ebp
  ret
```

</div>
</div>

<!--
C'est la diapo « Pourquoi la condition s'inverse » du cours, appliquée.
Le jmp fin est la signature d'un if / else. Le saut est signé (jle) car a et b sont des int ; avec des unsigned, on aurait jbe.
Les instructions qui remplacent le if : cmp (ou test), puis un saut conditionnel ; jmp pour passer par-dessus le else.
-->

---

## Exercice 7 : les sauts

| Saut | Synonyme | Saute si… | Lecture |
|---|---|---|---|
| `jz` | `je` | `a == b` : ZF = 1 | les deux |
| `jnz` | `jne` | `a != b` : ZF = 0 | les deux |
| `jb` | `jnae` | `a < b` | **non signé** |
| `ja` | `jnbe` | `a > b` | **non signé** |
| `jl` | `jnge` | `a < b` | **signé** |
| `jg` | `jnle` | `a > b` | **signé** |

***below* / *above*** : non signé · ***less* / *greater*** : signé

<!--
Les synonymes : jnae = « not above or equal », c'est bien « below ». Les outils n'affichent pas toujours le même nom pour le même saut.
-->

---

## Exercice 7 : la boucle

<div class="colonnes">
<div>

```nasm
    mov  dword ptr [ebp-4], 0
    jmp  test
corps:
    add  dword ptr [ebp-4], 1
test:
    cmp  dword ptr [ebp-4], 9
    jle  corps
```

</div>
<div>

```c
int i = 0;
while (i < 10)
    i++;
```

- une boucle = un saut **vers l'arrière**
- `i <= 9` et `i < 10` : **équivalents** pour un entier
- un `for` donnerait **le même listing**

</div>
</div>

<!--
On retrouve UN C possible, pas forcément celui d'origine : le compilateur a écrit <= 9.
Ici, le saut n'est PAS inversé : il sert à rester dans la boucle, pas à sauter par-dessus un bloc.
-->

---

## Exercice 8 : la pile et le tas

<div class="colonnes">
<div>

| | Pile | Tas |
|---|---|---|
| Contient | **variables locales**, arguments | blocs de **`malloc`** |
| Libéré | au retour de la fonction | par **`free`** |

**Pourquoi le tas ?** Pour une taille connue seulement à l'exécution, ou des données qui doivent **survivre** à la fonction.

</div>
<div>

La pile est **LIFO** : dernier entré, premier sorti.

| | Effet |
|---|---|
| `push x` | `esp -= 4`, puis `[esp] = x` |
| `pop x` | `x = [esp]`, puis `esp += 4` |

`sub esp, N` / `add esp, N` : réserver ou libérer N octets d'un coup.

</div>
</div>

<!--
esp : le sommet de la pile, il bouge à chaque push, pop, call, ret. ebp : la base de la frame, fixe pendant toute la fonction, repère pour les arguments et les variables locales.
-->

---

## Exercice 8 : la frame

<div class="colonnes">
<div>

| Emplacement | Contenu |
|---|---|
| `[ebp-4]` | 1re variable locale |
| `[ebp]` | `ebp` de l'appelant |
| `[ebp+4]` | adresse de retour |
| `[ebp+8]` | 1er argument |
| `[ebp+12]` | 2e argument |
| `[ebp+16]` | 3e argument |

</div>
<div>

**La frame** : la part de pile d'un appel, entre ses arguments et ses variables locales.

**`call`** : empile l'adresse de retour, puis saute.
**`ret`** : la dépile dans `eip`.

| | Qui nettoie la pile |
|---|---|
| `cdecl` | l'**appelant** : `add esp, N` |
| `stdcall` | l'**appelée** : `ret N` |

Valeur de retour : **`eax`**.

</div>
</div>

<!--
Dans les deux conventions, les arguments passent sur la pile, de droite à gauche. stdcall est la convention de l'API Windows : on la retrouve en reverse.
Pile dessinée adresses basses en haut, comme dans le cours et dans IDA.
-->

---

## Exercice 8 : l'appel

<div class="colonnes">
<div>

```c
r = addition(2, 3);
```

```nasm
push 3              ; 2e argument
push 2              ; 1er argument
call addition
add  esp, 8         ; 2 arguments
mov  [ebp-4], eax   ; r = retour
```

</div>
<div>

- arguments empilés **de droite à gauche** : le **dernier** `push` est le **premier** argument
- `add esp, 8` : l'appelant retire **2 × 4 octets** (`cdecl`)
- le résultat est dans **`eax`**, rangé dans `r`

</div>
</div>

<!--
Compter les arguments d'une fonction inconnue : les push avant le call, ou le add esp qui suit divisé par 4.
-->

---

## Exercice 9 : fonction A

<style scoped>
pre { font-size: 17px; line-height: 1.3; }
</style>

<div class="colonnes">
<div>

```nasm
fonction_a:
    push  ebp
    mov   ebp, esp
    sub   esp, 16
    mov   dword ptr [ebp-4], 0
    jmp   test
corps:
    add   dword ptr [ebp-4], 1
test:
    mov   edx, [ebp+8]
    mov   eax, [ebp-4]
    add   eax, edx
    movzx eax, byte ptr [eax]
    test  al, al
    jne   corps
    mov   eax, [ebp-4]
    leave
    ret
```

</div>
<div>

```c
unsigned int longueur(const char *s)
{
    unsigned int n = 0;

    while (s[n] != '\0')
        n++;
    return n;
}
```

C'est **`strlen`**.

- 1 argument `[ebp+8]`, 1 locale `[ebp-4]`
- `byte ptr` : un **`char *`**
- `test al, al` / `jne` : tant que `!= 0`

</div>
</div>

<!--
Le résultat est mis dans eax avant leave / ret. L'argument est additionné à l'indice, puis on lit un octet à l'adresse obtenue : s[n].
-->

---

## Exercice 9 : fonction B

<style scoped>
pre { font-size: 16px; line-height: 1.25; }
</style>

<div class="colonnes">
<div>

```nasm
fonction_b:
    push  ebp
    mov   ebp, esp
    sub   esp, 16
    mov   dword ptr [ebp-4], 0
    mov   dword ptr [ebp-8], 0
    jmp   test
corps:
    mov   eax, [ebp-8]
    lea   edx, [eax*4]
    mov   eax, [ebp+8]
    add   eax, edx
    mov   eax, [eax]
    add   [ebp-4], eax
    add   dword ptr [ebp-8], 1
test:
    mov   eax, [ebp-8]
    cmp   eax, [ebp+12]
    jl    corps
    mov   eax, [ebp-4]
    leave
    ret
```

</div>
<div>

```c
int somme(int *tab, int n)
{
    int total = 0;

    for (int i = 0; i < n; i++)
        total += tab[i];
    return total;
}
```

| | |
|---|---|
| `[ebp+8]` | l'adresse du tableau |
| `[ebp+12]` | le nombre d'éléments |
| `[ebp-4]` | le total |
| `[ebp-8]` | l'indice `i` |

`*4` : la taille d'une case d'`int` · `jl` : des **`int`**

</div>
</div>

<!--
lea edx, [eax*4] calcule i * 4, ajouté à l'adresse du tableau : c'est l'adresse de tab[i]. lea est utilisé ici comme une multiplication.
-->

---

## Antisèche C ↔ assembleur

| En C | En assembleur |
|---|---|
| `a = b;` | `mov` |
| `*p`, `t[i]`, `p->champ` | `[eax]`, `[eax+ecx*4]`, `[eax+8]` |
| `&a` | `lea` |
| `+` `-` `*` `/` `%` | `add` `sub` `imul` `idiv` (reste dans `edx`) |
| `&` <code>&#124;</code> `^` `~` `<<` `>>` | `and` `or` `xor` `not` `shl` `shr` / `sar` |
| `if`, `while`, `for` | `cmp` ou `test`, puis `je`, `jne`, `jl`, `jb`… |
| `f(a, b);` | `push b` / `push a` / `call f` / `add esp, 8` |
| `return x;` | `mov eax, x` … `ret` |
| variable locale, argument | `[ebp-4]`, `[ebp+8]` |

<!--
Conclusion de la correction. Les étudiants reçoivent la table complète, en PDF, avec le TP2 (tp-02-lire-une-fonction.memo).
-->

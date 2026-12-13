---
marp: true
theme: eliden
paginate: true
title: "Assembleur x86 : correction du TP 1B"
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

### Correction du TP 1B

# Les instructions

**Renan DARCEL**

<!--
Deck FORMATEUR, à projeter dans les 25 dernières minutes de la séance : il contient des réponses. Le suffixe .solution l'exclut de l'archive étudiant.
⏱ 25 min pour 13 diapos : aller vite sur les exercices 5 et 6, garder du temps pour les exercices 8 et 9.
Faire répondre la salle avant d'afficher chaque diapo. Les diapos « Si vous avez fini » sont en fin de deck : à sauter, ou à montrer s'il reste du temps.
-->

---

## Exercice 5 : les chaînes

<div class="enonce">

Par quoi se termine une chaîne ? `"ESIEA"` et `"esiea"` en hexadécimal, et la taille de `"ESIEA"` ? Quelle opération passe une majuscule en minuscule ?

</div>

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

## Exercice 5 : en assembleur

<div class="enonce">

Que contient `esi` après `mov esi, offset aEsiea` ? `'R'` → `'r'` dans `al` ? Que fait la suite `mov al, [esi]` / `or al, 20h` / `mov [esi], al` ?

</div>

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

<div class="enonce">

Ces calculs en assembleur, résultat dans `eax` ; `a = 0` sans `mov`. Que donne `xor eax, eax`, et pourquoi les compilateurs le préfèrent ?

</div>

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

<div class="enonce">

Quelle expression C renvoie `int f(int a, int b)` ?

</div>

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

## Exercice 6 : suivre les registres

<div class="enonce">

Que valent `eax` et `ecx` à la fin ?

</div>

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

<div class="enonce">

Annotez chaque ligne. Le C teste `a > b` : pourquoi lit-on `jle` ?

</div>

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

<div class="enonce">

Après `cmp a, b` : quand chaque saut est-il pris ? Signé ou non signé ?

</div>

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

<div class="enonce">

Le C équivalent ? À quoi reconnaît-on une boucle dans un listing ?

</div>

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

<div class="enonce">

Où vont les variables locales ? Un bloc de `malloc` ? Pourquoi les deux ? Quelles instructions pour la pile, et comment évolue `esp` ?

</div>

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

<div class="enonce">

Que contient chaque emplacement ? Que fait `call`, et l'inverse ? Qui retire les arguments en `cdecl`, en `stdcall` ? Le registre de retour ?

</div>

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

<div class="enonce">

Traduisez `r = addition(2, 3);` en `cdecl`, avec `r` en `[ebp-4]`.

</div>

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

<div class="enonce">

Combien d'arguments, de variables locales ? Le type de l'argument ? Le C, et la fonction de la bibliothèque standard ?

</div>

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

---

<!-- _class: fin -->

# Avez-vous des questions ?

<!--
Fin de la correction obligatoire : place aux questions de la salle.
La suite (« Si vous avez fini ») est facultative : à montrer seulement s'il reste du temps.
-->

---

<!-- _class: chapitre -->

### +

# Si vous avez fini

<!--
Non corrigé en séance : à montrer seulement s'il reste du temps.
-->

---

## Si vous avez fini : fonction B

<div class="enonce">

Que représentent `[ebp+8]`, `[ebp+12]`, `[ebp-4]` et `[ebp-8]` ? À quoi sert le `*4` ? Le C ?

</div>

<style scoped>
pre { font-size: 15px; line-height: 1.17; }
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

## Si vous avez fini : la division sur 8 bits

<div class="enonce">

`ax = 10`, `bl = 2` : que fait `div bl` ? Où sont le quotient et le reste ?

</div>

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

## Si vous avez fini : la bibliothèque C

<div class="enonce">

Ce que fait chaque fonction et ce qu'elle renvoie. Pourquoi se méfier de `strcpy` et de `scanf("%s", …)` ?

</div>

<style scoped>
table { font-size: 17px; }
td, th { padding: 5px 14px; }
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

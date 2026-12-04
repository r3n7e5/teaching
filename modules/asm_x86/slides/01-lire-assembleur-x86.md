---
marp: true
theme: eliden
paginate: true
title: "Assembleur x86 : lire le code que produit le compilateur"
lang: fr-FR
---

<style>
/* Cours de C et d'assembleur : pas de ligatures, on doit voir <=, ==, != et -> tels qu'on les tape. */
code, pre, pre code { font-variant-ligatures: none; }
/* Titres classiques (pas de commandes shell ici) : l'invite « $ » du thème devient « ; », le commentaire de l'assembleur. */
h2::before { content: "; "; }
</style>

<!-- _class: titre -->
<!-- _paginate: skip -->

### Assembleur x86

# Lire le code que produit le compilateur

**Renan DARCEL**

<!--
⏱ 1h30 en tout. Les repères de temps sont en tête de chaque chapitre.
But du module : à la fin, chacun sait LIRE un listing x86 32 bits et retrouver le C qui se cache derrière. On n'écrit pas d'assembleur.
Fil conducteur : chaque diapo met le C à côté de l'assembleur. Le TP1 reprend la même logique, question par question.
-->

---

<!-- formateur -->

## Présentation

<div class="cartes trois">
<div>

**D'où je viens**

Ancien élève de l'ESIEA : j'étais assis à votre place.

</div>
<div>

**Ce que j'ai fait**

La sécurité au ministère des Armées, comme ingénieur puis manager. Puis entrepreneur, dans l'édition de logiciels.

</div>
<div>

**Pourquoi je suis là**

Formateur depuis plus de dix ans, en MS-SSI puis en Bachelor Cybersécurité : transmettre ce que le terrain apprend.

</div>
</div>

<div class="question">Et vous : qui a déjà ouvert un programme dans un désassembleur ?</div>

<!--
Diapo retirée de la version étudiant. À sauter si la promotion me connaît déjà (modules Linux).
À main levée : qui a fait du C cette année ? qui a déjà vu de l'assembleur (x86, ARM, MIPS) ? qui a déjà lancé IDA ou Ghidra ?
-->

---

## Sommaire

1. Pourquoi l'assembleur ?
2. Registres et mémoire
3. Les instructions
4. Conditions et boucles
5. La pile et les fonctions
6. Lire un listing

---

<!-- _class: chapitre -->

### 01

# Pourquoi l'assembleur ?

<!--
⏱ 0:00 → 0:12
-->

---

## Pourquoi lire l'assembleur ?

<div class="cartes">
<div>

**Rétro-ingénierie**

Comprendre un programme dont on n'a pas le code source : c'est le module suivant.

</div>
<div>

**Analyse de code malveillant**

Un rançongiciel n'est jamais livré avec ses sources.

</div>
<div>

**Recherche de vulnérabilités**

Un débordement de tampon se comprend sur la pile, pas dans le C.

</div>
<div>

**Culture système**

Savoir ce que la machine exécute vraiment, derrière le langage.

</div>
</div>

> Objectif du module : **lire** l'assembleur, pas l'écrire.

<!--
Insister : personne ne vous demandera d'écrire un programme en assembleur. En revanche IDA, Ghidra, gdb, x64dbg ne vous montrent que ça.
Le décompilateur (pseudo-C d'IDA ou de Ghidra) aide beaucoup, mais il se trompe : types faux, arguments manquants, code obscurci. Celui qui sait lire l'assembleur sait quand ne pas le croire.
Autres usages à citer si question : compatibilité (Samba a été écrit en étudiant le protocole de Microsoft), audit de sécurité d'un produit, forensique.
-->

---

## Du C au code machine

<div class="colonnes">
<div>

- Le **compilateur** traduit le C en assembleur
- L'**assembleur** traduit chaque instruction en octets : le **code machine**
- Le processeur n'exécute que ces octets

Le **désassembleur** fait le chemin inverse : des octets vers l'assembleur. Le C, lui, est perdu.

</div>
<div class="pile">
<div>Code source : reponse.c</div>
<div>Assembleur : reponse.s</div>
<div>Code machine : reponse.o</div>
<div>Processeur</div>
</div>
</div>

<!--
Ce qui disparaît à la compilation : les noms des variables locales, les types, les commentaires, la structure (if, for, while). Il reste des registres, des adresses et des sauts.
Ce qui reste souvent : les noms des fonctions importées (printf, strcmp…) et les chaînes de caractères. Ce sont les premiers points d'appui en rétro-ingénierie.
Désassembleur ≠ décompilateur : le désassembleur donne l'assembleur (traduction exacte), le décompilateur propose un pseudo-C (reconstruction, donc hypothèses).
-->

---

## Des octets et des instructions

<div class="colonnes">
<div>

```c
int reponse(void)
{
    return 42;
}
```

Une instruction = **1 à 15 octets**.

`2a 00 00 00` : la valeur 42 sur 4 octets, octet de poids faible en premier.

</div>
<div class="log">

```text
00000000 <reponse>:
 0: 55              push ebp
 1: 89 e5           mov  ebp,esp
 3: b8 2a 00 00 00  mov  eax,0x2a
 8: 5d              pop  ebp
 9: c3              ret
```

</div>
</div>

<!--
Sortie réelle (gcc 11, -m32 -O0). À refaire en démo : gcc -m32 -O0 -c reponse.c && objdump -d -M intel reponse.o
Colonne de gauche : l'adresse ; au milieu : les octets (opcodes) ; à droite : la traduction lisible. Assembleur et code machine, c'est la même information.
0x2a = 42. La valeur de retour d'une fonction est dans EAX : on y revient au chapitre 5.
Les deux premières instructions et les deux dernières reviennent dans presque toutes les fonctions : prologue et épilogue (chapitre 5).
-->

---

<!-- _class: frise -->

## Un peu d'histoire

- **1971** Intel 4004 : premier microprocesseur commercial, 4 bits
- **1978** Intel 8086, 16 bits : naissance de la famille **x86**
- **1985** Intel 80386 : passage au **32 bits** (EAX, EBX…)
- **2003** AMD Opteron : extension **64 bits** (x86-64), reprise ensuite par Intel
- **2020** Apple passe ses Mac à l'ARM : x86 n'est plus seul sur le poste de travail

Près de 50 ans de **compatibilité ascendante** : un programme 32 bits de 1995 s'exécute encore.

<!--
Volontairement court : l'ancienne version passait 10 diapos sur l'histoire (Boole, transistor, loi de Moore, portes logiques). À raconter à l'oral si le temps le permet.
C'est cette compatibilité qui explique les bizarreries du jeu d'instructions : registres découpés en morceaux de 8 et 16 bits, instructions héritées du 8086, encodage de longueur variable.
Pourquoi le 32 bits dans ce cours : c'est le plus simple à lire (arguments sur la pile), beaucoup de codes malveillants Windows sont encore en 32 bits, et les exercices du module de rétro-ingénierie le sont. Le 64 bits est abordé en fin de séance.
À VÉRIFIER avant de citer d'autres dates ou caractéristiques (fréquences, nombre de broches) : plusieurs étaient fausses dans l'ancien support.
-->

---

## CISC et RISC

| | CISC : x86 | RISC : ARM, RISC-V |
|---|---|---|
| Jeu d'instructions | très riche, des centaines d'instructions | réduit, instructions simples |
| Taille d'une instruction | variable : 1 à 15 octets | fixe : 4 octets (en général) |
| Accès mémoire | dans presque toute instruction | instructions dédiées (*load*, *store*) |
| Code produit | plus compact | plus long, plus régulier |
| Où | PC, serveurs | téléphones, embarqué, Mac récents |

**Bonne nouvelle :** une vingtaine d'instructions couvrent l'essentiel de ce que produit un compilateur.

<!--
CISC : Complex Instruction Set Computer ; RISC : Reduced Instruction Set Computer.
En interne, un processeur x86 moderne découpe ses instructions en micro-opérations de type RISC : la frontière est aujourd'hui surtout celle du jeu d'instructions visible.
Conséquence de la longueur variable pour le reverse : si on commence à désassembler un octet trop tôt ou trop tard, on lit des instructions différentes, toutes valides. Les protections anti-désassemblage en jouent.
Les réflexes acquis sur x86 se transposent : registres, pile, appels, sauts conditionnels existent partout.
-->

---

## Deux syntaxes : Intel et AT&T

Deux syntaxes pour les mêmes octets :

| | Intel | AT&T |
|---|---|---|
| Ordre | `mov eax, 42` : **destination, source** | `movl $42, %eax` : source, destination |
| Registres | `eax` | `%eax` |
| Constantes | `42`, `2Ah`, `0x2a` | `$42` |
| Mémoire | `[ebp-4]` | `-4(%ebp)` |
| Par défaut dans | IDA, Ghidra, x64dbg, doc Intel | gcc, gdb, objdump |

Dans ce cours : **syntaxe Intel**. `mov eax, 42` se lit `eax = 42`.

<!--
Moyen mnémotechnique : en Intel, on lit comme une affectation en C, la destination à gauche.
Passer les outils GNU en Intel : objdump -M intel ; gcc -masm=intel ; dans gdb : set disassembly-flavor intel.
Trois notations de l'hexadécimal à reconnaître : 0x2a (C, gdb), 2Ah (IDA, MASM), $0x2a (AT&T).
-->

---

<!-- _class: chapitre -->

### 02

# Registres et mémoire

<!--
⏱ 0:12 → 0:30
-->

---

## Les registres généraux

Un **registre** : une case mémoire **dans** le processeur. 8 registres généraux de 32 bits.

| Registre | Nom | Usage habituel dans le code compilé |
|---|---|---|
| `eax` | accumulateur | calculs, **valeur de retour** des fonctions |
| `ebx` | base | usage libre |
| `ecx` | compteur | compteur de boucle, décalages |
| `edx` | données | calculs, partie haute des multiplications et divisions |
| `esi` / `edi` | source / destination | copies de chaînes et de tableaux |
| `ebp` | *base pointer* | **base de la frame** de la fonction en cours |
| `esp` | *stack pointer* | **sommet de la pile** |

<!--
Analogie avec le C : les registres sont des variables globales, très rapides, en nombre limité, sans type. Tout calcul passe par eux.
Seuls ESP et EBP ont un rôle imposé par les conventions ; les autres noms sont historiques, mais les compilateurs respectent souvent ces habitudes (ECX compteur, ESI/EDI pour les copies).
« E » = extended : les registres 16 bits du 8086 (AX, BX…) étendus à 32 bits en 1985.
-->

---

## Un registre, trois tailles

<svg viewBox="0 0 1120 250" width="1120" height="250" xmlns="http://www.w3.org/2000/svg">
<text x="40" y="24" style="font-family:'JetBrains Mono',monospace;font-size:16px" fill="#5f6f75">bit 31</text>
<text x="560" y="24" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-size:16px" fill="#5f6f75">16 | 15</text>
<text x="820" y="24" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-size:16px" fill="#5f6f75">8 | 7</text>
<text x="1080" y="24" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-size:16px" fill="#5f6f75">bit 0</text>
<rect x="40" y="36" width="1040" height="56" fill="#0c3542"/>
<text x="560" y="72" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-size:24px;font-weight:600" fill="#f3f5f2">EAX : 32 bits (int, pointeur)</text>
<rect x="560" y="104" width="520" height="56" fill="#3d5f68"/>
<text x="820" y="140" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-size:24px;font-weight:600" fill="#f3f5f2">AX : 16 bits (short)</text>
<rect x="560" y="172" width="256" height="56" fill="#e7eef0"/>
<text x="688" y="208" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-size:24px;font-weight:600" fill="#0c3542">AH : 8 bits</text>
<rect x="824" y="172" width="256" height="56" fill="#f2a93b"/>
<text x="952" y="208" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-size:24px;font-weight:600" fill="#0c3542">AL : 8 bits</text>
</svg>

- `al`, `ax` et `eax` sont **le même registre**, vu sur 8, 16 ou 32 bits
- Même découpage pour `ebx`, `ecx`, `edx` ; `si`, `di`, `bp`, `sp` en 16 bits seulement
- Voir `al` dans un listing : on manipule très probablement un **`char`**

<!--
Question à la salle : EAX vaut 0x12345678. Que valent AX, AH, AL ? → 0x5678, 0x56, 0x78.
Écrire dans AL ne touche pas aux 24 bits du haut de EAX. D'où les instructions d'extension : movzx (complète avec des zéros, type non signé) et movsx (recopie le bit de signe, type signé).
-->

---

## EIP et les drapeaux

<div class="colonnes">
<div>

**`eip`** : pointeur d'instruction

- adresse de la **prochaine instruction**
- jamais modifié directement : seulement par les sauts, `call` et `ret`

**`eflags`** : les drapeaux

- des bits mis à jour par les calculs
- lus par les **sauts conditionnels**

</div>
<div>

| Drapeau | Vaut 1 quand le résultat… |
|---|---|
| `ZF` *zero* | est nul |
| `SF` *sign* | est négatif |
| `CF` *carry* | déborde en **non signé** |
| `OF` *overflow* | déborde en **signé** |

</div>
</div>

<!--
Prendre le contrôle d'EIP, c'est prendre le contrôle du programme : tout le principe d'un débordement de tampon sur la pile.
ZF est de loin le plus utilisé : « le résultat est nul » veut aussi dire « les deux valeurs comparées sont égales ».
Registres de segment (CS, DS, SS, ES, FS, GS) : hérités du 8086, presque invisibles aujourd'hui. À connaître seulement : FS (32 bits) et GS (64 bits) servent à Windows pour atteindre les structures du thread (TEB, PEB), ce qui revient dans les techniques d'anti-débogage.
-->

---

## Des types du C aux tailles

Le processeur ne connaît pas les types du C : seulement des **tailles**.

| Type C (32 bits) | Taille | Mot-clé assembleur | Registre typique |
|---|---|---|---|
| `char` | 1 octet | `byte ptr` | `al` |
| `short` | 2 octets | `word ptr` | `ax` |
| `int`, `long`, `float` | 4 octets | `dword ptr` | `eax` |
| pointeur (`char *`, `int *`…) | 4 octets | `dword ptr` | `eax` |
| `long long`, `double` | 8 octets | `qword ptr` | `edx:eax` |

`mov byte ptr [eax], 0` et `mov dword ptr [eax], 0` : même adresse, mais 1 ou 4 octets écrits.

<!--
Le « mot » (word) fait 16 bits : c'est la taille des registres du 8086, et le vocabulaire est resté. dword = double word, qword = quad word.
Signé ou non signé ? Rien ne le dit dans les données : c'est le choix des instructions qui le trahit (jl ou jb, sar ou shr, movsx ou movzx). On y revient au chapitre 4.
En 64 bits : les pointeurs passent à 8 octets ; int reste à 4 ; long vaut 8 sous Linux et 4 sous Windows.
Les flottants passent par des registres à part (x87, SSE) : hors programme.
-->

---

## Little-endian

<div class="colonnes">
<div>

```c
int x = 0x12345678;   // rangé à 0x1000
```

| Adresse | Octet |
|---|---|
| `0x1000` | `78` |
| `0x1001` | `56` |
| `0x1002` | `34` |
| `0x1003` | `12` |

</div>
<div>

x86 est ***little-endian*** : l'octet de **poids faible** à l'adresse la plus **basse**.

- un entier se lit « à l'envers » dans un éditeur hexadécimal
- une chaîne de caractères, elle, reste dans l'ordre : ce sont des octets isolés

<div class="question">Quels octets pour <code>mov eax, 1</code> ?</div>

</div>
</div>

<!--
Réponse : b8 01 00 00 00 (b8 = mov eax, constante sur 32 bits ; puis 1 sur 4 octets, poids faible d'abord). On l'a vu avec 42 sur la diapo « Des octets et des instructions ».
Le réseau, lui, est big-endian (« network byte order ») : d'où htons() et htonl() en programmation réseau.
Piège classique du TP1 : une chaîne écrite par un mov de 4 octets apparaît inversée dans la constante (mov dword ptr [eax], 53494541h écrit « AEIS » en mémoire).
-->

---

## L'organisation de la mémoire

<div class="colonnes d-1-2">
<div>

| Zone | En C |
|---|---|
| **Code** (`.text`) | les fonctions |
| **Données** (`.data`, `.bss`) | variables globales, chaînes |
| **Tas** (*heap*) | `malloc`, `free` |
| **Pile** (*stack*) | **variables locales**, arguments |

Une *frame* de pile par appel de fonction : elle contient aussi l'**adresse de retour**.

</div>
<div class="pile">
<div>Code, puis données</div>
<div>Tas : vers les adresses hautes</div>
<div>Bibliothèques partagées</div>
<div>Pile : vers les adresses basses</div>
</div>
</div>

<!--
Convention de tout le module : adresses basses en haut, comme dans IDA, x64dbg ou gdb. Les flèches du thème n'indiquent ici que l'ordre de lecture. Le tas et la pile grandissent l'un vers l'autre.
Chaque processus a son propre espace d'adressage virtuel de 4 Go en 32 bits. Démo possible sous Linux : cat /proc/self/maps.
Bibliothèques partagées : .dll sous Windows, .so sous Linux.
À retenir pour lire un listing : une adresse fixe (0x00403000) = variable globale ou chaîne ; [ebp-…] = variable locale ; [ebp+…] = argument ; une adresse rendue par malloc dans EAX = tas.
-->

---

<!-- _class: chapitre -->

### 03

# Les instructions

<!--
⏱ 0:30 → 0:55
-->

---

## mov : copier

`mov destination, source` : **copie** la source dans la destination. C'est l'affectation `=` du C.

| Assembleur | Équivalent C | |
|---|---|---|
| `mov eax, 1337h` | `a = 0x1337;` | une constante |
| `mov eax, ebx` | `a = b;` | de registre à registre |
| `mov eax, [ebx]` | `a = *p;` | **lecture** en mémoire |
| `mov [ebx], eax` | `*p = a;` | **écriture** en mémoire |
| `mov byte ptr [ebx], 41h` | `*s = 'A';` | écriture d'un seul octet |

Les **crochets** `[ ]` = « ce qu'il y a **à cette adresse** » : c'est l'étoile `*` du C.

<!--
mov ne déplace rien malgré son nom : la source est inchangée.
Interdit : mov [a], [b] (pas de mémoire vers mémoire). D'où le va-et-vient permanent par EAX dans le code non optimisé : lire dans un registre, puis écrire.
C'est de très loin l'instruction la plus fréquente : dans un programme ordinaire, une instruction sur trois environ. (À VÉRIFIER si on veut donner un chiffre précis.)
-->

---

## Les crochets : accéder à la mémoire

Entre crochets, une **adresse calculée** : `[base + index * taille + décalage]`

| Assembleur | Équivalent C | On reconnaît… |
|---|---|---|
| `[ebp-4]` | `x` | une **variable locale** |
| `[ebp+8]` | `arg1` | un **argument** de la fonction |
| `[eax]` | `*p` | un pointeur déréférencé |
| `[eax+ecx]` | `s[i]` | un tableau de `char` |
| `[eax+ecx*4]` | `t[i]` | un tableau d'`int` (4 octets par case) |
| `[eax+8]` | `p->champ` | un champ de structure |
| `[403000h]` | `g` | une variable globale |

<!--
La taille (scale) ne peut valoir que 1, 2, 4 ou 8 : les tailles des types de base. Un « *4 » dans des crochets = tableau d'entiers ou de pointeurs, presque à coup sûr.
IDA renomme les décalages : [ebp+var_4] pour une variable locale (var_4 = -4), [ebp+arg_0] pour le premier argument (arg_0 = +8). On le verra au TP2.
Exemple de structure : struct point { int x; int y; } ; p->y se lit [eax+4].
-->

---

## lea : calculer une adresse

`lea` (*load effective address*) calcule l'adresse entre crochets, **sans lire la mémoire**.

<div class="colonnes">
<div>

```nasm
mov eax, [ebp-8]   ; eax = a
lea eax, [ebp-8]   ; eax = &a
```

- `mov` : le **contenu** de la case
- `lea` : l'**adresse** de la case, le `&` du C

</div>
<div>

Aussi détourné pour **calculer** :

```nasm
lea eax, [eax+eax*2]   ; eax = eax * 3
lea edx, [eax+1Ch]     ; edx = eax + 28
lea eax, [ecx+edx]     ; eax = ecx + edx
```

</div>
</div>

<div class="attention">

Seule instruction où les crochets ne veulent **pas** dire « accès mémoire ».

</div>

<!--
Usage n° 1 dans le code compilé : passer l'adresse d'une variable locale à une fonction. scanf("%d", &n) donne lea eax, [ebp-8] / push eax / … / call scanf.
Usage n° 2 : une addition ou une petite multiplication en une seule instruction, sans toucher aux drapeaux.
-->

---

## add, sub, imul : calculer

<div class="colonnes">
<div>

| Assembleur | Équivalent C |
|---|---|
| `add eax, 9` | `a += 9;` |
| `sub eax, ebx` | `a -= b;` |
| `inc eax` / `dec eax` | `a++;` / `a--;` |
| `neg eax` | `a = -a;` |
| `imul eax, ecx` | `a *= c;` |
| `mul ecx` | `edx:eax = eax * ecx` |

</div>
<div>

Le résultat remplace la **destination** : l'opérande de gauche.

`c = a + b;` devient trois instructions :

```nasm
mov eax, [ebp-4]    ; a
add eax, [ebp-8]    ; + b
mov [ebp-12], eax   ; c = …
```

</div>
</div>

<!--
Une ligne de C = souvent trois instructions : charger, calculer, ranger.
Toutes ces instructions mettent à jour les drapeaux (ZF, SF, CF, OF).
mul et div ont des opérandes implicites (EAX, EDX) : c'est une source d'erreur de lecture classique, il faut le savoir.
-->

---

## idiv, div : diviser

La division a des opérandes **implicites** : on divise `edx:eax`.

<div class="colonnes">
<div>

```nasm
mov  eax, [ebp+8]         ; a
cdq                       ; prépare edx
idiv dword ptr [ebp+12]   ; / b
```

Après `idiv` :

- **`eax`** = quotient : `a / b`
- **`edx`** = reste : `a % b`

</div>
<div>

| | Signé | Non signé |
|---|---|---|
| Diviser | `idiv` | `div` |
| Préparer `edx` | `cdq` | `xor edx, edx` |

Un `mov eax, edx` juste après une division : le programme voulait le **modulo**.

</div>
</div>

<!--
Sortie réelle de gcc -m32 -O0 pour int divise(int a, int b) { return a / b; }.
cdq (convert double to quad) étend le signe de EAX dans EDX : EDX vaut 0 si EAX est positif, 0xFFFFFFFF sinon.
Sur 8 bits : div bl divise AX par BL, quotient dans AL, reste dans AH (question du TP1).
Division par zéro : exception matérielle (#DE) ; sous Linux le programme reçoit SIGFPE.
Dès qu'on active l'optimisation, une division par une constante est remplacée par une multiplication par un « nombre magique » suivie de décalages : savoir que ça existe pour ne pas rester bloqué devant.
-->

---

## and, or, xor : bit à bit

Opérations **bit à bit** : `and`, `or`, `xor`, `not`. Mêmes opérateurs qu'en C : `&`, `|`, `^`, `~`.

<div class="colonnes">
<div>

| a | b | `and` | `or` | `xor` |
|---|---|---|---|---|
| 0 | 0 | 0 | 0 | 0 |
| 0 | 1 | 0 | 1 | 1 |
| 1 | 0 | 0 | 1 | 1 |
| 1 | 1 | 1 | 1 | 0 |

</div>
<div>

Idiomes à reconnaître :

```nasm
xor  eax, eax    ; eax = 0
test eax, eax    ; eax == 0 ?
and  eax, 0FFh   ; garde l'octet bas
or   al, 20h     ; 'A' devient 'a'
xor  al, 55h     ; masque par une clé
```

</div>
</div>

<!--
xor eax, eax est LA façon de mettre un registre à zéro : 2 octets au lieu de 5 pour mov eax, 0. On la voit avant presque tous les « return 0 ».
xor est réversible : (x ^ k) ^ k = x. C'est la brique de base du chiffrement artisanal des codes malveillants, et des exercices du module de rétro-ingénierie.
and = masque (garder certains bits) ; or = forcer des bits à 1 ; xor = inverser des bits.
0x20 est l'écart entre 'A' (0x41) et 'a' (0x61) dans la table ASCII.
-->

---

## shl, shr, sar : décaler

<div class="colonnes">
<div>

| Assembleur | Équivalent C |
|---|---|
| `shl eax, 3` | `a << 3` : `a * 8` |
| `shr eax, 1` | `a >> 1` (non signé) : `a / 2` |
| `sar eax, 1` | `a >> 1` (**signé**) |
| `rol` / `ror` | rotation : pas d'opérateur en C |

</div>
<div>

- Décaler de **n** vers la gauche = multiplier par **2ⁿ**
- `shr` fait entrer des **zéros** ; `sar` recopie le **bit de signe**
- `rol` / `ror` : les bits sortis rentrent de l'autre côté

</div>
</div>

<div class="astuce">

Beaucoup de `rol`, `ror` et `xor` dans une fonction : c'est très probablement de la **cryptographie** ou un calcul d'empreinte.

</div>

<!--
gcc écrit sal au lieu de shl : c'est exactement la même instruction (même opcode).
sar ou shr : un indice sur le type de la variable, signée ou non.
Exemple : -8 >> 1 en signé donne -4 (sar) ; le même motif de bits traité en non signé (shr) donne 0x7FFFFFFC.
Les compilateurs remplacent les multiplications et divisions par des puissances de 2 par des décalages, même sans optimisation.
-->

---

## À vous : que vaut eax ?

```nasm
mov  eax, 5
mov  ecx, eax
shl  ecx, 2
add  eax, ecx
xor  ecx, ecx
dec  eax
```

<div class="question">Que valent <code>eax</code> et <code>ecx</code> à la fin ?</div>

<!--
⏱ 2 minutes, à faire chercher à la salle avant de dérouler.
eax = 5 ; ecx = 5 ; ecx = 20 ; eax = 25 ; ecx = 0 ; eax = 24.
Réponse : eax = 24 (0x18), ecx = 0.
Variante : et ZF après le dec ? → 0, le résultat (24) n'est pas nul. Transition vers le chapitre suivant.
-->

---

<!-- _class: chapitre -->

### 04

# Conditions et boucles

<!--
⏱ 0:55 → 1:08
-->

---

## cmp et test : comparer

En assembleur, pas de `if` : on **compare**, puis on **saute**.

<div class="colonnes">
<div>

**1. Comparer** : positionne les drapeaux

- `cmp a, b` : calcule `a - b`, jette le résultat
- `test a, b` : calcule `a & b`, jette le résultat

</div>
<div>

**2. Sauter** : lit les drapeaux

- `jmp` : toujours, c'est le `goto` du C
- `je`, `jne`, `jl`, `ja`… : seulement si la condition est vraie

</div>
</div>

```nasm
cmp  dword ptr [ebp+8], 0     ; arg1 == 0 ?
jne  suite                    ; non : on saute
mov  eax, 1                   ; oui : exécuté seulement si arg1 == 0
suite:
```

<!--
cmp est un sub qui ne range pas son résultat ; test est un and qui ne range pas son résultat. Seuls les drapeaux comptent.
a == b ⇔ a - b == 0 ⇔ ZF = 1 : d'où les deux noms du même saut, je (jump if equal) et jz (jump if zero).
test eax, eax : façon courte d'écrire cmp eax, 0. Typique après un appel : if (strcmp(a, b) == 0), if (p == NULL).
-->

---

## Les sauts conditionnels

| En C, après `cmp a, b` | Signé | Non signé |
|---|---|---|
| `a == b` | `je` / `jz` | `je` / `jz` |
| `a != b` | `jne` / `jnz` | `jne` / `jnz` |
| `a < b` | `jl` *less* | `jb` *below* |
| `a <= b` | `jle` | `jbe` |
| `a > b` | `jg` *greater* | `ja` *above* |
| `a >= b` | `jge` | `jae` |

- ***less* / *greater*** : entiers **signés** (`int`)
- ***below* / *above*** : entiers **non signés** (`unsigned`, tailles, adresses)

<!--
Synonymes qu'on croisera selon l'outil : jb = jnae = jc ; jae = jnb = jnc ; ja = jnbe ; jl = jnge ; jg = jnle. IDA et gcc ne choisissent pas toujours le même nom.
Lire jb ou ja dans un listing donne une information de type : la variable est non signée (ou c'est une adresse, une taille).
Sécurité : 0xFFFFFFFF vaut -1 en signé (plus petit que tout) et 4 294 967 295 en non signé (plus grand que tout). Une vérification de taille faite avec le mauvais saut laisse passer -1 : source classique de débordement.
-->

---

## if / else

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

Le compilateur **inverse** la condition : il saute par-dessus le bloc quand elle est **fausse**.

</div>
<div class="log">

```nasm
  mov  eax, [ebp+8]    ; a
  cmp  eax, [ebp+12]   ; a ? b
  jle  sinon           ; a <= b
  mov  eax, [ebp+8]    ; return a
  jmp  fin
sinon:
  mov  eax, [ebp+12]   ; return b
fin:
  pop  ebp
  ret
```

</div>
</div>

<!--
Sortie réelle de gcc -m32 -O0 (étiquettes renommées, prologue retiré).
Point à faire trouver : le C dit « > », l'assembleur dit jle (« <= »). Pour retrouver le C, on inverse le saut.
Le jmp fin qui saute par-dessus le bloc « sinon » est la signature d'un if / else. Sans else : un seul saut conditionnel, pas de jmp.
Signé : jle (les arguments sont des int). Avec des unsigned, on aurait eu jbe.
Dans IDA, la vue graphe dessine ces blocs avec une flèche verte (saut pris) et une rouge (saut non pris).
-->

---

## while et for

<div class="colonnes">
<div>

```c
int i = 0;
while (i < 10)
    i++;
```

Une boucle = un saut **vers l'arrière**.

- initialisation
- saut vers le **test**
- corps, puis test, et on remonte

</div>
<div class="log">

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
</div>

<div class="question">Pourquoi <code>9</code> alors que le C dit <code>10</code> ?</div>

<!--
Sortie réelle de gcc -m32 -O0.
Réponse : i < 10 et i <= 9 sont équivalents pour un entier ; le compilateur a choisi la seconde forme. Ne pas chercher une traduction mot à mot : on retrouve un C équivalent, pas forcément le C d'origine.
Un for donne exactement la même forme : for (i = 0; i < 10; i++) et ce while sont indiscernables une fois compilés.
Reconnaître une boucle : chercher le saut qui remonte (adresse de destination plus petite que celle du saut).
Le switch : soit une suite de cmp / je, soit une table de sauts (jmp dword ptr [table+eax*4]).
-->

---

<!-- _class: chapitre -->

### 05

# La pile et les fonctions

<!--
⏱ 1:08 → 1:25. Le chapitre le plus important pour la suite : prendre le temps de dérouler l'exemple inc au tableau.
-->

---

## push et pop : la pile

<div class="colonnes">
<div>

La **pile** : une zone mémoire **LIFO** (dernier entré, premier sorti).

- `esp` pointe sur le **sommet**
- elle grandit vers les adresses **basses**

| Instruction | Effet |
|---|---|
| `push eax` | `esp -= 4`, puis `[esp] = eax` |
| `pop eax` | `eax = [esp]`, puis `esp += 4` |
| `sub esp, 16` | réserve 16 octets |
| `add esp, 16` | les libère |

</div>
<div>

<svg viewBox="0 0 500 360" width="500" height="360" xmlns="http://www.w3.org/2000/svg">
<text x="250" y="20" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:16px" fill="#5f6f75">adresses basses</text>
<rect x="130" y="32" width="240" height="52" fill="#fff" stroke="#0c3542" stroke-dasharray="6 5"/>
<rect x="130" y="84" width="240" height="52" fill="#fff" stroke="#0c3542" stroke-dasharray="6 5"/>
<text x="250" y="117" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:17px" fill="#5f6f75">prochain push</text>
<rect x="130" y="136" width="240" height="52" fill="#f2a93b" stroke="#0c3542"/>
<text x="250" y="169" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-size:20px;font-weight:600" fill="#0c3542">0x00000002</text>
<text x="384" y="169" style="font-family:'JetBrains Mono',monospace;font-size:20px;font-weight:600" fill="#b0700e">← esp</text>
<rect x="130" y="188" width="240" height="52" fill="#e7eef0" stroke="#0c3542"/>
<text x="250" y="221" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-size:20px" fill="#0c3542">0x00000003</text>
<rect x="130" y="240" width="240" height="52" fill="#e7eef0" stroke="#0c3542"/>
<text x="250" y="273" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-size:20px" fill="#0c3542">...</text>
<text x="250" y="322" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:16px" fill="#5f6f75">adresses hautes</text>
<text x="250" y="346" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:16px" fill="#5f6f75">après push 3, puis push 2</text>
</svg>

</div>
</div>

<!--
Empiler fait DIMINUER ESP : c'est contre-intuitif. Le schéma place les adresses basses en haut (comme IDA, x64dbg, gdb) : la pile monte quand on empile, comme une pile d'assiettes.
La pile sert à trois choses : passer les arguments, mémoriser l'adresse de retour, loger les variables locales.
pop ne « supprime » rien : la valeur reste en mémoire sous ESP jusqu'à être écrasée par le prochain push. D'où les variables locales non initialisées qui contiennent « n'importe quoi ».
-->

---

## call et ret : appeler une fonction

<div class="colonnes">
<div>

**`call fonction`**

1. empile l'**adresse de retour** : celle de l'instruction qui suit le `call`
2. saute à `fonction`

**`ret`**

1. dépile cette adresse dans `eip`
2. l'exécution reprend après le `call`

</div>
<div>

```c
r = add(2, 3);
```

```nasm
push 3             ; 2e argument
push 2             ; 1er argument
call add
add  esp, 8        ; nettoyage
mov  [ebp-4], eax  ; r = retour
```

</div>
</div>

Arguments empilés **de droite à gauche** · valeur de retour dans **`eax`**

<!--
C'est la convention cdecl, celle du C par défaut en 32 bits : arguments sur la pile, de droite à gauche, et c'est l'appelant qui nettoie (add esp, 8).
Compter les arguments d'une fonction inconnue : compter les push avant le call, ou diviser par 4 le add esp qui suit.
L'adresse de retour est une donnée comme une autre, posée sur la pile à côté des variables locales : l'écraser, c'est choisir où le programme continuera. Ce sera le sujet des modules d'exploitation.
-->

---

## Un appel complet : inc(10)

<div class="colonnes">
<div>

```c
int inc(int arg)
{
    int var;

    var = arg + 1;
    return var;
}

int main()
{
    inc(10);
    return 0;
}
```

</div>
<div class="log">

```nasm
_main:
  push ebp
  mov  ebp, esp
  push 10          ; l'argument
  call inc
  add  esp, 4      ; nettoyage
  xor  eax, eax    ; return 0
  pop  ebp
  retn
```

</div>
</div>

<!--
Listing produit par Visual Studio sans optimisation (/Od), tel qu'IDA l'affiche : c'est l'exemple de l'ancien support.
retn = ret (« return near ») : notation d'IDA.
Dérouler au tableau l'état de la pile instruction par instruction : après push 10, après call (adresse de retour empilée), puis passer à la diapo suivante pour l'intérieur de inc.
-->

---

## La frame : prologue et épilogue

<div class="colonnes">
<div>

**Prologue** : ouvre la *frame*

```nasm
push ebp        ; sauve l'ancien ebp
mov  ebp, esp   ; nouvelle base
sub  esp, 8     ; place des locales
```

**Épilogue** : la referme

```nasm
mov  esp, ebp   ; libère les locales
pop  ebp        ; restaure l'appelant
ret
```

</div>
<div>

<svg viewBox="0 0 500 380" width="500" height="380" xmlns="http://www.w3.org/2000/svg">
<text x="250" y="18" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:16px" fill="#5f6f75">adresses basses</text>
<rect x="150" y="28" width="230" height="50" fill="#f2a93b" stroke="#0c3542"/>
<text x="265" y="60" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:18px" fill="#0c3542">2e variable locale</text>
<text x="140" y="60" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-size:18px" fill="#0c3542">[ebp-8]</text>
<text x="392" y="60" style="font-family:'JetBrains Mono',monospace;font-size:19px;font-weight:600" fill="#b0700e">← esp</text>
<rect x="150" y="78" width="230" height="50" fill="#fdf1dd" stroke="#0c3542"/>
<text x="265" y="110" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:18px" fill="#0c3542">1re variable locale</text>
<text x="140" y="110" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-size:18px" fill="#0c3542">[ebp-4]</text>
<rect x="150" y="128" width="230" height="50" fill="#0c3542" stroke="#0c3542"/>
<text x="265" y="160" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:18px" fill="#f3f5f2">ancien ebp</text>
<text x="140" y="160" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-size:18px" fill="#0c3542">[ebp]</text>
<text x="392" y="160" style="font-family:'JetBrains Mono',monospace;font-size:19px;font-weight:600" fill="#0c3542">← ebp</text>
<rect x="150" y="178" width="230" height="50" fill="#3d5f68" stroke="#0c3542"/>
<text x="265" y="210" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:18px" fill="#f3f5f2">adresse de retour</text>
<text x="140" y="210" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-size:18px" fill="#0c3542">[ebp+4]</text>
<rect x="150" y="228" width="230" height="50" fill="#e7eef0" stroke="#0c3542"/>
<text x="265" y="260" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:18px" fill="#0c3542">1er argument</text>
<text x="140" y="260" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-size:18px" fill="#0c3542">[ebp+8]</text>
<rect x="150" y="278" width="230" height="50" fill="#e7eef0" stroke="#0c3542"/>
<text x="265" y="310" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:18px" fill="#0c3542">2e argument</text>
<text x="140" y="310" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-size:18px" fill="#0c3542">[ebp+12]</text>
<text x="250" y="358" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:16px" fill="#5f6f75">adresses hautes</text>
</svg>

</div>
</div>

<!--
LA diapo à retenir : décalages positifs par rapport à EBP, les arguments ; décalages négatifs, les variables locales. Pile dessinée adresses basses en haut, comme dans un débogueur : elle grandit vers le haut du schéma.
EBP ne bouge pas pendant toute la fonction, alors qu'ESP varie à chaque push : c'est pour ça qu'on repère tout par rapport à EBP.
gcc écrit l'épilogue en une instruction : leave = mov esp, ebp + pop ebp.
Dans IDA : [ebp+arg_0] = [ebp+8], [ebp+arg_4] = [ebp+12], [ebp+var_4] = [ebp-4].
Dès qu'on optimise, le compilateur peut se passer d'EBP et tout adresser par ESP : plus difficile à lire, mais le principe reste le même.
-->

---

## Dans la fonction inc

<div class="colonnes">
<div>

```c
int inc(int arg)
{
    int var;

    var = arg + 1;
    return var;
}
```

- `arg_0` = +8 : le 1er argument
- `var_4` = -4 : la variable locale
- résultat dans **`eax`**

</div>
<div class="log">

```nasm
inc:
  push ebp
  mov  ebp, esp
  push ecx              ; réserve var
  mov  eax, [ebp+arg_0] ; arg
  add  eax, 1           ; + 1
  mov  [ebp+var_4], eax ; var = …
  mov  eax, [ebp+var_4] ; return var
  mov  esp, ebp
  pop  ebp
  retn
```

</div>
</div>

<!--
Listing Visual Studio /Od vu par IDA (exemple de l'ancien support).
push ecx : la valeur de ECX n'a aucune importance, c'est une façon courte (1 octet) d'écrire sub esp, 4 pour réserver 4 octets.
Remarquer l'aller-retour inutile : on range EAX dans var, puis on le relit aussitôt. Sans optimisation, le compilateur traduit ligne par ligne : c'est ce qui rend ce code facile à lire.
Avec optimisation, toute la fonction devient : mov eax, [esp+4] / inc eax / ret.
Méthode appliquée : 1) prologue ; 2) un argument, une locale ; 3) le calcul ; 4) valeur de retour dans EAX ; 5) épilogue.
-->

---

## Les conventions d'appel

Une **convention d'appel** fixe : où sont les arguments, qui nettoie la pile, où est le résultat.

| Convention | Arguments | Qui nettoie la pile | On la reconnaît à… |
|---|---|---|---|
| **cdecl** | pile, de droite à gauche | l'**appelant** | `add esp, N` après le `call` |
| **stdcall** | pile, de droite à gauche | la fonction **appelée** | `ret N` à la fin de la fonction |
| **fastcall** | `ecx`, `edx`, puis la pile | la fonction appelée | arguments lus dans `ecx`, `edx` |

- **cdecl** : le C par défaut · **stdcall** : toute l'**API Windows** (`MessageBoxA`, `CreateFileA`…)
- Dans tous les cas, la valeur de retour est dans **`eax`**

<!--
ABI (Application Binary Interface) : l'ensemble de ces règles, plus la taille des types, l'alignement, les registres à préserver.
Registres que la fonction appelée doit rendre intacts : EBX, ESI, EDI, EBP. D'où les push ebx / push esi / push edi en début de fonction et les pop en fin. EAX, ECX, EDX peuvent être écrasés par tout appel.
thiscall (C++ sous Windows) : le pointeur this est passé dans ECX.
-->

---

## Et en 64 bits ?

**x86-64** : le même langage, en plus large.

| | 32 bits | 64 bits |
|---|---|---|
| Registres | `eax`… `esp`, `eip` | `rax`… `rsp`, `rip`, plus `r8` à `r15` |
| Pointeur | 4 octets | 8 octets |
| Arguments | sur la **pile** | d'abord dans des **registres** |
| Windows | cdecl, stdcall… | `rcx`, `rdx`, `r8`, `r9`, puis la pile |
| Linux | cdecl | `rdi`, `rsi`, `rdx`, `rcx`, `r8`, `r9`, puis la pile |

Mêmes instructions, même pile, même prologue, retour dans **`rax`**.

<!--
eax reste utilisable en 64 bits : c'est la moitié basse de rax. r8d = les 32 bits bas de r8.
Écrire dans un registre 32 bits (mov eax, …) met à zéro la moitié haute du registre 64 bits : particularité à connaître.
Ce qui change pour la lecture : on ne compte plus les push pour trouver les arguments, on regarde quels registres sont chargés juste avant le call.
Windows réserve en plus 32 octets sur la pile avant chaque appel (shadow space) : d'où les sub rsp, 20h ou 30h.
Le bonus du TP2 est un listing 64 bits Windows.
-->

---

<!-- _class: chapitre -->

### 06

# Lire un listing

<!--
⏱ 1:25 → 1:30
-->

---

## Une méthode de lecture

1. **Délimiter** la fonction : prologue `push ebp / mov ebp, esp`, épilogue `pop ebp / ret`
2. **Compter** : les arguments `[ebp+8]`, `[ebp+12]`… et les variables locales `[ebp-4]`…
3. **Repérer les appels** (`call`) et les **chaînes** : ce sont les meilleurs indices
4. **Repérer les sauts** : vers l'avant, un `if` ; vers l'arrière, une boucle
5. **Suivre `eax`** jusqu'au `ret` : c'est la valeur de retour
6. **Réécrire** en pseudo-C, puis renommer les variables au fur et à mesure

<div class="astuce">

On ne lit pas tout. On formule une **hypothèse** (« ça ressemble à un `strlen` ») et on la vérifie.

</div>

<!--
C'est la méthode que suit le TP2, pas à pas, sur deux fonctions.
La méthodologie complète (analyse statique, puis dynamique avec un débogueur) est l'objet du module de rétro-ingénierie.
Conseil de travail : papier et crayon, une colonne par registre, une case par variable de pile.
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
La même table est en annexe du TP1 : inutile de la recopier.
-->

---

<!-- _class: sombre -->

<div class="punch">

L'assembleur ne se lit pas ligne par ligne.

On y cherche **le C qui a été compilé**.

</div>

<!--
Transition vers les TP.
TP1 : révisions de C, chaque notion mise en face de sa forme assembleur. Sur papier, un compilateur en ligne en appui.
TP2 : lire deux fonctions complètes et retrouver le C, puis fabriquer ses propres exemples avec gcc -S.
-->

---

## Pour aller plus loin

- **Compiler Explorer** — `godbolt.org` : le C à gauche, l'assembleur à droite, en direct
- ***Reverse Engineering for Beginners*** — Dennis Yurichev, `beginners.re` : libre et gratuit
- ***Practical Malware Analysis*** — M. Sikorski, A. Honig (No Starch Press) : chapitre 4, x86 en accéléré
- **Manuels Intel** — *Intel 64 and IA-32 Architectures Software Developer's Manual*, volume 2 : la référence de chaque instruction
- **`felixcloutier.com/x86`** : la même référence, une page par instruction

<div class="question">Des questions avant le TP ?</div>

<!--
Compiler Explorer : choisir « x86-64 gcc », options -m32 -O0 -masm=intel pour retrouver les listings du cours ; « x86 msvc » avec /Od pour le style Visual Studio.
Reverse Engineering for Beginners : une traduction française partielle existe. À VÉRIFIER avant de l'annoncer (adresse, état d'avancement).
-->

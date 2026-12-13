---
marp: true
theme: eliden
paginate: true
title: "Rétro-ingénierie : méthode, format PE et IDA"
version: "1.0"
lang: fr-FR
---

<style>
/* Pas de ligatures dans le code. Titres classiques : l'invite « $ » du thème devient « ; », le commentaire de l'assembleur. */
code, pre, pre code { font-variant-ligatures: none; }
h2::before { content: "; "; }
</style>

<!-- _class: titre -->
<!-- _paginate: skip -->

### Rétro-ingénierie

# Comprendre un programme sans son code source

**Renan DARCEL**

<!--
⏱ 1h20 de cours environ, le reste du module est en TP (70 % du temps).
Prérequis : le module Assembleur x86 (lire un listing 32 bits, la pile, les conventions d'appel). Ici on ne refait pas l'assembleur : on apprend une méthode et un outil.
Conventions reprises du module Assembleur : syntaxe Intel, pile dessinée adresses basses en haut.
-->

---

## Sommaire

1. La rétro-ingénierie
2. La méthode
3. Windows : le format PE et la mémoire
4. IDA
5. Échauffement

---

<!-- _class: chapitre -->

### 01

# La rétro-ingénierie

<!--
⏱ 0:00 → 0:12
-->

---

## Objectifs

- **Découvrir ou pratiquer** la rétro-ingénierie sur de vrais programmes Windows
- Appliquer une **méthode** : ne pas tout lire, savoir par où commencer
- **Prendre en main IDA** : naviguer, renommer, commenter, déboguer
- Reconnaître des **algorithmes connus** dans du code compilé
- **Rendre compte** : expliquer sa démarche, écrire le programme qui prouve qu'on a compris

<!--
Le dernier point est celui qui est évalué : un reverse qu'on ne sait pas expliquer ni rejouer n'est pas terminé. Les TP demandent un rapport et, souvent, un programme (keygen, déchiffreur).
-->

---

## À quoi ça sert ?

<div class="cartes">
<div>

**Code malveillant**

Que fait ce programme ? Que vole-t-il, à qui parle-t-il, comment l'arrêter ?

</div>
<div>

**Compatibilité**

Parler un protocole ou lire un format non documenté. Exemple : Samba.

</div>
<div>

**Audit de sécurité**

Chercher des vulnérabilités dans un produit dont on n'a pas les sources.

</div>
<div>

**Évaluation**

Juger la qualité et la robustesse d'une application, d'une protection.

</div>
</div>

<!--
Samba : l'implémentation libre du partage de fichiers Windows (SMB) a été écrite en observant le protocole de Microsoft, sans documentation.
Autres usages à citer : vérifier qu'un logiciel fait bien ce qu'il annonce, retrouver un algorithme propriétaire, analyser un correctif pour comprendre la faille corrigée (comparaison de binaires).
Cadre légal : la décompilation est encadrée par le Code de la propriété intellectuelle (exception d'interopérabilité, article L122-6-1) et par les licences. À VÉRIFIER et à préciser si la question est posée ; en TP, on ne travaille que sur des programmes écrits pour l'exercice.
-->

---

## Ce que vous savez déjà

- Quelle est la différence entre un **désassembleur** et un **décompilateur** ?
- Qu'est-ce qu'une ***frame*** ?
- Quelle est la différence entre le **prologue** et l'**épilogue** ?
- Que veut dire **ABI**, et combien de conventions d'appel connaissez-vous ?
- Quels sont les **registres généraux** ? À quoi sert **EFLAGS** ?

<!--
⏱ 5 minutes, à l'oral : c'est le contrôle des acquis du module Assembleur x86.
Désassembleur : octets → assembleur, traduction exacte. Décompilateur : assembleur → pseudo-C, reconstruction avec des hypothèses.
Frame : la portion de pile d'un appel (arguments, adresse de retour, ancien ebp, variables locales).
Prologue : push ebp / mov ebp, esp (ouvre la frame). Épilogue : mov esp, ebp / pop ebp / ret (la referme).
ABI : Application Binary Interface. En 32 bits : cdecl (l'appelant nettoie), stdcall (l'appelé nettoie, ret N, API Windows), fastcall (ecx, edx puis la pile). Retour dans eax. En 64 bits : rcx, rdx, r8, r9 sous Windows ; rdi, rsi, rdx, rcx, r8, r9 sous Linux.
Registres : eax, ebx, ecx, edx, esi, edi, ebp, esp. EFLAGS : les drapeaux (ZF, SF, CF, OF) positionnés par les calculs et lus par les sauts conditionnels.
Si la salle sèche : reprendre le mémo « C ↔ assembleur » (fourni avec le TP2 d'assembleur) avant d'aller plus loin.
-->

---

## De la source au binaire

<div class="colonnes">
<div>

```c
#include <stdio.h>

int main(int argc, char **argv)
{
    printf("Hello World !");
    getchar();
    return (0);
}
```

Le compilateur produit du **code machine** : des octets. `68` est l'opcode de `push`.

</div>
<div class="log">

```text
68 00 CD 40 00   push 40CD00h
E8 2F 00 00 00   call sub_401039
83 C4 04         add  esp, 4
E8 E0 00 00 00   call sub_4010F2
33 C0            xor  eax, eax
C3               retn
```

</div>
</div>

<!--
Exemple réel de l'ancien support : un Hello World compilé avec Visual Studio, vu dans IDA.
Faire retrouver : 40CD00h est l'adresse de la chaîne « Hello World ! » (IDA l'appelle aHelloWorld) ; sub_401039 est printf ; sub_4010F2 est getchar ; xor eax, eax / retn est le return 0.
Ce qui a disparu : les noms (main, argc, argv), les types, les commentaires. Ce qui reste : les octets, les adresses, la chaîne de caractères.
Pas de prologue ici : le compilateur a optimisé (main n'utilise ni ses arguments ni de variable locale).
-->

---

## Et dans l'autre sens ?

<div class="colonnes">
<div>

- Le **désassembleur** retrouve l'assembleur : c'est exact, mais ce n'est pas lisible
- Le **décompilateur** propose un pseudo-C : c'est lisible, mais ce n'est qu'une hypothèse
- Le **sens** du programme, lui, ne se retrouve que par l'**analyse** : c'est votre travail

</div>
<div class="pile">
<div>Code machine</div>
<div>Assembleur</div>
<div>Pseudo-C</div>
<div>Ce que fait le programme</div>
</div>
</div>

<!--
Le reverse engineering, c'est remonter la chaîne de compilation : du code machine vers une compréhension équivalente au code source.
Le décompilateur se trompe : types faux, arguments manquants, structures non reconnues, code obscurci. Celui qui sait lire l'assembleur sait quand ne pas le croire.
Dans les TP, on travaille d'abord sur l'assembleur : le décompilateur vient après, comme une aide et non comme une réponse.
-->

---

<!-- _class: chapitre -->

### 02

# La méthode

<!--
⏱ 0:12 → 0:30. Le cœur du cours : c'est cette méthode qu'on applique dans tous les TP.
-->

---

## Deux phases

<div class="colonnes">
<div>

**Phase 1 : analyse statique**

On lit le programme **sans l'exécuter**.

- désassembleur : on lit l'**assembleur**
- chaînes, fonctions importées
- on **formule** des hypothèses

</div>
<div>

**Phase 2 : analyse dynamique**

On **exécute** le programme sous contrôle.

- débogueur, points d'arrêt
- registres et mémoire en direct
- on **valide** les hypothèses

</div>
</div>

On alterne : chaque passage dans le débogueur répond à une question posée pendant la lecture.

<!--
Statique : on voit tout le code, y compris les chemins rarement exécutés, mais on ne voit pas les valeurs.
Dynamique : on voit les valeurs réelles, mais seulement sur le chemin exécuté, et le programme peut se défendre (anti-débogage) ou agir (code malveillant).
Règle de sécurité : on n'exécute jamais un binaire inconnu sur son poste. Toujours dans une machine virtuelle, avec un instantané.
-->

---

## Phase 1 : l'analyse statique

1. **Rechercher les points d'entrée** du programme
2. **Étudier les entrées et les sorties** des fonctions
3. **Identifier les fonctions connues**
4. **Renommer** tout ce qu'on a regardé
5. **Formuler des hypothèses**

<div class="astuce">

On ne lit pas un programme de la première à la dernière instruction : on cherche les quelques fonctions qui comptent.

</div>

<!--
Un programme réel contient des milliers de fonctions, dont l'immense majorité vient du compilateur et des bibliothèques. Le travail consiste d'abord à trier.
Les cinq étapes ne sont pas strictement successives : on boucle dessus, fonction après fonction.
-->

---

## 1 · Les points d'entrée

Par où commencer ? Par ce qui est **encore lisible** dans le binaire.

| Indice | Ce qu'il apprend |
|---|---|
| **Chaînes de caractères** | messages d'erreur, noms de fichiers, URL, « Bravo ! » |
| **Fonctions importées** | ce que le programme demande au système : fichiers, réseau, registre |
| **Fonctions exportées** | ce qu'une bibliothèque offre aux autres |
| **Constantes cryptographiques** | tables et valeurs propres à MD5, SHA-1, AES… |
| **La fonction `main`** | le fil conducteur du programme |

De chaque indice, on remonte au code qui l'utilise : les **références croisées**.

<!--
Exemple type des TP : chercher la chaîne « Mauvais mot de passe », demander à IDA qui l'utilise (touche X) : on arrive droit sur la fonction de vérification.
Imports parlants : CreateFile / ReadFile (fichiers), connect / send / recv (réseau), RegSetValue (registre), CryptEncrypt (chiffrement), IsDebuggerPresent (anti-débogage).
Constantes : 0x67452301 (MD5 et SHA-1), la S-box d'AES qui commence par 63 7C 77 7B. Des greffons d'IDA les repèrent automatiquement.
main n'est pas le point d'entrée du fichier : avant lui s'exécute le code d'initialisation du compilateur. IDA le retrouve en général seul.
-->

---

## 2 · Les entrées et les sorties

Une fonction est d'abord une **boîte noire** : que reçoit-elle, que rend-elle ?

- **Analyser les paramètres** : combien, de quel type, d'où viennent-ils ?
- **Analyser la valeur de sortie** : que contient `eax` au retour, qu'en fait l'appelant ?
- **Suivre la transformation** des paramètres à l'intérieur

```nasm
push    offset aSecret          ; "secret"
lea     eax, [ebp+var_40]       ; un tampon local : la saisie de l'utilisateur ?
push    eax
call    sub_401230
add     esp, 8
test    eax, eax                ; résultat comparé à 0…
jnz     short loc_4010F0        ; …comme après un strcmp
```

<!--
Exemple construit pour l'illustration. Sans lire une seule instruction de sub_401230 : deux arguments (deux push, add esp, 8, donc cdecl), deux pointeurs sur des chaînes, un résultat testé contre zéro. Hypothèse raisonnable : une comparaison de chaînes.
C'est ce raisonnement qui fait gagner du temps : on décide de ce qu'est une fonction à partir de son usage, avant d'y entrer.
-->

---

## 3 et 4 · Reconnaître, puis renommer

<div class="colonnes">
<div>

**Identifier les fonctions connues**

- la bibliothèque C : `strlen`, `strcmp`, `memcpy`, `malloc`, `rand`…
- l'API du système d'exploitation
- les algorithmes classiques : ROT13, RC4, MD5, SHA-1, AES

Bien connaître ces fonctions, c'est ne pas les analyser.

</div>
<div>

**Renommer aussitôt**

Toute fonction regardée, même trente secondes, reçoit un nom :

- sûr : `verifie_mot_de_passe`
- probable : `strcmp_possible`
- sans intérêt : `func_0`, `todo_0`

Idem pour les variables et les arguments.

</div>
</div>

<!--
Renommer est l'habitude qui distingue un débutant d'un analyste : sans cela, on ré-analyse dix fois la même fonction sans s'en rendre compte.
Les noms génériques (func_0, todo_0) servent à marquer « déjà vu, sans intérêt » ou « à reprendre plus tard ». Le listing se transforme peu à peu en code lisible.
Dans IDA : touche N pour renommer, deux-points pour commenter.
IDA reconnaît seul une partie des fonctions de bibliothèque grâce à ses signatures (FLIRT) : elles apparaissent avec leur vrai nom.
-->

---

## 5 · Formuler des hypothèses

Pour chaque fonction, une question : **est-elle utile** à ce que je cherche ?

- **Oui** : je l'analyse en détail
- **Non** : je la renomme et je passe
- **Je ne sais pas** : je note l'hypothèse, je la vérifierai dans le débogueur

<div class="encadre">

« Cette fonction reçoit la saisie et renvoie 0 si elle est bonne. »
Une hypothèse se formule en une phrase, et se **teste**.

</div>

<!--
Le piège du débutant : vouloir tout comprendre. On a un objectif (trouver le mot de passe, comprendre le chiffrement) : tout ce qui n'y mène pas est du bruit.
Tenir un journal : les hypothèses, ce qui les confirme ou les infirme. C'est la matière du rapport demandé en TP.
-->

---

## Phase 2 : l'analyse dynamique

On exécute le programme dans un **débogueur**, pour vérifier ce qu'on a supposé.

- **Poser un point d'arrêt** à l'entrée de la fonction étudiée
- **Suivre les arguments** : que contient vraiment la pile à l'appel ?
- **Observer la valeur de retour** dans `eax`
- **Valider ou corriger** l'hypothèse, puis revenir à la lecture

<div class="attention">

Un binaire inconnu ne s'exécute que dans une **machine virtuelle**, jamais sur le poste de travail.

</div>

<!--
Exemple : on pense que sub_401230 compare la saisie à une chaîne calculée. Point d'arrêt sur le call, on lit les deux pointeurs sur la pile, on affiche les chaînes : la bonne réponse est peut-être sous nos yeux.
Le débogueur ne remplace pas la lecture : sans hypothèse, on ne sait ni où s'arrêter ni quoi regarder.
-->

---

<!-- _class: sombre -->

<div class="punch">

Un reverse, c'est une suite d'**hypothèses**.

On les formule en lisant, on les vérifie en exécutant.

</div>

---

<!-- _class: chapitre -->

### 03

# Windows

<!--
⏱ 0:30 → 0:52 : le format PE, la mémoire d'un programme une fois lancé (rappel du module Assembleur), puis trois réflexes : les imports, main, les chaînes UTF-16.
-->

---

## Un fichier inconnu

<div class="log">

```text
00000000  4D 5A 90 00 03 00 00 00  04 00 00 00 FF FF 00 00  MZ..............
00000010  B8 00 00 00 00 00 00 00  40 00 00 00 00 00 00 00  ........@.......
00000030  00 00 00 00 00 00 00 00  00 00 00 00 F0 00 00 00  ................
00000040  0E 1F BA 0E 00 B4 09 CD  21 B8 01 4C CD 21 54 68  ........!..L.!Th
00000050  69 73 20 70 72 6F 67 72  61 6D 20 63 61 6E 6E 6F  is program canno
00000060  74 20 62 65 20 72 75 6E  20 69 6E 20 44 4F 53 20  t be run in DOS
000000F0  50 45 00 00 4C 01 05 00  2F E9 33 54 00 00 00 00  PE..L.../.3T....
```

</div>

<div class="question">Quel est ce fichier ? Qu'est-ce qui le trahit ?</div>

<div class="question">Que se passe-t-il quand on le lance ?</div>

<!--
Extrait réel (lignes choisies) du programme d'exemple de l'ancien support.
À l'oral, 2 à 3 minutes. Ne pas dire que c'est un exécutable : laisser la salle chercher dans le vidage ce qui est lisible (MZ, « This program cannot be run in DOS mode », PE), avant de montrer la diapo suivante, qui donne la réponse.
-->

---

## Le format PE : la réponse

<style scoped>
table { font-size: 19px; }
td, th { padding: 6px 12px; }
</style>

<div class="colonnes">
<div>

***Portable Executable*** : le format des `.exe` et des `.dll` de Windows

| Offset | Octets | Sens |
|---|---|---|
| `0x00` | `4D 5A` | « MZ » : la signature |
| `0x3C` | `F0 00 00 00` | l'en-tête PE est en `0xF0` |
| `0xF0` | `50 45 00 00` | « PE\0\0 » |
| `0xF4` | `4C 01` | processeur x86 32 bits |
| `0xF6` | `05 00` | 5 sections |

</div>
<div>

**Quand on lance un `.exe`, Windows :**

1. **lit les en-têtes** : processeur, sections, point d'entrée
2. **place chaque section** en mémoire, avec ses droits
3. **charge les DLL** et remplit la table des imports
4. **crée la pile**, puis saute au **point d'entrée**

</div>
</div>

<!--
MZ : les initiales de Mark Zbikowski, l'ingénieur de Microsoft qui a conçu le format des exécutables de MS-DOS. Tout .exe et toute .dll commencent encore par ces deux octets.
« This program cannot be run in DOS mode » (de 0x40 à 0x6F) : un petit programme DOS, conservé par compatibilité, qui affiche ce message.
Valeurs en little-endian : F0 00 00 00 = 0xF0 ; 4C 01 = 0x014C (x86 32 bits ; 0x8664 en 64 bits) ; 05 00 = 5.
Étape 2 : chaque section va à ImageBase + son adresse virtuelle relative (diapo « Du fichier à la mémoire »), code en r-x, données en rw-.
Étape 4 : le point d'entrée n'est pas main, mais le code d'initialisation du compilateur, qui appelle main. Le tas est créé aussi.
PE couvre aussi les .sys (pilotes) et le 64 bits (PE32+). Équivalent sous Linux : ELF (signature 7F 45 4C 46) ; sous macOS : Mach-O.
Les diapos suivantes détaillent les en-têtes et les sections ; la dernière du chapitre montre le résultat en mémoire.
-->

---

## La structure d'un fichier PE

<div class="colonnes d-1-2">
<div>

| Partie | Ce qu'on y lit |
|---|---|
| **En-tête DOS** | la signature `MZ`, l'offset de l'en-tête PE |
| **En-tête PE** | le processeur visé, le nombre de sections |
| **En-tête optionnel** | `ImageBase`, `AddressOfEntryPoint`, la table des imports |
| **Table des sections** | où est chaque section, dans le fichier et en mémoire |

</div>
<div class="pile">
<div>En-tête DOS : MZ</div>
<div>En-têtes PE</div>
<div>Table des sections</div>
<div>.text, .rdata, .data…</div>
</div>
</div>

<!--
ImageBase : l'adresse à laquelle le programme souhaite être chargé (0x00400000 par défaut pour un .exe 32 bits).
AddressOfEntryPoint : l'adresse de la première instruction exécutée. Ce n'est pas main, mais le code d'initialisation du compilateur.
L'en-tête « optionnel » ne l'est pas : il est obligatoire pour un exécutable.
Outils pour lire ces en-têtes : PE-bear, CFF Explorer, ou IDA lui-même. À VÉRIFIER : outil retenu pour les TP.
-->

---

## Les sections

| Section | Contenu | Droits |
|---|---|---|
| `.text` | le **code** | lecture, exécution |
| `.rdata` | les données en lecture seule : **chaînes**, constantes | lecture |
| `.idata` | la table des **imports** (souvent fondue dans `.rdata`) | lecture |
| `.data` | les **variables globales** initialisées | lecture, écriture |
| `.rsrc` | les ressources : icônes, boîtes de dialogue, version | lecture |
| `.reloc` | les relocalisations, si le programme est chargé ailleurs | lecture |

<div class="astuce">

Une section à la fois **inscriptible et exécutable**, ou au nom inhabituel (`UPX0`…) : le programme est sans doute **compressé ou protégé**.

</div>

<!--
Les noms sont des conventions du compilateur, pas une obligation : seuls les droits comptent pour le système.
Un programme empaqueté (packer) se décompresse lui-même en mémoire avant de s'exécuter : l'analyse statique ne voit alors que le code de décompression. Hors programme de ce module, mais à savoir reconnaître.
Les ressources cachent parfois des données utiles : un second exécutable, une configuration chiffrée.
-->

---

## Du fichier à la mémoire

Une section n'est pas au même endroit **dans le fichier** et **en mémoire**.

| Section | Offset dans le fichier | Taille | Adresse virtuelle relative | Adresse en mémoire |
|---|---|---|---|---|
| `.text` | `0x400` | `0x7E00` | `0x1000` | `0x401000` |
| `.rdata` | `0x8200` | `0x4800` | `0x9000` | `0x409000` |
| `.data` | `0xCA00` | `0x1000` | `0xE000` | `0x40E000` |
| `.rsrc` | `0xDA00` | `0x200` | `0x11000` | `0x411000` |
| `.reloc` | `0xDC00` | `0x2400` | `0x12000` | `0x412000` |

**Adresse en mémoire = `ImageBase` + adresse virtuelle relative**, ici `0x400000 + 0x1000`.

<!--
Valeurs réelles du programme d'exemple (table des sections de l'ancien support).
RVA : Relative Virtual Address, l'adresse relative au début de l'image. VA : l'adresse complète une fois ImageBase ajoutée.
Question à poser : à quel offset du fichier se trouve l'instruction d'adresse 0x401010 ? → 0x401010 - 0x401000 + 0x400 = 0x410. Utile pour modifier un octet du fichier (patch) à partir d'une adresse vue dans IDA.
Les adresses affichées par IDA sont des adresses en mémoire, pas des offsets de fichier.
Avec l'ASLR, Windows peut charger le programme à une autre adresse que ImageBase : les adresses vues dans le débogueur diffèrent alors de celles d'IDA, d'où la section .reloc.
-->

---

## Les sections vues par IDA

| Segment | Début | Fin | Droits |
|---|---|---|---|
| `.text` | `00401000` | `00409000` | lecture, exécution |
| `.idata` | `00409000` | `00409108` | lecture |
| `.rdata` | `00409108` | `0040E000` | lecture |
| `.data` | `0040E000` | `00411000` | lecture, écriture |

- IDA a **découpé** `.rdata` en `.idata` et `.rdata` : ensemble, elles font bien `0x5000` octets
- Certaines sections ne sont **pas chargées par défaut** : les ressources (`.rsrc`), les relocalisations

<!--
Même programme que la diapo précédente, vu dans la fenêtre Segments d'IDA (Maj + F7).
0x409108 - 0x409000 = 0x108 pour .idata, 0x40E000 - 0x409108 = 0x4EF8 pour .rdata ; total 0x5000, la taille de la section une fois alignée en mémoire.
IDA isole la table des imports (.idata) parce que c'est une mine d'informations : la fenêtre Imports en est la vue.
Pour charger les ressources : cocher « Load resources » à l'ouverture du fichier (chargement manuel).
-->

---

## La mémoire d'un programme Windows 32 bits

<svg viewBox="0 0 1120 500" width="1120" height="500" xmlns="http://www.w3.org/2000/svg">
<text x="310" y="14" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:15px" fill="#5f6f75">adresses basses</text>
<rect x="150" y="22" width="320" height="32" fill="#fff" stroke="#0c3542" stroke-width="1.5" stroke-dasharray="6 5"/>
<text x="310" y="44" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:16px" fill="#5f6f75">interdit</text>
<text x="138" y="34" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:15px" fill="#5f6f75">0x00000000</text>
<text x="570" y="44" style="font-family:InterVar,sans-serif;font-size:18px" fill="#0c3542">le pointeur NULL tombe ici : y accéder fait planter</text>
<rect x="150" y="54" width="320" height="42" fill="#fdf1dd" stroke="#0c3542" stroke-width="1.5" stroke-dasharray="6 5"/>
<text x="310" y="81" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:16px" fill="#5f6f75">réservé à la pile</text>
<text x="138" y="60" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:15px" fill="#5f6f75">0x000B0000</text>
<text x="570" y="81" style="font-family:InterVar,sans-serif;font-size:18px" fill="#0c3542">la place pour grandir : 1 Mo en tout, par défaut</text>
<rect x="150" y="96" width="320" height="16" fill="#c0392b" stroke="#0c3542" stroke-width="1.5"/>
<text x="570" y="110" style="font-family:InterVar,sans-serif;font-size:18px" fill="#c0392b">page de garde : l'alarme quand la pile grandit</text>
<rect x="150" y="112" width="320" height="48" fill="#f2a93b" stroke="#0c3542" stroke-width="1.5"/>
<text x="310" y="142" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:20px" fill="#0c3542">Pile (stack)</text>
<text x="490" y="142" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px" fill="#b0700e">rw-</text>
<text x="570" y="142" style="font-family:InterVar,sans-serif;font-size:18px" fill="#0c3542">une <tspan font-weight="700">frame</tspan> par appel de fonction : esp, ebp</text>
<rect x="150" y="160" width="320" height="28" fill="#fff" stroke="#0c3542" stroke-width="1.5" stroke-dasharray="6 5"/>
<text x="310" y="180" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:16px" fill="#5f6f75">libre</text>
<text x="138" y="166" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:15px" fill="#5f6f75">0x001B0000</text>
<rect x="150" y="188" width="320" height="44" fill="#0c3542" stroke="#0c3542" stroke-width="1.5"/>
<text x="310" y="216" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:20px" fill="#f3f5f2">.text</text>
<text x="138" y="194" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:15px" fill="#5f6f75">0x00400000</text>
<text x="490" y="216" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px" fill="#b0700e">r-x</text>
<text x="570" y="216" style="font-family:InterVar,sans-serif;font-size:18px" fill="#0c3542">le <tspan font-weight="700">code</tspan> : les instructions, là où pointe eip</text>
<rect x="150" y="232" width="320" height="32" fill="#3d5f68" stroke="#0c3542" stroke-width="1.5"/>
<text x="310" y="254" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:20px" fill="#f3f5f2">.rdata</text>
<text x="490" y="254" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px" fill="#b0700e">r--</text>
<text x="570" y="254" style="font-family:InterVar,sans-serif;font-size:18px" fill="#0c3542">les constantes : chaînes littérales</text>
<rect x="150" y="264" width="320" height="32" fill="#e7eef0" stroke="#0c3542" stroke-width="1.5"/>
<text x="310" y="286" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:20px" fill="#0c3542">.data</text>
<text x="490" y="286" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px" fill="#b0700e">rw-</text>
<text x="570" y="286" style="font-family:InterVar,sans-serif;font-size:18px" fill="#0c3542">les variables globales</text>
<rect x="150" y="296" width="320" height="50" fill="#fdf1dd" stroke="#0c3542" stroke-width="1.5"/>
<text x="310" y="327" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:20px" fill="#0c3542">Tas (heap)</text>
<text x="138" y="302" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:15px" fill="#5f6f75">0x00B70000</text>
<text x="490" y="327" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px" fill="#b0700e">rw-</text>
<text x="570" y="327" style="font-family:InterVar,sans-serif;font-size:18px" fill="#0c3542">alloué à la demande, pendant l'exécution</text>
<rect x="150" y="346" width="320" height="46" fill="#fff" stroke="#0c3542" stroke-width="1.5" stroke-dasharray="6 5"/>
<text x="310" y="375" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:16px" fill="#5f6f75">libre</text>
<rect x="150" y="392" width="320" height="38" fill="#3d5f68" stroke="#0c3542" stroke-width="1.5"/>
<text x="310" y="417" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:20px" fill="#f3f5f2">DLL</text>
<text x="138" y="398" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:15px" fill="#5f6f75">0x75000000</text>
<text x="490" y="417" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px" fill="#b0700e">r-x…</text>
<text x="570" y="417" style="font-family:InterVar,sans-serif;font-size:18px" fill="#0c3542">kernel32, ntdll… : les fonctions de Windows</text>
<rect x="150" y="430" width="320" height="38" fill="#061c24" stroke="#0c3542" stroke-width="1.5"/>
<text x="310" y="455" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:20px" fill="#f3f5f2">Noyau</text>
<text x="138" y="436" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:15px" fill="#5f6f75">0x80000000</text>
<text x="570" y="455" style="font-family:InterVar,sans-serif;font-size:18px" fill="#0c3542">réservé au système : inaccessible au programme</text>
<text x="138" y="468" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:15px" fill="#5f6f75">0xFFFFFFFF</text>
<text x="310" y="486" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:15px" fill="#5f6f75">adresses hautes</text>
<polyline points="144,200 132,200 132,277 144,277" fill="none" stroke="#0c3542" stroke-width="2.5"/>
<text x="122" y="256.5" text-anchor="end" style="font-family:Jost,sans-serif;font-weight:600;font-size:18px" fill="#0c3542">le .exe</text>
<line x1="446" y1="134" x2="446" y2="70" stroke="#b0700e" stroke-width="5"/><polygon points="446,60 437,74 455,74" fill="#b0700e"/>
<line x1="446" y1="332" x2="446" y2="370" stroke="#b0700e" stroke-width="5"/><polygon points="446,380 437,366 455,366" fill="#b0700e"/>
<text x="570" y="375" style="font-family:InterVar,sans-serif;font-size:17px" fill="#b0700e">le tas grandit, en général, vers les adresses hautes</text>
<text x="570" y="179" style="font-family:InterVar,sans-serif;font-size:17px" fill="#b0700e">la pile grandit vers les adresses basses</text>
</svg>

<!--
Diapo reprise du module Assembleur x86 : un rappel, pas un cours. Adresses relevées le 09/12/2026 sur un programme 32 bits (Windows 11, pile de 1 Mo, la taille par défaut de Visual Studio). Les hauteurs ne sont pas à l'échelle. Convention : adresses basses en haut, comme dans IDA.
Lien avec les diapos sur le format PE : l'exécutable est chargé en ImageBase (0x00400000), sa section .text commence en 0x00401000, d'où les sub_401000 d'IDA. Avec l'ASLR, l'exécutable, la pile, le tas et les DLL peuvent changer de place d'un lancement à l'autre : les adresses du débogueur diffèrent alors de celles d'IDA.
Les DLL : c'est là que vivent les fonctions importées (printf dans msvcrt, CreateFile dans kernel32). Un call vers une fonction importée quitte le code du programme : dans le débogueur, on l'enjambe (F8) plutôt que d'y entrer.
Ce qu'il faut savoir lire dans un listing : une adresse fixe (0x00403000) = variable globale ou chaîne ; [ebp-…] ou [esp+…] = la pile ; un pointeur rendu par malloc = le tas.
La pile est AVANT l'exécutable et grandit vers les adresses basses : dans le débogueur, esp vaut typiquement 0x0019F… ou 0x001AF…
ATTENTION, MinGW (EZ.exe, compilé avec TDM-GCC) : sa pile fait 2 Mo, elle ne tient plus avant 0x00400000 et Windows la place APRÈS l'exécutable (0x00420000 à 0x00620000 dans l'essai). exo2.exe (Visual Studio, pile de 1 Mo) suit le schéma. À expliquer si un étudiant compare les deux.
Page de garde : quand le programme la touche, Windows agrandit la pile ; si la place réservée est épuisée (récursion infinie), exception « stack overflow ».
Droits : r = lecture, w = écriture, x = exécution. Aucune zone n'est à la fois inscriptible et exécutable : c'est la protection DEP (NX). Même idée que l'astuce sur les sections : une zone rwx est suspecte.
Sous Linux 32 bits, l'ordre est différent (pile tout en haut, juste avant le noyau en 0xC0000000) : c'est le schéma de beaucoup de livres.
-->

---
## Appeler Windows : les fonctions importées

<style scoped>
pre { font-size: 17px; line-height: 1.35; }
li, p { font-size: 21px; }
</style>

<div class="colonnes">
<div>

```nasm
push  0                ; uType : MB_OK
push  offset aTitre    ; lpCaption
push  offset aMessage  ; lpText
push  0                ; hWnd : NULL
call  ds:MessageBoxA
```

```nasm
call  sub_401D20
...
sub_401D20:            ; un simple relais
jmp   ds:printf
```

</div>
<div>

- `ds:` : l'appel passe par la **table des imports**, remplie par Windows au chargement
- certains compilateurs passent par un **relais** : un `jmp` vers la table
- l'API Windows est en **`stdcall`** : pas de `add esp` après l'appel
- `A` ou `W` à la fin du nom : chaînes **ANSI** ou **UTF-16**

Fonction inconnue : sa **documentation Microsoft** donne les arguments, dans l'ordre.

</div>
</div>

<!--
Exemple construit pour l'illustration. MessageBoxA(hWnd, lpText, lpCaption, uType) : les arguments sont empilés de droite à gauche, donc uType en premier. Retour dans eax : le bouton cliqué.
« ds: » vient de l'adressage indirect : call dword ptr [adresse d'une case de la table des imports]. C'est l'étape 3 de la diapo « Le format PE : la réponse ».
Le relais est typique de GCC / MinGW (les binaires de ce type en contiennent une série, groupés à la fin du code) ; Visual Studio appelle en général directement la table. Le nom que donne IDA au relais (printf, j_printf…) dépend de la version : À VÉRIFIER sur IDA Free.
Les fonctions de la bibliothèque C (printf, strcmp, malloc) sont en cdecl, même importées d'une DLL : là, l'appelant fait bien add esp. C'est le nom de la fonction qui dit la convention, pas la façon de l'appeler.
La documentation : learn.microsoft.com, en tapant le nom de la fonction. Dans IDA, renommer ensuite les variables qui reçoivent les arguments ou le résultat.
Au débogueur, on enjambe ces appels (F8) : leur code est dans une DLL de Windows, pas dans le programme.
-->

---

## Le point d'entrée n'est pas main

<style scoped>
pre { font-size: 17px; line-height: 1.35; }
li, p { font-size: 21px; }
</style>

<div class="colonnes">
<div>

IDA s'ouvre sur **`start`**, le code de démarrage du compilateur : il prépare le programme, **appelle `main`**, puis passe sa valeur de retour à **`exit`**.

```nasm
push  eax              ; envp
push  ecx              ; argv
push  edx              ; argc
call  sub_4011A0       ; main ?
add   esp, 0Ch
push  eax
call  ds:exit
```

</div>
<div>

**Retrouver `main`**

- IDA la nomme souvent **seul** : regarder la liste des fonctions
- partir d'une **chaîne** du programme, puis `X` pour remonter
- dans `start` : l'appel à **3 arguments** dont le résultat part dans `exit`

Ne pas lire `start` en entier : il n'a **rien à voir** avec le programme étudié.

</div>
</div>

<!--
Schéma simplifié, construit pour l'illustration : le vrai code de démarrage fait des dizaines de lignes et plusieurs appels, et l'ordre des registres varie.
AddressOfEntryPoint (en-tête PE) pointe sur ce code, pas sur main. Visual Studio et GCC ont chacun le leur : leur forme aide d'ailleurs à reconnaître le compilateur.
main(int argc, char *argv[], char *envp[]) : trois arguments, poussés à l'envers. Un programme graphique a WinMain, avec quatre arguments, appelée par le même mécanisme.
IDA retrouve main par ses signatures de bibliothèques (FLIRT) quand il reconnaît le compilateur ; sinon, la fonction reste un sub_… et on applique les deux autres méthodes.
Le code de démarrage importe des fonctions qui peuvent inquiéter à tort (IsDebuggerPresent, par exemple, chez Visual Studio) : un import n'est pas forcément utilisé par le code du programme. Vérifier avec X qui l'appelle.
-->

---

## Les chaînes : ASCII ou UTF-16

| En C | Octets en mémoire | Dans un éditeur hexadécimal |
|---|---|---|
| `"Bonjour"` | `42 6F 6E 6A 6F 75 72 00` | `Bonjour.` |
| `L"Bonjour"` | `42 00 6F 00 6E 00 6A 00 6F 00 75 00 72 00 00 00` | `B.o.n.j.o.u.r...` |

- Windows travaille en interne en **UTF-16** : 2 octets par caractère, `wchar_t` en C
- un octet `00` **un sur deux** : c'est une chaîne UTF-16
- une chaîne **absente de la fenêtre Strings** n'est pas forcément absente du programme : vérifier les **types de chaînes** recherchés

<!--
UTF-16 little-endian : pour les lettres latines, le code ASCII suivi d'un 00. La chaîne se termine par deux octets nuls.
Les fonctions de Windows existent en deux versions : MessageBoxA (ANSI, 1 octet) et MessageBoxW (Wide, UTF-16). La version A convertit puis appelle la version W.
Dans IDA, fenêtre Strings (Maj + F12), clic droit › Setup : cocher « Unicode C-style (16 bits) » si les chaînes UTF-16 n'apparaissent pas. Le nom exact du menu et le réglage par défaut sont À VÉRIFIER sur la version d'IDA Free de la salle. Pour convertir à la main une zone en chaîne UTF-16 : Alt + A.
Une chaîne absente des deux recherches est sans doute construite à l'exécution ou chiffrée : c'est alors au débogueur qu'on la lira, une fois en mémoire.
-->

---


<!-- _class: chapitre -->

### 04

# IDA

<!--
⏱ 0:52 → 1:05. Faire la démonstration en direct sur le Hello World plutôt que de commenter les diapos.
-->

---

## IDA : trois outils en un

Un **désassembleur**, un **débogueur** et, selon l'édition, un **décompilateur**.

| Fenêtre | Ce qu'on y fait |
|---|---|
| **IDA View** | lire le code, en listing ou en graphe |
| **Hex View** | voir les octets bruts |
| **Functions** | la liste de toutes les fonctions |
| **Strings** | les chaînes de caractères du programme |
| **Imports / Exports** | les fonctions demandées au système, ou offertes |
| **Structures, Enums** | décrire les types de données retrouvés |

Extensible : scripts **IDAPython**, greffons (SDK).

<!--
Tout le travail est enregistré dans une base (.idb ou .i64) : noms, commentaires, types. On ne modifie jamais le fichier analysé.
IDAPython permet d'automatiser : renommer en masse, déchiffrer des chaînes, annoter. Utile dès que le même geste se répète.
À CONFIRMER : l'édition d'IDA utilisée en TP (IDA Pro de l'école ou IDA Free) et la présence du décompilateur. Les fonctions disponibles dans l'édition gratuite ont changé d'une version à l'autre : à vérifier avant la séance.
-->

---

## La vue en graphe

<svg viewBox="0 0 1120 500" width="1120" height="500" xmlns="http://www.w3.org/2000/svg">
<rect x="200" y="0" width="280" height="130" fill="#fff" stroke="#0c3542" stroke-width="1.5"/><rect x="200" y="0" width="280" height="10" fill="#0c3542"/><text x="212" y="34" style="font-family:'JetBrains Mono',monospace;font-size:18px;font-variant-ligatures:none" fill="#0c3542">push ebp</text><text x="212" y="56" style="font-family:'JetBrains Mono',monospace;font-size:18px;font-variant-ligatures:none" fill="#0c3542">mov  ebp, esp</text><text x="212" y="78" style="font-family:'JetBrains Mono',monospace;font-size:18px;font-variant-ligatures:none" fill="#0c3542">sub  esp, 404</text><text x="212" y="100" style="font-family:'JetBrains Mono',monospace;font-size:18px;font-variant-ligatures:none" fill="#0c3542">mov  [ebp+var_4], 0</text><text x="212" y="122" style="font-family:'JetBrains Mono',monospace;font-size:18px;font-variant-ligatures:none" fill="#0c3542">jmp  short loc_40104B</text>
<rect x="205" y="156" width="270" height="64" fill="#fff" stroke="#0c3542" stroke-width="1.5"/><rect x="205" y="156" width="270" height="10" fill="#0c3542"/><text x="217" y="190" style="font-family:'JetBrains Mono',monospace;font-size:18px;font-variant-ligatures:none" fill="#0c3542">cmp  [ebp+var_4], 100</text><text x="217" y="212" style="font-family:'JetBrains Mono',monospace;font-size:18px;font-variant-ligatures:none" fill="#0c3542">jnb  short loc_401060</text>
<rect x="40" y="250" width="350" height="108" fill="#fff" stroke="#0c3542" stroke-width="1.5"/><rect x="40" y="250" width="350" height="10" fill="#0c3542"/><text x="52" y="284" style="font-family:'JetBrains Mono',monospace;font-size:18px;font-variant-ligatures:none" fill="#0c3542">mov  ecx, [ebp+var_4]</text><text x="52" y="306" style="font-family:'JetBrains Mono',monospace;font-size:18px;font-variant-ligatures:none" fill="#0c3542">mov  edx, [ebp+var_4]</text><text x="52" y="328" style="font-family:'JetBrains Mono',monospace;font-size:18px;font-variant-ligatures:none" fill="#0c3542">mov  [ebp+ecx*4+var_194], edx</text><text x="52" y="350" style="font-family:'JetBrains Mono',monospace;font-size:18px;font-variant-ligatures:none" fill="#0c3542">jmp  short loc_401042</text>
<rect x="430" y="250" width="190" height="86" fill="#fff" stroke="#0c3542" stroke-width="1.5"/><rect x="430" y="250" width="190" height="10" fill="#0c3542"/><text x="442" y="284" style="font-family:'JetBrains Mono',monospace;font-size:18px;font-variant-ligatures:none" fill="#0c3542">mov  esp, ebp</text><text x="442" y="306" style="font-family:'JetBrains Mono',monospace;font-size:18px;font-variant-ligatures:none" fill="#0c3542">pop  ebp</text><text x="442" y="328" style="font-family:'JetBrains Mono',monospace;font-size:18px;font-variant-ligatures:none" fill="#0c3542">retn</text>
<rect x="70" y="384" width="290" height="86" fill="#fff" stroke="#0c3542" stroke-width="1.5"/><rect x="70" y="384" width="290" height="10" fill="#0c3542"/><text x="82" y="418" style="font-family:'JetBrains Mono',monospace;font-size:18px;font-variant-ligatures:none" fill="#0c3542">mov  eax, [ebp+var_4]</text><text x="82" y="440" style="font-family:'JetBrains Mono',monospace;font-size:18px;font-variant-ligatures:none" fill="#0c3542">add  eax, 1</text><text x="82" y="462" style="font-family:'JetBrains Mono',monospace;font-size:18px;font-variant-ligatures:none" fill="#0c3542">mov  [ebp+var_4], eax</text>
<polyline points="340,130 340,144" fill="none" stroke="#3d5f68" stroke-width="3" stroke-linejoin="round"/><polygon points="340,156 333,142 347,142" fill="#3d5f68"/>
<polyline points="290,220 290,236 215,236 215,238" fill="none" stroke="#c0392b" stroke-width="3" stroke-linejoin="round"/><polygon points="215,250 208,236 222,236" fill="#c0392b"/>
<polyline points="400,220 400,236 525,236 525,238" fill="none" stroke="#2e7d4f" stroke-width="3" stroke-linejoin="round"/><polygon points="525,250 518,236 532,236" fill="#2e7d4f"/>
<polyline points="215,358 215,372" fill="none" stroke="#3d5f68" stroke-width="3" stroke-linejoin="round"/><polygon points="215,384 208,370 222,370" fill="#3d5f68"/>
<polyline points="215,470 215,488 14,488 14,143 290,143 290,144" fill="none" stroke="#3d5f68" stroke-width="3" stroke-linejoin="round"/><polygon points="290,156 283,142 297,142" fill="#3d5f68"/>
<line x1="490" y1="38" x2="650" y2="38" stroke="#f2a93b" stroke-width="2"/>
<text x="662" y="44" style="font-family:Jost,sans-serif;font-weight:600;font-size:23px" fill="#b0700e">Prologue</text>
<text x="662" y="69" style="font-family:InterVar,sans-serif;font-size:17px" fill="#0c3542">ouvre la frame, réserve 404 octets</text>
<line x1="485" y1="178" x2="650" y2="178" stroke="#f2a93b" stroke-width="2"/>
<text x="662" y="184" style="font-family:Jost,sans-serif;font-weight:600;font-size:23px" fill="#b0700e">Bloc de base</text>
<text x="662" y="209" style="font-family:InterVar,sans-serif;font-size:17px" fill="#0c3542">une seule entrée, une seule sortie</text>
<line x1="630" y1="284" x2="650" y2="284" stroke="#f2a93b" stroke-width="2"/>
<text x="662" y="290" style="font-family:Jost,sans-serif;font-weight:600;font-size:23px" fill="#b0700e">Épilogue</text>
<text x="662" y="315" style="font-family:InterVar,sans-serif;font-size:17px" fill="#0c3542">referme la frame et rend la main</text>
<line x1="370" y1="422" x2="650" y2="422" stroke="#f2a93b" stroke-width="2"/>
<text x="662" y="428" style="font-family:Jost,sans-serif;font-weight:600;font-size:23px" fill="#b0700e">Boucle</text>
<text x="662" y="453" style="font-family:InterVar,sans-serif;font-size:17px" fill="#0c3542">une flèche qui remonte vers un bloc déjà vu</text>
<rect x="662" y="356" width="26" height="5" fill="#2e7d4f"/>
<text x="696" y="364" style="font-family:InterVar,sans-serif;font-size:16px" fill="#5f6f75">saut pris</text>
<rect x="808" y="356" width="26" height="5" fill="#c0392b"/>
<text x="842" y="364" style="font-family:InterVar,sans-serif;font-size:16px" fill="#5f6f75">saut non pris</text>
<rect x="992" y="356" width="26" height="5" fill="#3d5f68"/>
<text x="1026" y="364" style="font-family:InterVar,sans-serif;font-size:16px" fill="#5f6f75">toujours</text>
</svg>

<!--
Le graphe de flot de contrôle (CFG, Control Flow Graph) de la fonction de l'échauffement : chaque rectangle est un bloc de base, chaque flèche un saut.
Bloc de base : une suite d'instructions sans saut au milieu. On y entre par le haut, on en sort par le bas.
Couleurs d'IDA : vert quand le saut conditionnel est pris, rouge quand il ne l'est pas, bleu pour un saut inconditionnel ou une simple suite.
Lecture en un coup d'œil : une flèche qui remonte, c'est une boucle ; un losange (deux branches qui se rejoignent), c'est un if / else.
Barre d'espace : bascule entre le graphe et le listing.
Ne pas donner tout de suite le C de cette fonction : c'est la première question de l'échauffement.
-->

---

## Le mode débogage

<div class="colonnes">
<div>

**Ce qu'on voit**

- le code, avec la **prochaine instruction** à exécuter (`eip`)
- les **registres**, mis à jour à chaque pas
- la **pile**, adresses basses en haut
- la mémoire, à l'adresse de son choix

</div>
<div>

**Ce qu'on fait**

- poser des **points d'arrêt**
- avancer **pas à pas**, en entrant ou non dans les appels
- lire et **modifier** un registre ou un octet
- relancer avec une autre saisie

</div>
</div>

<div class="astuce">

Point d'arrêt sur un `call`, puis un coup d'œil à la pile : les arguments de la fonction sont là.

</div>

<!--
La ligne surlignée par le débogueur n'est PAS encore exécutée : eip contient l'adresse de la prochaine instruction (même définition que dans le cours d'assembleur). Conséquence pratique : arrêté sur un call, la fonction n'a pas encore été appelée ; pour lire la valeur de retour dans eax, il faut d'abord avancer d'un pas (F8).
Démonstration : point d'arrêt sur le call printf du Hello World, lecture de l'argument sur la pile, puis F8 pour passer l'appel.
Modifier un drapeau (ZF) juste avant un saut conditionnel permet de forcer une branche : pratique pour tester une hypothèse, mais ce n'est pas une solution de TP.
Alternative à connaître : x64dbg, débogueur libre pour Windows, souvent utilisé à côté d'IDA.
-->

---

## Les raccourcis d'IDA

<div class="colonnes">
<div>

| Touche | Action |
|---|---|
| `N` | **renommer** une fonction, une variable |
| `X` | afficher les **références croisées** |
| `G` | aller à une adresse |
| `:` | écrire un **commentaire** |
| `C` / `D` | convertir en code / en données |
| `Espace` | graphe ou listing |
| `Échap` | revenir en arrière |

</div>
<div>

| Débogueur | Action |
|---|---|
| `F2` | poser un point d'arrêt |
| `F9` | démarrer, continuer |
| `F7` | pas à pas, **en entrant** dans l'appel |
| `F8` | pas à pas, **sans entrer** |

Fenêtres : `Maj`+`F3` fonctions, `Maj`+`F12` chaînes.

Pour tout le reste : `F1`.

</div>
</div>

<!--
Les trois à connaître par cœur dès le premier TP : N (renommer), X (qui utilise ça ?), deux-points (commenter).
Correction par rapport à l'ancien support, qui indiquait F3 pour la liste des fonctions : c'est Maj + F3. À VÉRIFIER sur la version installée en salle, les raccourcis peuvent varier selon la version et la disposition du clavier.
Autres raccourcis utiles : F5 (décompiler, si le décompilateur est présent), H (afficher une constante en hexadécimal ou en décimal), R (l'afficher comme caractère), Y (changer le type), Ctrl + F7 (exécuter jusqu'au retour), F4 (exécuter jusqu'au curseur).
-->

---

## Les autres outils

| Outil | En deux mots |
|---|---|
| **Ghidra** | libre, publié par la NSA : désassembleur et décompilateur |
| **x64dbg**, **WinDbg** | débogueurs pour Windows |
| **Binary Ninja**, **Hopper** | désassembleurs commerciaux |
| **radare2**, **Rizin** et **Cutter** | cadres libres, scriptables, en ligne de commande ou graphiques |
| **Capstone** | bibliothèque de désassemblage, pour écrire ses propres outils |
| **Miasm** | cadre d'analyse en Python, d'origine française |

L'outil compte moins que la **méthode** : elle est la même partout.

<!--
Mise à jour par rapport à l'ancien support : OllyDbg et Immunity Debugger ne sont plus maintenus, x64dbg les a remplacés ; Metasm n'évolue plus guère. À VÉRIFIER avant de l'affirmer en séance.
Ghidra est une très bonne alternative gratuite, avec un décompilateur pour de nombreuses architectures : à conseiller pour travailler chez soi.
Miasm est développé au CEA.
-->

---

<!-- _class: chapitre -->

### 05

# Échauffement

<!--
⏱ 1:05 → 1:20. Deux fonctions à lire ensemble, avant de lâcher la salle sur les TP. Laisser chercher 3 à 4 minutes à chaque fois.
-->

---

## Que fait cette fonction ?

<style scoped>
pre { font-size: 17px; line-height: 1.32; }
</style>

<div class="colonnes">
<div class="log">

```nasm
  push ebp
  mov  ebp, esp
  sub  esp, 404
  mov  [ebp+var_4], 0
  jmp  short loc_40104B
loc_401042:
  mov  eax, [ebp+var_4]
  add  eax, 1
  mov  [ebp+var_4], eax
loc_40104B:
  cmp  [ebp+var_4], 100
  jnb  short loc_401060
  mov  ecx, [ebp+var_4]
  mov  edx, [ebp+var_4]
  mov  [ebp+ecx*4+var_194], edx
  jmp  short loc_401042
loc_401060:
  mov  esp, ebp
  pop  ebp
  retn
```

</div>
<div>

`var_194 = -194h` · `var_4 = -4`

- Combien d'arguments, de variables locales ?
- Que représentent les **404** octets réservés ?
- Où est la boucle, et que fait son corps ?
- Écrivez le **C**.

</div>
</div>

<!--
C'est la fonction du graphe de la diapo « La vue en graphe ». Appliquer la méthode du module Assembleur : prologue, variables, sauts, valeur de retour.
Indices à distiller : 194h = 404 ; le *4 dans les crochets ; jnb plutôt que jl.
-->

---

<!-- formateur -->

## Réponse : un tableau rempli

<div class="colonnes">
<div>

```c
void fill1()
{
    int tab[100];

    for (int i = 0;
         i < sizeof(tab) / sizeof(int);
         i++) {
        tab[i] = i;
    }
}
```

`jnb` : comparaison **non signée**, car `sizeof` rend un entier non signé.

</div>
<div>

| Emplacement | Contenu | Taille |
|---|---|---|
| `[ebp-194h]` | `tab[0]` … `tab[99]` | 400 octets |
| `[ebp-4]` | `i` | 4 octets |
| `[ebp]` | ancien `ebp` | 4 octets |
| `[ebp+4]` | adresse de retour | 4 octets |

`404 = sizeof(tab) + sizeof(i)`
`0x194 - 0x4 = 400`

</div>
</div>

<!--
Diapo retirée de la version étudiant.
Aucun argument (pas de arg_…), deux variables locales : i en var_4, le tableau en var_194.
Le tableau est rangé aux adresses basses, i juste avant l'ancien ebp : un débordement de tab écraserait i, puis ebp, puis l'adresse de retour.
Tableau dessiné adresses basses en haut, comme la vue de la pile dans IDA.
-->

---

## Rappel : le tas

<div class="colonnes">
<div>

**À quoi il sert**

- les tampons de **taille variable**
- les données qui doivent **survivre** à la fonction qui les crée
- la libération est à la charge du **programmeur**

</div>
<div>

**Comment on le reconnaît**

| Niveau | Fonctions |
|---|---|
| Bibliothèque C | `malloc`, `calloc`, `realloc`, `free` |
| API Windows | `HeapAlloc`, `HeapFree` |
| Mémoire brute | `VirtualAlloc`, `VirtualAllocEx` |

</div>
</div>

L'adresse du bloc est rendue dans **`eax`** : il faut suivre ce pointeur dans la suite du code.

<!--
La bibliothèque C est dans msvcrt.dll (ou liée statiquement) ; malloc finit par appeler HeapAlloc.
VirtualAlloc réserve des pages entières, avec des droits choisis : un VirtualAlloc avec le droit d'exécution, suivi d'une copie puis d'un saut, est la signature d'un programme qui déballe ou injecte du code. VirtualAllocEx alloue dans un autre processus : injection.
Oublier free : fuite de mémoire. Utiliser un bloc après free, ou le libérer deux fois : des vulnérabilités classiques.
-->

---

## Et celle-ci ?

<style scoped>
pre { font-size: 17px; line-height: 1.32; }
</style>

<div class="colonnes">
<div class="log">

```nasm
  push ebp
  mov  ebp, esp
  push ecx
  push 8              ; size_t
  call _malloc
  add  esp, 4
  mov  [ebp+var_4], eax
  mov  eax, [ebp+var_4]
  mov  ecx, [ebp+arg_0]
  mov  [eax], ecx
  mov  edx, [ebp+var_4]
  mov  eax, [ebp+arg_4]
  mov  [edx+4], eax
  mov  eax, [ebp+var_4]
  mov  esp, ebp
  pop  ebp
  retn
```

</div>
<div>

`var_4 = -4` · `arg_0 = 8` · `arg_4 = 0Ch`

- Combien d'arguments ?
- Que contient `var_4` ?
- Qu'écrit-on en `[eax]` et en `[edx+4]` ?
- Que renvoie la fonction ?
- Écrivez le **C**.

</div>
</div>

<!--
Indices : malloc(8) rend un pointeur ; deux écritures à +0 et +4 derrière ce pointeur ; la fonction renvoie le pointeur.
Deux écritures à des décalages fixes derrière un même pointeur : c'est la signature d'une structure.
-->

---

<!-- formateur -->

## Réponse : une structure sur le tas

<div class="colonnes">
<div>

```c
typedef struct {
    int x;
    int y;
} Point;

Point *fill3(int x, int y)
{
    Point *p = malloc(sizeof(Point));
    p->x = x;
    p->y = y;
    return p;
}
```

</div>
<div>

| Assembleur | C |
|---|---|
| `push 8` / `call _malloc` | `malloc(sizeof(Point))` |
| `[ebp+var_4]` | `p` |
| `mov [eax], ecx` | `p->x = x;` : décalage 0 |
| `mov [edx+4], eax` | `p->y = y;` : décalage 4 |
| `mov eax, [ebp+var_4]` | `return p;` |

Dans IDA : créer la structure, puis `T` sur le décalage pour afficher `[edx+Point.y]`.

</div>
</div>

<!--
Diapo retirée de la version étudiant.
Le push ecx du prologue réserve les 4 octets de p (voir le module Assembleur).
Rien dans le binaire ne dit que le bloc de 8 octets est un « Point » : c'est l'analyste qui reconstruit la structure à partir des accès, et qui la déclare dans IDA (fenêtre Structures).
Le raccourci T (appliquer un décalage de structure) est À VÉRIFIER sur la version d'IDA de la salle.
L'ancien support proposait un troisième extrait, la factorielle récursive : il est traité dans le TP2 du module Assembleur, je ne l'ai pas repris ici.
-->

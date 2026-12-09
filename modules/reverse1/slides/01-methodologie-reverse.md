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
⏱ 1h à 1h15 de cours, le reste du module est en TP (70 % du temps).
Prérequis : le module Assembleur x86 (lire un listing 32 bits, la pile, les conventions d'appel). Ici on ne refait pas l'assembleur : on apprend une méthode et un outil.
Conventions reprises du module Assembleur : syntaxe Intel, pile dessinée adresses basses en haut.
-->

---

## Sommaire

1. La rétro-ingénierie
2. La méthode
3. Le format PE
4. IDA
5. Échauffement
6. Les TP

---

<!-- _class: chapitre -->

### 01

# La rétro-ingénierie

<!--
⏱ 0:00 → 0:12
-->

---

## Organisation

<div class="colonnes">
<div>

**Deux jours**

- **Jour 1, matin** : TP en autonomie, puis ce cours et les premiers TP
- **Jour 1, après-midi** : TP dirigés
- **Jour 2** : TP libres, puis évaluation

</div>
<div>

**70 % de TP**

Le reverse ne s'apprend pas en regardant. Il s'apprend en cherchant, en se trompant et en recommençant.

</div>
</div>

<div class="question">Qui a déjà ouvert un programme dans IDA ou Ghidra ?</div>

<!--
À COMPLÉTER avant la séance : les dates des deux jours (en 2025-2026 : 10 décembre et 16 janvier) et la forme de l'évaluation.
Le « TP en autonomie » du matin, avant le cours, sert à mesurer où chacun en est : laisser chercher sans aide, puis reprendre avec la méthode.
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

- désassembleur, décompilateur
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

# Le format PE

<!--
⏱ 0:30 → 0:42
-->

---

## Les premiers octets d'un .exe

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

<div class="question">Que signifient les deux lettres « MZ » ?</div>

<!--
Extrait réel (lignes choisies) du programme d'exemple de l'ancien support.
MZ : les initiales de Mark Zbikowski, l'ingénieur de Microsoft qui a conçu le format des exécutables de MS-DOS. Tout .exe et toute .dll commencent encore par ces deux octets.
« This program cannot be run in DOS mode » : un petit programme DOS, conservé par compatibilité, qui affiche ce message.
À l'offset 0x3C, la valeur F0 00 00 00 (little-endian : 0xF0) : l'adresse de l'en-tête PE dans le fichier. On y trouve bien « PE\0\0 », puis 4C 01 (0x014C : processeur x86 32 bits) et 05 00 (5 sections).
PE : Portable Executable. Sous Linux, l'équivalent est le format ELF (signature 7F 45 4C 46).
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

<!-- _class: chapitre -->

### 04

# IDA

<!--
⏱ 0:42 → 0:55. Faire la démonstration en direct sur le Hello World plutôt que de commenter les diapos.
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
⏱ 0:55 → 1:10. Deux fonctions à lire ensemble, avant de lâcher la salle sur les TP. Laisser chercher 3 à 4 minutes à chaque fois.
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

---

<!-- _class: chapitre -->

### 06

# Les TP

<!--
⏱ 1:10 → 1:15
-->

---

## L'environnement

- Une **machine virtuelle Windows**, avec un **instantané** pris avant de commencer
- **IDA** : désassembleur et débogueur
- Un **éditeur hexadécimal**
- De quoi écrire vos programmes : **C** ou **Python**

<div class="attention">

Les programmes des TP s'analysent et s'exécutent **dans la machine virtuelle**. C'est le réflexe à garder face à n'importe quel binaire.

</div>

<!--
À COMPLÉTER : l'ancien support n'avait ici qu'un titre (« Installation de l'environnement pour les TP »). Préciser la VM fournie ou à installer, la version d'IDA, l'éditeur hexadécimal et le compilateur retenus, et où récupérer les binaires des TP.
Les programmes des TP sont inoffensifs, mais un antivirus peut les signaler : ils sont compilés sans signature et contiennent parfois du chiffrement.
-->

---

## Le programme des TP

<div class="colonnes">
<div>

**TP dirigés**

| Programme | Durée |
|---|---|
| `meridian.exe` | 1h30 |
| `osterval.exe` | 1h30 |

On les fait ensemble : n'hésitez pas à demander.

</div>
<div>

**TP libres**

- trois programmes de difficulté croissante
- `CIPHERME.exe` : comprendre un chiffrement de fichiers, et écrire le déchiffreur

Vous devez pouvoir **présenter votre démarche** et **répondre aux questions**.

</div>
</div>

<!--
À CONFIRMER : la liste des trois TP libres. Les notes de l'ancien module citent HACHOIR, AVME et AVME2, plus BOMBE et UNCIPHER FLAG ; l'ancien support disait seulement « 3 TP ».
Meridian (l'ancien EZ) : six étapes progressives. Ne pas annoncer ce nombre, le trouver fait partie du défi. Contenu : (comparaisons, xor, valeur à observer au débogueur, table permutée, une suite connue), un drapeau par verrou à déposer sur la plateforme. Le nom du programme vient du fichier de configuration du CTF : à mettre à jour ici si l'univers change. Osterval (l'ancien KEYGENME) : des contraintes à découvrir une à une sur un compte et une licence ; un algorithme d'empreinte connu à reconnaître ; une contrainte écrite nulle part à déduire. Ne pas annoncer le nombre de paliers.
Ne pas donner les algorithmes aux étudiants : les reconnaître fait partie de l'exercice.
-->

---

## Ce qu'on attend de vous

- Un **rapport** qui détaille la démarche, TP par TP : les hypothèses, ce qui les a confirmées
- Les instructions assembleur citées dans des **blocs de code**, pas en captures d'écran
- Les **algorithmes** identifiés dans chaque programme
- Vos **programmes** (keygen, déchiffreur…), en C ou en Python, qui **compilent et fonctionnent**

<div class="astuce">

Tenez un journal pendant l'analyse : le rapport s'écrit presque tout seul.

</div>

<!--
Repris des consignes de l'ancien module. À COMPLÉTER : date et mode de remise, barème, nom de l'archive. Les anciennes consignes (adresse de messagerie, date du 17 janvier, barème sur cinq TP) sont périmées et n'ont pas été reprises.
Ancienne règle à confirmer : « tout fichier source qui ne compile pas entraîne zéro au TP », et « il n'est pas conseillé de tout faire en Python ».
-->

---

## Pour aller plus loin

- ***Reverse Engineering for Beginners*** — Dennis Yurichev, `beginners.re` : libre et gratuit
- ***Practical Malware Analysis*** — M. Sikorski, A. Honig (No Starch Press) : la méthode, IDA, les API Windows
- ***The IDA Pro Book*** — Chris Eagle (No Starch Press) : la référence sur l'outil
- **Documentation Microsoft** — *PE Format* : la description officielle du format
- **`crackmes.one`** : des programmes d'entraînement de tous niveaux, à analyser en machine virtuelle

<div class="question">Des questions avant de commencer ?</div>

<!--
The IDA Pro Book date de 2011 (2e édition) : l'interface a évolué, mais les principes restent valables. À VÉRIFIER : disponibilité actuelle des sites cités.
L'ancien support se terminait par des offres de stage de 2018 : elles ne sont pas reprises.
-->

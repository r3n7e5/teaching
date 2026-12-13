---
marp: true
theme: eliden
paginate: true
title: "Rétro-ingénierie : correction du TP 1C"
version: "1.0"
lang: fr-FR
---

<style>
code, pre, pre code { font-variant-ligatures: none; }
h2::before { content: "; "; }
</style>

<!-- _class: titre -->
<!-- _paginate: skip -->

### Correction du TP 1C

# Boucles et données

**Renan DARCEL**

<!--
Deck FORMATEUR, à projeter dans les 25 dernières minutes de la séance C : il contient les réponses d'EZ.
-->

---

## Cinquième niveau : la structure

<style scoped>
pre { font-size: 19px; line-height: 1.3; }
</style>

<div class="colonnes">
<div class="log">

```nasm
mov  esi, 403000h    ; data[256]
mov  ecx, 40h
rep  movsd           ; copie sur la pile
cmp  eax, 9          ; strlen
ja   suite           ; au moins 10
call malloc          ; 0x100 octets
mov  [esi+eax], al   ; boucle 1 : t[i] = i
div  edi             ; boucle 2 : i % n
cmp  byte ptr [esi], 4Eh
call memcmp          ; 16 derniers
```

</div>
<div>

1. **copie** de 256 octets de `.data` vers la pile
2. saisie d'au moins **10** caractères
3. `malloc(256)`, puis `t[i] = i`
4. 256 **échanges** pilotés par la saisie
5. trois tests : `t[0] == 'N'`, `t[14] == 0`, et les **16 derniers** octets (`memcmp`)

</div>
</div>

<!--
Fonction 0x401460. La fonction d'échange du source (swapBuffer, 0x401440) a été intégrée : elle existe encore dans le binaire, mais n'est jamais appelée.
-->

---

## Cinquième niveau : la phrase

<div class="colonnes">
<div>

Hex View en `0x403000` :

```text
4E 65 62 75 63 68 61 64 6E 01 7A …
 N  e  b  u  c  h  a  d  n
```

</div>
<div>

- avant les échanges, la case `k` contient **`k`**
- au tour `i`, la case `i` reçoit la case d'indice `saisie[i]` : donc le **code du caractère**
- les premières cases recopient la **phrase**, jusqu'à la première lettre répétée

Réponse : **`Nebuchadnezzar`**

</div>
</div>

<!--
Le vaisseau de Matrix : la culture aide à compléter « Nebuchadn… ». Vérifié par calcul : la phrase reproduit les 256 octets, pas seulement les 18 testés.
Le programme ne teste que 18 octets sur 256 : un contrôle partiel est un contrôle faible.
-->

---

## Dernier niveau : 987

<div class="colonnes">
<div class="log">

```nasm
    mov  ecx, 1
    xor  eax, eax
    ...
boucle:
    ...
    cmp  ecx, 11h        ; 17 tours
    lea  esi, [edx+edi]  ; somme des deux
    jnz  boucle
    call atoi            ; ← F2 avant
    cmp  eax, esi
```

</div>
<div>

- **17** tours ; chaque valeur est la **somme des deux précédentes**
- c'est la suite de **Fibonacci** : 0, 1, 1, 2, 3, 5, 8…
- code optimisé, difficile à suivre : **point d'arrêt après la boucle**
- `esi = 0x3DB` = **987**

Réponse : **`987`** → « Well done ! »

</div>
</div>

<!--
Fonction 0x401550, point d'arrêt en 0x40158F.
-->

---

## EZ.exe, en entier

| Niveau | Réponse | Ce qu'il a fait travailler |
|---|---|---|
| 0 | `TANK` | les **chaînes**, une comparaison intégrée (`repz cmpsb`) |
| 1 | `412` | une **constante** après `atoi` |
| 2 | `6b6370f3` | `strtol` en base 16, un calcul **fait par le compilateur** |
| 3 | `31445` | le **débogueur** : `srand` / `rand` |
| 4 | `Nebuchadnezzar` | une **boucle** et des **données** du programme |
| 5 | `987` | un **algorithme connu** dans du code optimisé |

<!--
Fin de la séquence de trois séances. Suite possible : Meridian ou Osterval, sur le générateur du CTF.
-->

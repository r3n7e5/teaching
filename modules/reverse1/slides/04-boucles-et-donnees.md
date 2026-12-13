---
marp: true
theme: eliden
paginate: true
title: "Rétro-ingénierie : boucles et données"
version: "1.0"
lang: fr-FR
---

<style>
code, pre, pre code { font-variant-ligatures: none; }
h2::before { content: "; "; }
</style>

<!-- _class: titre -->
<!-- _paginate: skip -->

### Séance C

# Lire une boucle et des données

**Renan DARCEL**

<!--
⏱ 10 min en début de séance C. Méthode seulement : ce deck est distribué, il ne contient aucune réponse d'EZ.
-->

---

## Copier un tableau : rep movs

```nasm
mov  esi, offset donnees     ; source
lea  edi, [esp+10h]          ; destination : la pile
mov  ecx, 10h                ; nombre de mots
rep  movsd                   ; copie ecx mots de 4 octets
```

- **`rep movsd`** copie `ecx` fois 4 octets, de `[esi]` vers `[edi]`
- ici : 0x10 × 4 = **64 octets**
- c'est souvent l'**initialisation d'un tableau local** : `unsigned char t[64] = { … };`

Les valeurs d'origine sont **dans le programme**, à l'adresse de `donnees` : **Hex View**.

<!--
Cousins à reconnaître : rep stosd (remplir, memset), repz cmpsb (comparer, vu en séance A).
-->

---

## Reconnaître une boucle

<div class="colonnes">
<div class="log">

```nasm
    xor  eax, eax          ; i = 0
debut:
    mov  byte ptr [esi+eax], 0   ; t[i] = 0
    add  eax, 1            ; i++
    cmp  eax, 40h
    jne  debut             ; tant que i != 64
```

</div>
<div>

1. le **compteur** : un registre mis à 0, puis incrémenté
2. la **borne** : la constante du `cmp`
3. le **saut qui remonte**
4. le **corps** : ce qui est écrit à chaque tour

En C : `for (i = 0; i < 64; i++) t[i] = 0;`

</div>
</div>

<!--
En code optimisé, le compteur reste dans un registre et la condition peut être un jne au lieu d'un jl.
-->

---

## div : le modulo caché

```nasm
mov  eax, ecx          ; i
xor  edx, edx
div  edi               ; edi = n
movzx eax, byte ptr [esi+edx]   ; s[i % n]
```

- après `div`, le **reste** est dans **`edx`**
- un `edx` utilisé **comme indice** juste après : le programme voulait **`i % n`**
- usage typique : **parcourir une chaîne en boucle**, revenir au début quand on arrive au bout

<!--
Rappel du module d'assembleur : quotient dans eax, reste dans edx. Avec movsx au lieu de movzx, le caractère serait lu comme un char signé.
-->

---

## Des données au débogueur

- **Hex View** : les octets bruts, à côté de leur lecture en texte
- **`G`** pour aller à une adresse, **`A`** pour afficher une chaîne, **`D`** pour changer la taille
- Un tableau qui « ressemble à du texte » est un **indice** : le texte a servi à le fabriquer
- Au débogueur : point d'arrêt **avant la comparaison finale**, puis regarder le tableau **calculé** dans la mémoire

<div class="astuce">

Une suite comme 0, 1, 1, 2, 3, 5, 8… dans un registre, au fil des tours : pensez aux **algorithmes connus**.

</div>

À vous : `EZ.exe`, les deux derniers niveaux.

<!--
Transition vers les exercices (55 min).
-->

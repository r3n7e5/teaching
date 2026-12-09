---
title: "TP 1 — Meridian"
sous-titre: "Corrigé"
version: "1.0"
numerotation: false
---

::: info
Corrigé **formateur**. Il décrit la démarche, qui ne change pas d'une année à l'autre. Les **réponses et les drapeaux de l'année**, ainsi que les indices, sont dans `dist/modules/reverse1/ctf/<année>/formateur/reponses-meridian.md`, produit par `modules/reverse1/ctf/generer.py`. Le code C de référence est `modules/reverse1/ctf/meridian/meridian.c`. Durée indicative : 3 h.
:::

# Exercice 1 — Reconnaissance

**La fonction principale.** Fenêtre Strings, double-clic sur le message d'échec (ou sur une invite), puis `X` : une seule fonction les utilise, c'est `main`. L'adresse dépend de la compilation ; la faire renommer aussitôt.

**Le nombre d'étapes.** Il n'est annoncé nulle part : ni par le programme, ni par le sujet, ni par la plateforme. Il se lit dans `main` : la borne de la boucle, ou le nombre d'invites dans la table de chaînes (fenêtre Strings). Il y en a **six**. C'est la première vraie question de reverse du TP.

**Le choix de la vérification.** Une boucle de 0 à 5 : à chaque tour, le programme affiche une invite, lit la saisie avec `fgets`, retire le saut de ligne, puis appelle l'une des **six** fonctions de vérification selon le numéro du tour (un `switch`, compilé en comparaisons successives ou en table de sauts). Chaque fonction renvoie 1 ou 0 dans `eax` ; à 0, le programme affiche le message d'échec et s'arrête.

**Les réponses acceptées.** Chacune est résumée en un entier (la valeur saisie pour les verrous numériques, un calcul sur les caractères pour les deux autres), passé à une fonction qui affiche le drapeau : voir l'exercice 5.

::: astuce
Premier réflexe à faire prendre : renommer les six fonctions `verrou0` à `verrou5` dès qu'on les a situées, avant même de les lire. Le `main` devient lisible d'un coup.
:::

# Exercice 2 — Ce qui se lit

Les étapes 0, 1 et 2. Les « verrous » de ce corrigé sont les étapes, numérotées comme dans le source.

**Verrou 0.** `strlen` (deux fois) puis `strncmp` : la saisie doit avoir la même longueur que la chaîne attendue, et lui être identique. La chaîne est en clair dans le programme, visible dans la fenêtre Strings.

**Verrou 1.** La saisie est convertie en entier par `atoi`, puis comparée à une constante rangée dans une variable locale au début de la fonction. IDA l'affiche en hexadécimal : touche `H` pour la lire en décimal. La saisie doit compter au moins deux caractères (`strlen` > 1).

**Verrou 2.**

```c
valeur = strtoul(saisie, NULL, 16);    /* la saisie est un nombre hexadécimal */
valeur = valeur ^ CLE;
if (valeur == ATTENDU)
    return 1;
```

Le `xor` est réversible : `saisie = ATTENDU ^ CLE`. Les deux constantes sont dans le listing ; le calcul se fait à la main ou avec une calculatrice en mode programmeur. La réponse se saisit en hexadécimal, sans préfixe.

# Exercice 3 — Ce qui ne se lit pas

**Les fonctions.** `atoi`, puis `srand` avec une constante, puis `rand` : la saisie est comparée au premier nombre pseudo-aléatoire tiré après l'initialisation. Cette valeur n'est écrite nulle part : elle est **calculée à l'exécution** par la bibliothèque C.

**Le point d'arrêt.** Sur l'instruction qui suit l'appel à `rand` : la valeur de retour est dans `eax`. Il faut d'abord franchir les trois premiers verrous, et saisir au moins deux caractères pour entrer dans le `if`. Piège classique : `eax` est affiché en hexadécimal, alors que la réponse attendue passe par `atoi`, donc en **décimal**.

**La constante.** La graine de `srand` est la valeur trouvée au verrou 2. Sans importance pour la résolution, mais cela récompense ceux qui tiennent leur journal.

::: astuce
`rand` est déterministe : même graine, même suite. C'est pour cela que le programme attend toujours la même réponse, et c'est le message de sécurité à faire passer : `srand` avec une constante, ou avec l'heure, ne protège rien.
:::

# Exercice 4 — Ce qui résiste

**Verrou 4.** La saisie doit compter au moins 10 caractères. La fonction :

1. alloue 256 octets (`malloc(0x100)`) ;
2. les remplit avec les valeurs 0 à 255 ;
3. pour `i` de 0 à 255, échange la case `i` et la case dont l'indice est le caractère `saisie[i % longueur]` ;
4. compare deux cases, puis la table entière (`memcmp`), à une table de 256 octets rangée dans le programme.

```c
table = malloc(0x100);
for (i = 0; i < 0x100; i++)
    table[i] = i;
for (i = 0; i < 0x100; i++)
    echange(table, saisie[i % longueur], i);
if (memcmp(table, attendu, 0x100) == 0)
    return 1;
```

**Résolution.** Au tour `i`, la case `i` reçoit le contenu de la case désignée par le caractère : tant que cette case n'a pas encore bougé, elle contient son propre indice, c'est-à-dire **le code ASCII du caractère**. Les premiers octets de la table attendue se lisent donc presque comme la phrase de passe ; quelques positions sont faussées par des échanges antérieurs ou ultérieurs. On lit le début dans la fenêtre Hex View, on devine la suite, et on confirme en exécutant.

::: attention
C'est une marche nettement plus haute que les autres verrous : c'est ici que la salle décroche. Prévoir de débloquer le quatrième indice au tableau si plus de la moitié du groupe est arrêtée depuis vingt minutes. Faire remarquer la parenté avec l'initialisation de RC4 (une table de 256 octets mélangée par une clé).
:::

**Verrou 5.** La boucle garde deux valeurs et les additionne à chaque tour : c'est la **suite de Fibonacci**. Le nombre de tours est une constante de la boucle ; la réponse est le terme obtenu en sortie, à calculer à la main ou à lire au débogueur après la boucle.

# Exercice 5 — D'où viennent les empreintes ?

**La production d'un drapeau.** Le programme contient six tables de 64 octets, une par verrou. Quand un verrou est ouvert, `main` résume la réponse en un entier, puis une fonction s'en sert comme graine d'une suite pseudo-aléatoire (`graine = graine * 1103515245 + 12345`) et combine chaque octet de la table par un `xor` avec un octet de cette suite. Le résultat, affiché caractère par caractère, est le drapeau : 64 chiffres hexadécimaux, une empreinte SHA-256 calculée à l'avance. Aucun calcul de SHA-256 n'a lieu dans le programme.

**Le saut forcé.** La graine vient de ce qui a été **saisi**, pas du résultat de la vérification. Avec une mauvaise saisie, la suite est différente et le `xor` produit des octets sans signification : le drapeau affiché est faux, la plateforme le refuse.

::: astuce
À faire remarquer : c'est le même principe que le verrou 3 (une suite déterministe à partir d'une graine), utilisé ici pour protéger une donnée. Un étudiant qui a compris la fonction peut écrire le programme qui déchiffre les six tables à partir des six réponses : bon exercice de fin.
:::

# Pour aller plus loin

- **`meridian-O2.exe`.** La logique est la même, la forme change : moins de prologues `push ebp` / `mov ebp, esp`, variables gardées dans des registres plutôt que sur la pile, calculs regroupés. Les repères restent valables : les chaînes, les fonctions importées, les constantes.
- **Sans débogueur.** Il faut reproduire le `rand` de la bibliothèque C utilisée par le programme : `etat = etat * 214013 + 2531011`, puis `(etat >> 16) & 0x7FFF`. Le résultat dépend de la bibliothèque : le même source compilé sous Linux attendrait une autre réponse.
- **Dans l'autre sens.** On rejoue les échanges à l'envers, du dernier au premier, sur la table attendue : exercice d'écriture de code, à réserver aux plus rapides.

# Notes pour le formateur

- **Nombre d'étapes caché** : dans CTFd, chaîner les épreuves par prérequis et masquer celles qui sont verrouillées, sinon la liste des épreuves donne la réponse. Ne pas l'annoncer à l'oral non plus.
- **Suivi** : un drapeau par étape, donc la plateforme montre où en est chacun, étape par étape. Le verrou 4 est celui où regarder qui décroche.
- **Avant la séance** : lancer le générateur, distribuer le contenu de `binaires/` et lui seul, importer `ctfd.csv` dans la plateforme. Le générateur vérifie lui-même les binaires.
- **Antivirus** : un exécutable non signé qui fait du `xor` peut être signalé. Le prévoir dans la machine virtuelle.
- **Mécanismes** repris de l'ancien `EZ` (`_old/EZ.cpp`). Différences : la comparaison du verrou 4 porte sur toute la table ; chaque verrou affiche son drapeau ; l'univers et toutes les réponses viennent du fichier de configuration de l'année.

# Historique des versions

| Version | Date | Modifications |
|---|---|---|
| 1.0 | Décembre 2026 | Première version. Refonte de l'ancien `EZ` (`_old/EZ.cpp`) : univers original, une empreinte par étape, réponses produites par le générateur du CTF. |

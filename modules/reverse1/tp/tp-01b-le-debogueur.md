---
title: "TP 1B — Le débogueur"
sous-titre: "Travaux pratiques"
version: "1.0"
numerotation: false
docx: true          # version Word à remplir et à rendre, en plus du PDF
---

::: objectifs
- Lire une fonction optimisée, où le code compilé ne ressemble plus au source.
- Utiliser le débogueur pour obtenir une valeur qui n'existe qu'à l'exécution.
- Comprendre comment un `switch` est compilé.
:::

::: prerequis
La séance A, et `EZ.exe` ouvert dans IDA avec vos renommages. Si vous les avez perdus : la séance A est corrigée, reprenez ses adresses.
:::

# Déroulement de la séance

| Temps | |
|---|---|
| **10 min** | la méthode du jour, projetée |
| **55 min** | les exercices, chacun à son rythme |
| **25 min** | la **correction**, projetée |

Vous avez fini avant la correction ? Passez à **« Si vous avez fini »**, à la fin.

# Exercice 1 — Le switch de main [10 min]{.points}

`main` ne contient pas une suite de `if`, mais l'instruction `jmp dword ptr [edi*4+…]`. Que fait-elle ? Combien de cas y a-t-il ?

::: {.reponse lignes=3}
:::

Ouvrez l'adresse de la table (`G`) et affichez son contenu. Complétez : pour chaque niveau, l'adresse où saute `main`, puis la fonction appelée. Les niveaux sont numérotés à partir de 0, comme le compteur de `main` : le niveau 0 est la première question.

::: grille
| Niveau | Adresse dans `main` | Fonction de niveau |
|---|---|---|
| 0 | | |
| 1 | | |
| 2 | | |
| 3 | | |
| 4 | | |
| 5 | | |
:::

# Exercice 2 — Le troisième niveau [15 min]{.points}

Quelle fonction de la bibliothèque C lit votre saisie dans ce niveau ? Avec quels arguments ? Qu'en déduisez-vous sur la forme de la réponse ?

::: {.reponse lignes=3}
:::

À quelle constante la valeur est-elle comparée ? Quelle est la réponse ?

::: {.reponse lignes=2}
:::

::: info
Le programme d'origine appliquait un `xor` à votre saisie avant de la comparer. Vous ne le trouverez pas dans le listing : le compilateur, en mode optimisé, a fait le calcul **à l'avance** et ne compare plus qu'à une constante. Le code lu n'est pas toujours le code écrit.
:::

# Exercice 3 — Le quatrième niveau [30 min]{.points}

Quelles fonctions importées sont appelées dans ce niveau, et dans quel ordre ? Avec quelle valeur la première est-elle appelée ? Vous a-t-on déjà montré cette valeur ?

::: {.reponse lignes=3}
:::

Pourquoi la valeur attendue n'apparaît-elle nulle part dans le listing ?

::: {.reponse lignes=2}
:::

Posez un point d'arrêt **juste après** l'appel qui fournit la valeur attendue, puis lancez le programme et répondez aux trois premiers niveaux. Que vaut `eax` à l'arrêt ? Donnez-le en hexadécimal **et** en décimal (touche `H` dans IDA).

::: {.reponse lignes=2}
:::

Sous quelle forme faut-il saisir la réponse : hexadécimal ou décimal ? Qu'est-ce qui le dit dans le listing ? Vérifiez en franchissant le niveau.

::: {.reponse lignes=2}
:::

# Si vous avez fini

À traiter dans l'ordre : ce n'est pas corrigé en séance.

La réponse du quatrième niveau est-elle la même à chaque lancement ? Pourquoi ? Qu'en pensez-vous, si `rand` servait à fabriquer un mot de passe ?

::: {.reponse lignes=3}
:::

La fonction `rand` de la bibliothèque C de Windows calcule `état = état × 214013 + 2531011`, puis renvoie `(état >> 16) & 0x7FFF`, l'état de départ étant la graine. Écrivez en Python ou en C un programme qui calcule la réponse **sans débogueur**.

::: {.reponse lignes=8}
:::

---
title: "TP 1 — Meridian"
sous-titre: "Travaux pratiques"
version: "1.0"
numerotation: false
docx: true          # version Word à remplir et à rendre, en plus du PDF
---

::: objectifs
- Prendre ses marques dans IDA : chaînes, références croisées, renommage, commentaires.
- Appliquer la méthode du cours : analyse statique d'abord, débogueur quand la lecture ne suffit plus.
- Reconnaître des constructions et un algorithme connus dans du code compilé.
:::

::: prerequis
Le cours de rétro-ingénierie et le module Assembleur x86. Une machine virtuelle Windows avec IDA, et le programme `meridian.exe`.
:::

# La cible

Le casino Meridian pilote toute sa sécurité depuis un centre de contrôle joignable à distance : caméras, portes, coffres, alarmes. Vous avez mis la main sur le programme de connexion, `meridian.exe`.

Prenez le contrôle.

# Règles du jeu

- Le système vous interroge. À la première mauvaise réponse, il coupe la session.
- Chaque étape franchie affiche une **empreinte** de 64 caractères : c'est un drapeau. Déposez-le aussitôt sur la plateforme, l'épreuve suivante s'y débloque.
- **Le nombre d'étapes n'est pas annoncé.** Le découvrir fait partie du défi.
- Des **indices** sont disponibles sur la plateforme. Ils coûtent des points : cherchez d'abord, mais ne restez pas bloqué une heure.

::: attention
Forcer un saut dans le débogueur fait passer une étape, mais l'empreinte affichée est alors **fausse** : la plateforme la refuse. Ce qui compte, c'est de **comprendre** ce que le système attend.
:::

::: info
Le programme s'analyse et s'exécute **dans la machine virtuelle**. Prenez un instantané avant de commencer.
:::

# Fiche d'accompagnement

Cette fiche ne donne aucune réponse : elle rappelle les gestes utiles, dans l'ordre où vous en aurez besoin.

| Quand | Geste dans IDA |
|---|---|
| Pour commencer | Fenêtre **Strings** (`Maj`+`F12`) : les messages du programme. Double-clic, puis `X` : qui utilise cette chaîne ? |
| Dès qu'une fonction est comprise | `N` pour la **renommer**, `:` pour la **commenter**. Faites-le aussi pour les variables. |
| Devant une constante | `H` bascule entre hexadécimal et décimal, `R` l'affiche comme caractère. |
| Devant une fonction importée | Son nom dit ce qu'elle fait : cherchez sa documentation plutôt que de la lire. |
| Quand la valeur n'est pas dans le listing | **Débogueur** : `F2` pose un point d'arrêt, `F9` lance, `F8` avance d'un pas. Les registres sont à droite. |
| Pour lire une table | Fenêtre **Hex View**, synchronisée avec le listing. |

La méthode, pour chaque étape :

1. trouver la fonction qui la vérifie ;
2. regarder ce qu'elle reçoit et ce qu'elle renvoie ;
3. repérer les fonctions connues qu'elle appelle ;
4. la renommer ;
5. formuler une hypothèse, puis la vérifier.

# Journal de bord

Tenez ce journal **au fil de l'eau** : une ligne par étape, il sert de base à votre compte rendu. Ajoutez des lignes s'il en manque.

::: grille
| Étape (ce que demande le système) | Adresse de la fonction | Ce qu'elle attend (votre hypothèse) | Statique ou dynamique ? | Réponse |
|---|---|---|---|---|
| | | | | |
| | | | | |
| | | | | |
| | | | | |
| | | | | |
| | | | | |
| | | | | |
| | | | | |
:::

# Exercice 1 — Reconnaissance [20 min]{.points}

Lancez `meridian.exe` et répondez n'importe quoi. Relevez le message de refus, puis retrouvez-le dans IDA.

À quelle adresse se trouve la fonction principale du programme ? Comment l'avez-vous trouvée ?

::: {.reponse lignes=2}
:::

Combien d'étapes le système comporte-t-il ? Comment le savez-vous **sans les avoir franchies** ?

::: {.reponse lignes=3}
:::

Comment le programme choisit-il la fonction de vérification à appeler à chaque tour ?

::: {.reponse lignes=2}
:::

Que fait le programme d'une réponse acceptée ? (Suivez la saisie après la vérification.)

::: {.reponse lignes=2}
:::

# Exercice 2 — Ce qui se lit [45 min]{.points}

Les premières étapes se franchissent **en lisant** le code. Remplissez le journal au fur et à mesure.

Quelles fonctions de la bibliothèque C reconnaissez-vous dans les fonctions de vérification ? À quoi sert chacune ?

::: {.reponse lignes=4}
:::

Une étape applique un calcul à votre saisie avant de la comparer. Écrivez ce calcul en C. Comment remonter du résultat attendu à la saisie ?

::: {.reponse lignes=4}
:::

# Exercice 3 — Ce qui ne se lit pas [30 min]{.points}

Une étape attend une valeur qui n'apparaît nulle part dans le listing. Quelles fonctions importées sont appelées avant la comparaison, et pourquoi la valeur est-elle introuvable à la lecture ?

::: {.reponse lignes=3}
:::

Où posez-vous votre point d'arrêt, et quel registre lisez-vous ?

::: {.reponse lignes=2}
:::

Une constante de cette étape vous rappelle-t-elle quelque chose ?

::: {.reponse lignes=1}
:::

# Exercice 4 — Ce qui résiste [1h15]{.points}

Une étape est nettement plus difficile que les autres. Décrivez ce que sa fonction fait de votre saisie, pas à pas : ce qu'elle alloue, ses boucles, sa comparaison finale.

::: {.reponse lignes=6}
:::

Écrivez cette fonction en C.

::: {.reponse lignes=12}
:::

Une autre étape repose sur une boucle. Que calcule-t-elle ? Quel algorithme connu reconnaissez-vous ?

::: {.reponse lignes=3}
:::

# Exercice 5 — D'où viennent les empreintes ? [15 min]{.points}

Les empreintes ne sont pas dans la fenêtre Strings. Comment celle d'une étape est-elle produite, et à partir de quoi ?

::: {.reponse lignes=4}
:::

Pourquoi forcer un saut au débogueur affiche-t-il une empreinte fausse ?

::: {.reponse lignes=2}
:::

# Pour aller plus loin

- **Un autre compilateur.** Ouvrez `meridian-O2.exe` : c'est le même programme, compilé avec optimisation. Retrouvez chaque vérification. Qu'est-ce qui a changé dans la forme du code, et qu'est-ce qui est resté ?
- **Sans débogueur.** Écrivez un programme qui calcule la réponse de l'étape qui ne se lit pas. De quoi dépend son résultat ?
- **Dans l'autre sens.** Écrivez un programme qui, à partir de la table de l'étape difficile, retrouve la saisie attendue.

# Compte rendu

À rendre : ce document complété, avec le journal de bord, et le code C de chaque fonction de vérification tel que vous l'avez reconstitué. Citez les instructions assembleur utiles dans des blocs de code, pas en captures d'écran.

---
title: "TP 1C — Boucles et données"
sous-titre: "Travaux pratiques"
version: "1.0"
numerotation: false
docx: true          # version Word à remplir et à rendre, en plus du PDF
---

::: objectifs
- Lire des boucles optimisées et la manipulation d'un tableau.
- Exploiter des données rangées dans le programme pour en déduire une saisie.
- Reconnaître un algorithme connu, et confirmer une hypothèse au débogueur.
:::

::: prerequis
Les séances A et B, et `EZ.exe` ouvert dans IDA avec vos renommages. Les réponses des quatre premiers niveaux, données en correction de la séance B.
:::

# Déroulement de la séance

| Temps | |
|---|---|
| **10 min** | la méthode du jour, projetée |
| **55 min** | les exercices, chacun à son rythme |
| **25 min** | la **correction**, projetée |

# Exercice 1 — Le cinquième niveau : lire [25 min]{.points}

La fonction commence par copier 256 octets vers la pile. Quelle instruction fait la copie ? D'où viennent ces octets (adresse) ?

::: {.reponse lignes=2}
:::

Quelle longueur minimale la saisie doit-elle avoir ? Qu'est-ce qui le montre ?

::: {.reponse lignes=2}
:::

La fonction alloue ensuite une zone de 256 octets, puis exécute **deux boucles**. Décrivez ce que fait chacune. À quoi sert l'instruction `div` dans la seconde ?

::: {.reponse lignes=6}
:::

À quoi la zone est-elle finalement comparée ? Combien de tests y a-t-il ?

::: {.reponse lignes=3}
:::

Écrivez la fonction en C.

::: {.reponse lignes=12}
:::

# Exercice 2 — Le cinquième niveau : trouver la phrase [15 min]{.points}

Affichez les 256 octets de départ dans la fenêtre **Hex View**. Que remarquez-vous dans les premiers octets ?

::: {.reponse lignes=2}
:::

Pourquoi les premières cases du résultat contiennent-elles, le plus souvent, les codes des premiers caractères de la saisie ? (Pensez à ce que contient la zone avant les échanges.)

::: {.reponse lignes=3}
:::

Formulez une hypothèse sur la réponse, puis vérifiez-la : au débogueur, ou simplement en la saisissant.

::: {.reponse lignes=2}
:::

# Exercice 3 — Le dernier niveau [15 min]{.points}

La fonction contient une boucle. Combien de tours fait-elle ? Que calcule-t-elle ? Quel algorithme connu reconnaissez-vous ?

::: {.reponse lignes=4}
:::

Posez un point d'arrêt juste après la boucle et lisez le résultat dans le registre qui le contient. Quelle est la réponse ?

::: {.reponse lignes=2}
:::

# Si vous avez fini

À traiter dans l'ordre : ce n'est pas corrigé en séance.

Le programme contient une petite fonction qui échange deux octets d'un tableau, mais aucune instruction ne l'appelle. Retrouvez-la. Pourquoi est-elle là, et pourquoi n'est-elle jamais appelée ?

::: {.reponse lignes=4}
:::

Écrivez un programme qui, à partir de la table de 256 octets, retrouve la phrase **sans la deviner**.

::: {.reponse lignes=8}
:::

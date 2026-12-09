---
title: "TP 2 — Osterval"
sous-titre: "Travaux pratiques"
version: "1.0"
numerotation: false
docx: true          # version Word à remplir et à rendre, en plus du PDF
---

::: objectifs
- Retrouver, une à une, les contraintes qu'un programme impose à ses entrées.
- Reconnaître un algorithme connu sans le lire, à partir de ses constantes.
- Déduire une contrainte que le code n'écrit nulle part, puis produire une entrée valide.
:::

::: prerequis
Le TP Meridian. Une machine virtuelle Windows avec IDA, le programme `osterval.exe`, et de quoi écrire un petit programme (Python ou C).
:::

# La cible

La sécurité du Meridian est entre vos mains, mais pas ses coffres : ils sont pilotés par le logiciel de leur fabricant, Osterval, qui ne passe en mode maintenance que pour un technicien muni d'une licence.

Vous avez l'outil de maintenance, `osterval.exe`. Vous n'avez ni compte, ni licence.

Forgez-les.

# Règles du jeu

- Le programme vérifie des **contraintes**, l'une après l'autre. Il ne dit jamais laquelle a échoué.
- Chaque contrainte satisfaite affiche un message et une **empreinte** de 64 caractères : c'est un drapeau, à déposer sur la plateforme.
- **Le nombre de contraintes n'est pas annoncé.**
- Des **indices** sont disponibles sur la plateforme, contre des points.

::: info
**Vous pouvez écrire vos programmes avec une IA.** Ce n'est pas le code qui est évalué, mais ce que vous avez compris du binaire : chaque contrainte, l'endroit du programme qui la prouve, et la façon de la satisfaire. Votre journal doit pouvoir être défendu à l'oral, adresse par adresse.
:::

::: attention
Forcer un saut dans le débogueur fait passer une contrainte, mais l'empreinte affichée est alors fausse.
:::

# Fiche d'accompagnement

| Quand | Geste |
|---|---|
| Pour commencer | Lancez le programme sans argument, puis avec des arguments au hasard. |
| Pour trouver les arguments dans le code | `main` reçoit `argc` et `argv` : `argv[1]` et `argv[2]` sont des pointeurs sur vos deux chaînes. |
| Pour déboguer avec des arguments | Dans IDA : *Debugger › Process options › Parameters*. |
| Devant une fonction appelée plusieurs fois de suite | Comparez les arguments d'un appel à l'autre : qu'est-ce qui change ? |
| Devant une fonction longue, pleine de constantes | Ne la lisez pas. Cherchez ses constantes : un algorithme connu se reconnaît à elles. |
| Pour vérifier une hypothèse sur un calcul | Point d'arrêt après le calcul, puis lecture du tampon dans la fenêtre *Hex View*. |

# Journal des contraintes

Une ligne par contrainte, **dans l'ordre où le programme les vérifie**. Ajoutez des lignes s'il en manque.

::: grille
| La contrainte, en une phrase | Adresse du test | Comment la satisfaire | Empreinte obtenue ? |
|---|---|---|---|
| | | | |
| | | | |
| | | | |
| | | | |
| | | | |
| | | | |
| | | | |
| | | | |
:::

# Exercice 1 — Reconnaissance [20 min]{.points}

Que répond le programme sans argument ? Avec deux arguments quelconques ?

::: {.reponse lignes=2}
:::

Retrouvez le message de refus dans IDA. Depuis combien d'endroits du programme y arrive-t-on ? Qu'est-ce que cela vous apprend ?

::: {.reponse lignes=3}
:::

Combien de messages différents le programme peut-il afficher avant son verdict ?

::: {.reponse lignes=2}
:::

# Exercice 2 — Ce que le programme exige ouvertement [45 min]{.points}

Les premières contraintes se lisent directement. Notez chacune dans le journal.

Quelle forme doit avoir le premier argument ? Et le second ?

::: {.reponse lignes=4}
:::

Le second argument est transformé avant d'être examiné. Décrivez les étapes de cette transformation, puis écrivez-la en C.

::: {.reponse lignes=8}
:::

Une partie de cette transformation peut s'écrire beaucoup plus simplement. Laquelle, et comment ?

::: {.reponse lignes=3}
:::

Que doit contenir le résultat pour franchir le test suivant ? Qu'en déduisez-vous sur le second argument ?

::: {.reponse lignes=3}
:::

# Exercice 3 — La grande fonction [30 min]{.points}

Une fonction beaucoup plus longue que les autres reçoit le premier argument. Quel algorithme reconnaissez-vous, et à quoi ?

::: {.reponse lignes=3}
:::

Que compare le programme après l'avoir appelée ?

::: {.reponse lignes=2}
:::

# Exercice 4 — Ce que le programme n'écrit nulle part [45 min]{.points}

Deux contraintes portent sur les mêmes octets. Rapprochez-les : qu'en déduisez-vous sur le **premier** argument ?

::: {.reponse lignes=4}
:::

Combien de valeurs le premier argument peut-il prendre ? Combien, selon vous, satisfont cette contrainte ?

::: {.reponse lignes=3}
:::

Écrivez le programme qui trouve la bonne. Collez-le ici, avec son résultat.

::: {.reponse lignes=12}
:::

# Exercice 5 — Le dernier octet [20 min]{.points}

Il reste une partie du second argument qui n'a pas encore servi. Quelle contrainte porte sur elle ?

::: {.reponse lignes=3}
:::

Donnez la ligne de commande complète qui met l'outil en mode maintenance.

::: {.reponse lignes=2}
:::

# Pour aller plus loin

- **Pourquoi pas pour n'importe qui ?** Expliquez pourquoi il est impossible de fabriquer une licence pour un compte de votre choix. Que faudrait-il changer dans le programme pour que ce soit possible ?
- **Changement d'échelle.** Si le compte comptait dix chiffres au lieu de six, combien de temps prendrait votre recherche ? Et si la valeur recherchée faisait huit octets au lieu de trois ?
- **Un autre compilateur.** Retrouvez les mêmes contraintes dans `osterval-O2.exe`. La grande fonction est-elle toujours reconnaissable ?

# Compte rendu

À rendre : ce document complété, avec le journal des contraintes et votre programme de recherche. Citez les instructions assembleur qui prouvent chaque contrainte dans des blocs de code, pas en captures d'écran.

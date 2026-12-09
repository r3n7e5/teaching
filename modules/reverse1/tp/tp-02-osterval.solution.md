---
title: "TP 2 — Osterval"
sous-titre: "Corrigé"
version: "1.0"
numerotation: false
---

::: info
Corrigé **formateur**. Il décrit la démarche, qui ne change pas d'une année à l'autre. Le **compte, la licence et les empreintes de l'année**, ainsi que les indices et le programme de recherche, sont dans `dist/modules/reverse1/ctf/<année>/formateur/reponses-osterval.md`, produit par `modules/reverse1/ctf/generer.py`. Le code C de référence est `modules/reverse1/ctf/osterval/osterval.c`. Durée indicative : 2h30 à 3 h.
:::

# L'idée du TP

Le programme vérifie quatre contraintes, dans l'ordre, et affiche une empreinte à chacune. La troisième en cache une cinquième, **écrite nulle part** : c'est elle, l'exercice.

| Palier | Contrainte | Nature |
|---|---|---|
| 1 | forme du compte et de la licence | se lit |
| 2 | la licence, décodée et démêlée, commence par une valeur magique | se lit, avec un calcul à simplifier |
| 3 | ses 20 premiers octets sont le SHA-1 du compte | algorithme à reconnaître |
| caché | donc le SHA-1 du compte commence par la valeur magique : un seul compte convient | **à déduire**, puis force brute |
| 4 | son dernier octet est une somme de contrôle du compte | se lit |

Le nombre de paliers n'est annoncé nulle part : ni dans le programme, ni dans le sujet, ni sur la plateforme.

# Exercice 1 — Reconnaissance

**Sans argument**, le programme affiche son nom et son usage : il attend un technicien et une licence. **Avec deux arguments quelconques**, il répond seulement que la licence est refusée.

**Le message de refus.** Fenêtre Strings, puis `X` : on y arrive par un seul bloc, lui-même atteint par plusieurs sauts conditionnels répartis dans `main`. Chacun de ces sauts est une contrainte : les compter donne déjà le plan du programme, et l'ordre des tests.

**Les messages.** Une table de chaînes est utilisée par la fonction qui affiche les empreintes : il y a un message par palier. C'est la façon de connaître leur nombre sans les avoir franchis.

# Exercice 2 — Ce que le programme exige ouvertement

**La forme.** Deux fonctions de test, appelées au début de `main`. Le compte fait exactement 9 caractères : deux lettres fixes (comparées une à une), un tiret, puis six chiffres (`'0'` à `'9'`). La licence fait 42 caractères, tous hexadécimaux. Tout compte de cette forme et toute licence de 42 chiffres franchissent le premier palier.

**La transformation.** La licence est convertie de l'hexadécimal vers 21 octets, puis une même fonction est appelée dans une boucle, avec une clé différente à chaque tour : elle applique un `xor` à chaque octet.

```c
decoder(argv[2], licence);                    /* 42 chiffres hexadécimaux -> 21 octets */
for (i = 0; i < sizeof(CLES); i++)
    demeler(licence, 21, CLES[i]);            /* licence[j] ^= CLES[i] pour chaque octet */
```

**La simplification.** Plusieurs `xor` à la suite reviennent à un seul, par le `xor` de toutes les clés. Les cinq passes se réduisent à une.

**Le test suivant.** Les trois premiers octets du résultat, assemblés en un entier, sont comparés à une constante : la **valeur magique**. La licence doit donc commencer par cette valeur, passée au `xor` unique. On franchit le deuxième palier avec n'importe quel compte de la bonne forme et une licence qui commence ainsi.

::: astuce
Moment à souligner : le palier s'obtient en **construisant** une entrée à partir d'une constante du programme. C'est le geste de base d'un générateur de clés.
:::

# Exercice 3 — La grande fonction

**L'algorithme.** Les constantes `0x67452301`, `0xEFCDAB89`, `0x98BADCFE`, `0x10325476`, `0xC3D2E1F0`, puis `0x5A827999`, `0x6ED9EBA1`, `0x8F1BBCDC`, `0xCA62C1D6`, et une boucle de 80 tours : c'est **SHA-1**. Une recherche de ces constantes sur Internet le donne en quelques secondes. Les quatre premières sont communes à MD5 : c'est la cinquième et les 80 tours qui tranchent.

**La comparaison.** Le SHA-1 du compte (20 octets) est comparé par `memcmp` aux 20 premiers octets de la licence démêlée.

::: attention
C'est ici que certains se lancent dans la lecture des 80 tours. Rappeler l'étape 3 de la méthode : identifier une fonction connue, c'est se dispenser de l'analyser. On vérifie l'hypothèse au débogueur, en comparant le tampon de sortie au SHA-1 du compte calculé par un autre outil.
:::

# Exercice 4 — Ce que le programme n'écrit nulle part

**La déduction.** Les 20 premiers octets de la licence démêlée doivent commencer par la valeur magique (palier 2) **et** être le SHA-1 du compte (palier 3). Donc le SHA-1 du compte doit lui-même commencer par la valeur magique. Aucune instruction ne teste cela : la contrainte naît de la rencontre des deux autres.

**Le décompte.** Six chiffres : un million de comptes possibles. La valeur magique fait trois octets, soit une chance sur 2²⁴ (environ 16,8 millions) pour un compte pris au hasard : on s'attend à ce qu'aucun ne convienne. Il y en a pourtant exactement **un** : il a été choisi par le générateur, qui a vérifié qu'il est seul.

**La recherche.** On essaie le million de comptes ; le programme est dans `reponses-osterval.md`. Quelques secondes en Python.

::: astuce
Les étudiants peuvent écrire ce programme avec une IA, et le sujet le dit. Ce qui se note, c'est la déduction : la faire formuler à l'oral (« pourquoi mon compte de test ne passera-t-il jamais ? »). Un étudiant qui a le compte sans savoir expliquer d'où vient la contrainte n'a pas fait le TP.
:::

# Exercice 5 — Le dernier octet

Le 21e octet de la licence démêlée est comparé à l'octet de poids faible d'une somme : celle des codes ASCII des neuf caractères du compte, augmentée d'une constante. Il se calcule directement, puis se repasse au `xor` unique pour obtenir les deux derniers chiffres de la licence.

La ligne de commande complète de l'année est dans `reponses-osterval.md`.

# Pour aller plus loin

- **Pourquoi pas pour n'importe qui ?** Parce que la valeur magique est comparée à des octets qui dépendent du compte : seul un compte dont le SHA-1 commence ainsi peut avoir une licence. Pour permettre un vrai générateur de clés, il faudrait ranger la valeur magique dans un champ à part de la licence, distinct de l'empreinte du compte.
- **Changement d'échelle.** Dix chiffres : dix mille fois plus d'essais, donc des heures au lieu de secondes. Huit octets à retrouver au lieu de trois : 2⁶⁴ essais en moyenne, hors de portée. C'est le principe de la preuve de travail.
- **`osterval-O2.exe`.** Les fonctions courtes sont intégrées dans `main` et la boucle des `xor` peut être réarrangée, mais les constantes de SHA-1 sont toujours là : c'est le repère le plus robuste.

# Notes pour le formateur

- **Avant la séance** : lancer le générateur, distribuer le contenu de `binaires/` et lui seul, importer `ctfd.csv`. Le générateur vérifie lui-même les binaires, ainsi que l'unicité du compte.
- **Nombre de paliers caché** : dans CTFd, chaîner les épreuves par prérequis et masquer celles qui sont verrouillées. Ne pas l'annoncer à l'oral.
- **Lecture de la plateforme** : les paliers 1 et 2 tombent vite ; l'écart entre le palier 2 et le palier 3 mesure la déduction. C'est là que se voit qui a compris. Le palier 4 suit en général de près.
- **IA** : autorisée pour le code. Une IA à qui l'on donne le pseudo-code décompilé peut aussi trouver les contraintes : les horodatages des paliers et deux questions à l'oral suffisent à savoir qui a suivi le chemin.
- **Origine** : les mécanismes viennent de l'ancien `KEYGENME` (`_old/KEYGENME/main.c`). Différences : la forme du compte est imposée et la valeur magique passe de deux à trois octets, pour qu'un seul compte convienne ; la somme de contrôle a son propre octet dans la licence au lieu de contraindre le dernier octet du SHA-1 ; chaque contrainte affiche son empreinte ; toutes les constantes viennent du fichier de configuration.

# Historique des versions

| Version | Date | Modifications |
|---|---|---|
| 1.0 | Décembre 2026 | Première version. Refonte de l'ancien `KEYGENME` (`_old/KEYGENME/`) : contraintes à découvrir par paliers, solution unique, constantes produites par le générateur du CTF. |

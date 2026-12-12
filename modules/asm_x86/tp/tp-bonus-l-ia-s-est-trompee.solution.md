---
title: "TP bonus — L'IA s'est trompée"
sous-titre: "Corrigé"
version: "1.0"
numerotation: false
---

::: info
Corrigé **formateur**. Listings produits par `gcc -m32 -O0 -masm=intel -fno-pic -fno-asynchronous-unwind-tables -fno-stack-protector -fcf-protection=none -mpreferred-stack-boundary=2` (gcc 11), sans retouche ; les explications de l'« assistant » ont été écrites pour l'exercice. Durée : 1h30 à 2h pour l'ensemble, à donner aux plus rapides, en entier ou par morceaux.
:::

| Exercice | Fonction | Type d'erreur |
|---|---|---|
| 1 | `raz` | valeur de retour, pointeur |
| 2 | `second` | échelle d'un indice |
| 3 | `borne` | condition inversée |
| 4 | `diff` | ordre des arguments |
| 5 | `plafond` | signé / non signé |
| 6 | `premier` | taille de la donnée |
| 7 | `saisie` | adresse ou valeur (`lea`) |
| 8 | `appel` | ordre d'empilement |
| 9 | `moitie` | signé / non signé (décalage) |
| 10 | `reste` | quotient ou reste |
| 11 | `somme` | bornes d'une boucle |
| 12 | `compte` | aucune : explication juste |

# Exercice 1 — `raz`

**L'erreur.** Rien n'est renvoyé, et l'argument est un **pointeur** : le 0 est écrit **en mémoire, à l'adresse** reçue.

**La preuve.** `mov dword ptr [eax], 0` : les crochets désignent la case pointée par `eax`, qui contient le 1er argument. Aucune instruction ne charge 0 dans `eax` avant le `ret`.

**Le C correct.**

```c
void raz(int *p)
{
    *p = 0;
}
```

::: astuce
Piège de lecture : en sortie, `eax` contient encore `p`. Une fonction `void` ne se reconnaît pas à un registre vide, mais au fait que **l'appelant n'utilise pas** `eax` après le `call`.
:::


# Exercice 2 — `second`

**L'erreur.** C'est la case d'indice **1**, pas 4.

**La preuve.** `mov eax, dword ptr [eax+4]` : le décalage est en **octets**. Une case d'`int` fait 4 octets, donc +4 octets = 1 case.

**Le C correct.**

```c
int second(int *t)
{
    return t[1];
}
```

::: astuce
`t[4]` aurait donné `[eax+16]`.
:::


# Exercice 3 — `borne`

**L'erreur.** Les deux branches sont **inversées** : quand le saut est pris (`x <= max`), on arrive en `.L5`, qui renvoie `x`.

**La preuve.** `jle .L5`, puis en `.L5` : `mov eax, dword ptr [ebp+8]`, c'est-à-dire `x`. Le bloc qui renvoie `max` est celui qu'on **saute**.

**Le C correct.**

```c
int borne(int x, int max)
{
    if (x > max)
        return max;
    return x;
}
```

::: astuce
L'assistant a lu le saut comme la condition du `if`. Le compilateur écrit le contraire : il saute **par-dessus** le bloc quand la condition est fausse. La fonction renvoie le plus petit des deux.
:::


# Exercice 4 — `diff`

**L'erreur.** L'ordre est inversé : c'est `a - b`.

**La preuve.** `mov eax, [ebp+8]` charge le **1er** argument (`a`), puis `sub eax, [ebp+12]` lui retire le **2e** (`b`).

**Le C correct.**

```c
int diff(int a, int b)
{
    return a - b;
}
```

::: astuce
`[ebp+8]` est toujours le premier argument, `[ebp+12]` le deuxième.
:::


# Exercice 5 — `plafond`

**L'erreur.** `x` est **non signé** : il n'y a pas de valeur négative.

**La preuve.** `jbe` (*below or equal*) : comparaison **non signée**. Pour un `int`, le compilateur aurait écrit `jle`.

**Le C correct.**

```c
unsigned plafond(unsigned x)
{
    if (x > 100)
        return 100;
    return x;
}
```

::: astuce
La différence se voit à l'exécution : avec `0xFFFFFFFF`, la version de l'assistant renverrait -1, le programme renvoie 100.
:::


# Exercice 6 — `premier`

**L'erreur.** Le tableau est un tableau de **`char`**.

**La preuve.** `movzx eax, byte ptr [eax]` lit **un seul octet**. `movsx eax, al` l'étend ensuite en recopiant son signe : un `char` signé, converti en `int` pour le `return`.

**Le C correct.**

```c
int premier(char *s)
{
    return s[0];
}
```

::: astuce
Pour un tableau d'`int`, on aurait lu `dword ptr [eax]`, sans extension.
:::


# Exercice 7 — `saisie`

**L'erreur.** `lire` reçoit **l'adresse** de `n`, pas sa valeur : c'est `lire` qui remplit `n`. Il n'y a pas de bug.

**La preuve.** `lea eax, [ebp-4]` calcule l'adresse de la variable locale, **sans lire** son contenu ; c'est cette adresse qui est empilée.

**Le C correct.**

```c
int saisie(void)
{
    int n;

    lire(&n);
    return n;
}
```

::: astuce
C'est la forme de `scanf("%d", &n)`. `lea` est l'équivalent de `&`.
:::


# Exercice 8 — `appel`

**L'erreur.** Les arguments sont dans le **mauvais ordre** : c'est `g(x, 2, 7)`.

**La preuve.** Convention `cdecl` : les arguments sont empilés **de droite à gauche**. Le dernier `push`, `push dword ptr [ebp+8]`, est donc le **premier** argument.

**Le C correct.**

```c
int appel(int x)
{
    return g(x, 2, 7);
}
```

::: astuce
Le reste est juste : `add esp, 12` retire bien trois arguments, et la valeur de retour de `g`, déjà dans `eax`, est renvoyée telle quelle.
:::


# Exercice 9 — `moitie`

**L'erreur.** `x` est **non signé**.

**La preuve.** `shr` (décalage **logique**) fait entrer un 0 à gauche : il ne conserve pas le signe. Pour un `int`, ce serait `sar`.

**Le C correct.**

```c
unsigned moitie(unsigned x)
{
    return x / 2;
}
```

::: astuce
Avec un vrai `int`, `gcc` n'écrit même pas un simple `sar` : il ajoute une correction pour que -3 / 2 donne -1 et non -2. À montrer sur Compiler Explorer pour les plus curieux.
:::


# Exercice 10 — `reste`

**L'erreur.** La fonction renvoie le **reste**, pas le quotient.

**La preuve.** `mov eax, edx` juste après `div` : le reste, rangé dans `edx`, remplace le quotient dans `eax`, qui est la valeur de retour.

**Le C correct.**

```c
unsigned reste(unsigned a, unsigned b)
{
    return a % b;
}
```

::: astuce
Tout le début de l'explication est juste (non signé, rôle de `edx`) : l'erreur est sur la **dernière** instruction. C'est souvent là qu'une lecture rapide s'arrête trop tôt.
:::


# Exercice 11 — `somme`

**L'erreur.** La boucle va **jusqu'à `n` compris** : elle fait `n + 1` tours.

**La preuve.** `cmp eax, [ebp+8]` puis `jle .L24` : on reste dans la boucle tant que `i <= n`. Pour `i < n`, le compilateur aurait écrit `jl`.

**Le C correct.**

```c
int somme(int n)
{
    int s = 0;

    for (int i = 0; i <= n; i++)
        s += i;
    return s;
}
```

::: astuce
L'erreur d'un tour, la plus fréquente en lecture comme en programmation. Ici, le saut n'est **pas** inversé : il sert à rester dans la boucle.
:::


# Exercice 12 — `compte`

**Pas d'erreur.** Tout est juste : `byte ptr` et `movzx` pour lire un caractère, `test al, al` / `jne` pour le `'\0'` de fin, `cmp` avec la copie de `c` rangée en `[ebp-12]`, et le compteur `[ebp-4]` renvoyé dans `eax`.

::: astuce
C'est l'explication juste annoncée dans les règles. Le second argument est recopié dans une variable locale d'un octet (`mov byte ptr [ebp-12], al`) : c'est le `char c`, passé sur 4 octets comme tout argument, puis tronqué.
:::


# Synthèse — La liste de vérification

Ce que les étudiants devraient retrouver, et garder pour le reverse :

1. **Signé ou non signé ?** `jl` / `jg`, `sar`, `idiv`, `movsx` contre `jb` / `ja`, `shr`, `div`, `movzx`.
2. **Dans quel sens va le saut ?** Le saut d'un `if` évite le bloc : sa condition est le contraire de celle du C.
3. **Quel argument est où ?** `[ebp+8]` est le premier ; à l'appel, le dernier `push` est le premier argument.
4. **Quelle taille ?** `byte`, `word`, `dword` : le type des données.
5. **Adresse ou valeur ?** Crochets : on lit la case ; `lea` : on calcule l'adresse.
6. **Des octets ou des cases ?** Les décalages sont en octets : `+4` sur un tableau d'`int` = une case.
7. **Que contient `eax` au `ret`, et l'appelant s'en sert-il ?**
8. **Les bornes d'une boucle** : `<` ou `<=`, combien de tours ?
9. **Lire jusqu'au bout** : la dernière instruction peut tout changer.

::: astuce
À projeter en fin de séance. Les erreurs 2, 3, 5 et 8 sont celles qu'on retrouve le plus souvent dans le pseudo-code d'un décompilateur mal typé : c'est le lien à faire avec le module de rétro-ingénierie.
:::

# Historique des versions

| Version | Date | Modifications |
|---|---|---|
| 1.0 | Décembre 2026 | Première version : douze listings `gcc`, onze explications fausses et une juste, synthèse en liste de vérification. |

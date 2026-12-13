---
title: "TP 1C — Boucles et données"
sous-titre: "Corrigé"
version: "1.0"
numerotation: false
---

::: info
Corrigé **formateur**. Adresses d'`EZ.exe` (pas d'ASLR). La correction à projeter est le deck `slides/tp-01c-boucles-et-donnees.solution.md`. Réponses vérifiées par calcul : la phrase reproduit **exactement** les 256 octets attendus.
:::

# Exercice 1 — Le cinquième niveau (niveau 4) : lire

Fonction `0x401460`.

- **La copie** : `mov esi, 403000h` / `lea edi, [esp+10h]` / `mov ecx, 40h` / `rep movsd` : 64 mots de 4 octets, soit 256 octets, de `.data` (`0x403000`) vers la pile. C'est l'initialisation d'un tableau local `unsigned char data[256] = {…}`.
- **La longueur** : `cmp eax, 9` / `ja` : au moins **10** caractères.
- **L'allocation** : `malloc(0x100)`.
- **Boucle 1** (`0x4014C0`) : `mov [esi+eax], al` pour `eax` de 0 à 255 : `table[i] = i`.
- **Boucle 2** (`0x4014D0`) : `div edi` divise `i` par la longueur ; le **reste** (`edx`) sert d'indice dans la saisie : `saisie[i % longueur]`. `movsx` lit ce caractère **signé**. Puis échange de `table[i]` et `table[saisie[i % longueur]]`.
- **Trois tests** : `table[0] == 'N'` (0x4E), `table[14] == 0`, puis `memcmp(table + 0xF0, data + 0xF0, 16)` : les 16 derniers octets.

```c
int niveau4(const char *saisie)
{
    unsigned char data[256] = { /* 256 octets, copiés depuis 0x403000 */ };
    unsigned char *table;
    unsigned int i, n = strlen(saisie);

    if (n < 10 || (table = malloc(256)) == NULL)
        return 0;
    for (i = 0; i < 256; i++)
        table[i] = i;
    for (i = 0; i < 256; i++) {                 /* l'échange est intégré : la fonction d'échange n'est plus appelée */
        unsigned char *p = table + (signed char)saisie[i % n];
        unsigned char t = table[i];
        table[i] = *p;
        *p = t;
    }
    if (table[0] == 'N' && table[14] == 0 && memcmp(table + 0xF0, data + 0xF0, 16) == 0) {
        free(table);
        return 1;
    }
    free(table);
    return 0;
}
```

# Exercice 2 — Trouver la phrase

Les premiers octets de la table de départ se lisent **`Nebuchadn`**. Au tour `i`, la case `i` reçoit le contenu de la case d'indice `saisie[i % n]` ; tant que cette case n'a pas bougé, elle contient son propre indice, c'est-à-dire le **code du caractère**. Les premières cases recopient donc le début de la phrase, jusqu'à ce qu'un caractère déjà utilisé fausse la lecture (le `e` de « Nebuchadn**e**zzar »).

Réponse : **`Nebuchadnezzar`**, le vaisseau de *Matrix*. Vérifiée : elle reproduit les 256 octets attendus, pas seulement les 18 testés.

::: astuce
Le programme ne teste que 18 octets sur 256 (`table[0]`, `table[14]` et les 16 derniers) : en théorie, d'autres saisies pourraient passer. À signaler aux curieux : un contrôle partiel est un contrôle faible.
:::

# Exercice 3 — Le dernier niveau (niveau 5)

Fonction `0x401550`. Le compteur `ecx` va jusqu'à `0x11` = **17** tours. Deux variables avancent ensemble, et chacune devient la somme des deux précédentes (`lea esi, [edx+edi]`) : la **suite de Fibonacci**. Le code est optimisé et peu lisible : c'est le moment d'utiliser le débogueur.

Point d'arrêt en `0x40158F`, juste après la boucle : `esi = 0x3DB` = **987**. La saisie passe par `atoi`, puis `cmp eax, esi`. Réponse : `987`. Le programme affiche « Well done ! ».

# Si vous avez fini

**La fonction orpheline** : `0x401440`, l'échange de deux octets (`swapBuffer` dans le source). Le compilateur l'a **intégrée** dans le niveau 4 (*inlining*) ; il a gardé un exemplaire autonome, car elle n'était pas déclarée `static`, mais plus personne ne l'appelle. En reverse, une fonction sans référence croisée n'est pas forcément inutile dans le source : elle est inutile dans le binaire.

**Retrouver la phrase par programme** : rejouer les échanges à l'envers n'est pas direct, car l'indice dépend de la saisie inconnue. On peut chercher caractère par caractère, en sachant que la case `i` dépend surtout de `saisie[i]` pour les premières positions ; ou tester des candidats et comparer les 256 octets. Exercice ouvert.

# Historique des versions

| Version | Date | Modifications |
|---|---|---|
| 1.0 | Décembre 2026 | Première version. |

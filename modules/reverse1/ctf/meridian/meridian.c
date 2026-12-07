/*
 * Meridian : prendre le controle, a distance, du centre de securite d'un casino.
 * Six etapes ("verrous"), de la plus simple a la plus retorse. Le programme n'annonce jamais leur nombre.
 *
 * Ce fichier ne contient AUCUNE reponse : les textes, les constantes et les tables viennent de secrets.h,
 * ecrit par ../generer.py a partir du fichier de configuration de l'annee (ctf-AAAA.toml).
 * Ne pas compiler a la main : python modules/reverse1/ctf/generer.py modules/reverse1/ctf/ctf-2026.toml
 *
 * Chaque verrou fait travailler un geste de la methode :
 *   0  une chaine en clair                    chaines, references croisees
 *   1  un entier compare apres atoi           lire une constante
 *   2  un xor a inverser, saisie hexadecimale calcul sur une constante
 *   3  srand / rand                           la valeur n'existe qu'a l'execution : debogueur
 *   4  une table permutee par la saisie       comprendre une boucle, lire des donnees
 *   5  une suite connue                       reconnaitre un algorithme
 * Chaque verrou ouvert affiche son drapeau (une empreinte SHA-256, calculee par le generateur). Il est
 * range chiffre dans le programme et dechiffre avec la reponse : forcer un saut affiche un drapeau faux.
 */

#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "secrets.h"

#define TAILLE_SAISIE 30
#define NB_VERROUS 6

static int verrou0(const char *saisie)
{
    const char *attendu = V0_ATTENDU;

    if (strlen(attendu) == strlen(saisie))
        if (strncmp(saisie, attendu, strlen(attendu)) == 0)
            return 1;

    return 0;
}

static int verrou1(const char *saisie)
{
    unsigned int attendu = V1_ATTENDU;
    unsigned int valeur = 0;

    if (strlen(saisie) > 1) {
        valeur = atoi(saisie);
        if (valeur == attendu)
            return 1;
    }

    return 0;
}

static int verrou2(const char *saisie)
{
    unsigned int attendu = V2_MASQUE;
    unsigned int valeur = 0;

    if (strlen(saisie) > 1) {
        valeur = strtoul(saisie, NULL, 16);
        valeur = valeur ^ V2_CLE;
        if (valeur == attendu)
            return 1;
    }

    return 0;
}

static int verrou3(const char *saisie)
{
    unsigned int code = 0;
    unsigned int valeur = 0;

    if (strlen(saisie) > 1) {
        valeur = atoi(saisie);
        srand(V3_GRAINE);
        code = rand();

        if (valeur == code)
            return 1;
    }

    return 0;
}

static void echange(unsigned char *table, unsigned int a, unsigned int b)
{
    unsigned char tmp;

    tmp = table[b];
    table[b] = table[a];
    table[a] = tmp;
}

static int verrou4(const char *saisie)
{
    unsigned char *table = 0;
    unsigned int i = 0;
    unsigned int longueur = 0;
    unsigned char attendu[256] = V4_TABLE;

    longueur = strlen(saisie);
    if (longueur >= 10) {
        table = (unsigned char *)malloc(0x100);
        if (table) {
            for (i = 0; i < 0x100; i++)
                table[i] = i;
            for (i = 0; i < 0x100; i++)
                echange(table, (unsigned char)saisie[i % longueur], i);
            if (table[0] == attendu[0])
                if (table[0xe] == attendu[0xe])
                    if (memcmp(table, attendu, 0x100) == 0) {
                        free(table);
                        return 1;
                    }
            free(table);
        }
    }

    return 0;
}

static int verrou5(const char *saisie)
{
    unsigned int i = 0, courant = 0, precedent = 0, tmp = 0, valeur = 0;

    if (strlen(saisie) > 1) {
        for (i = 0; i < V5_RANG; i++) {
            if (i == 0)
                precedent = 0;
            else if (i == 1)
                courant = 1;
            else {
                tmp = courant;
                courant += precedent;
                precedent = tmp;
            }
        }

        valeur = atoi(saisie);
        if (valeur == courant)
            return 1;
    }

    return 0;
}

/* Resume une chaine en un entier : sert de graine pour dechiffrer le drapeau des verrous a reponse textuelle. */
static unsigned int empreinte(const char *texte)
{
    unsigned int h = 0;

    while (*texte)
        h = h * 31u + (unsigned char)*texte++;

    return h;
}

/* Le drapeau de chaque verrou est chiffre par un xor avec un flux derive de la bonne reponse. */
static void drapeau(unsigned int numero, unsigned int graine)
{
    static const unsigned char chiffres[NB_VERROUS][TAILLE_DRAPEAU] = DRAPEAUX;
    unsigned int i = 0;

    printf("%s", ETIQUETTE_DRAPEAU);
    for (i = 0; i < TAILLE_DRAPEAU; i++) {
        graine = graine * 1103515245u + 12345u;
        putchar(chiffres[numero][i] ^ ((graine >> 16) & 0xFF));
    }
    printf("\n\n");
}

int main(int argc, char **argv)
{
    static const char *invites[NB_VERROUS] = INVITES;
    static const char *succes[NB_VERROUS] = SUCCES;
    char saisie[TAILLE_SAISIE];
    unsigned int graine = 0;
    unsigned int i = 0;
    int ouvert = 1;

    printf("%s", INTRODUCTION);

    for (i = 0; i < NB_VERROUS; i++) {
        memset(saisie, 0, TAILLE_SAISIE);
        printf("%s", invites[i]);
        fflush(stdout);
        if (fgets(saisie, TAILLE_SAISIE, stdin) == NULL)
            return 1;
        saisie[strcspn(saisie, "\r\n")] = '\0';

        switch (i) {
        case 0: ouvert = verrou0(saisie); graine = empreinte(saisie); break;
        case 1: ouvert = verrou1(saisie); graine = atoi(saisie); break;
        case 2: ouvert = verrou2(saisie); graine = strtoul(saisie, NULL, 16); break;
        case 3: ouvert = verrou3(saisie); graine = atoi(saisie); break;
        case 4: ouvert = verrou4(saisie); graine = empreinte(saisie); break;
        default: ouvert = verrou5(saisie); graine = atoi(saisie); break;
        }

        if (!ouvert) {
            printf("%s", ECHEC);
            getchar();
            return 1;
        }
        printf("%s", succes[i]);
        drapeau(i, graine);
    }

    printf("%s", VICTOIRE);
    getchar();
    return 0;
}

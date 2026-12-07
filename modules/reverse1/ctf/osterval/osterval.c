/*
 * Osterval : l'outil de maintenance du fabricant des coffres. Il attend un compte de technicien et sa
 * licence, et verifie des contraintes l'une apres l'autre. Chaque contrainte satisfaite affiche une
 * empreinte (un palier) ; a la premiere qui echoue, il refuse sans dire pourquoi.
 *
 * Ce fichier ne contient AUCUNE reponse : constantes et textes viennent de secrets.h, ecrit par
 * ../generer.py a partir du fichier de configuration de l'annee.
 *
 * Les contraintes, dans l'ordre :
 *   1  la forme du compte (prefixe, tiret, chiffres) et de la licence (longueur, hexadecimal)
 *   2  la licence, decodee puis demelee par plusieurs xor (qui n'en font qu'un), commence par une valeur magique
 *   3  ses 20 premiers octets sont le SHA-1 du compte
 *      => le SHA-1 du compte doit donc commencer par la valeur magique : contrainte ecrite nulle part,
 *         qu'un seul compte satisfait (le generateur le garantit). Il se trouve par force brute.
 *   4  son dernier octet est une somme de controle du compte
 */

#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "secrets.h"

#define TAILLE_COMPTE 9             /* LL-NNNNNN */
#define TAILLE_CONDENSE 20
#define TAILLE_LICENCE (TAILLE_CONDENSE + 1)
#define NB_PALIERS 4

static const unsigned char CLES[] = O_CLES;

static int forme_compte(const char *compte)
{
    unsigned int i = 0;

    if (strlen(compte) != TAILLE_COMPTE)
        return 0;
    if (compte[0] != O_PREFIXE_0 || compte[1] != O_PREFIXE_1 || compte[2] != '-')
        return 0;
    for (i = 3; i < TAILLE_COMPTE; i++)
        if (compte[i] < '0' || compte[i] > '9')
            return 0;

    return 1;
}

static int chiffre_hexa(char c)
{
    if ('0' <= c && c <= '9') return c - '0';
    if ('a' <= c && c <= 'f') return 10 + c - 'a';
    if ('A' <= c && c <= 'F') return 10 + c - 'A';

    return -1;
}

static int forme_licence(const char *licence)
{
    unsigned int i = 0;

    if (strlen(licence) != 2 * TAILLE_LICENCE)
        return 0;
    for (i = 0; i < 2 * TAILLE_LICENCE; i++)
        if (chiffre_hexa(licence[i]) < 0)
            return 0;

    return 1;
}

static void decoder(const char *hexa, unsigned char *sortie)
{
    unsigned int i = 0;

    for (i = 0; i < 2 * TAILLE_LICENCE; i += 2)
        sortie[i / 2] = (unsigned char)((chiffre_hexa(hexa[i]) << 4) | chiffre_hexa(hexa[i + 1]));
}

static void demeler(unsigned char *tampon, unsigned int longueur, unsigned char cle)
{
    unsigned int i = 0;

    for (i = 0; i < longueur; i++)
        tampon[i] = tampon[i] ^ cle;
}

static unsigned int rotation(unsigned int valeur, unsigned int bits)
{
    return (valeur << bits) | (valeur >> (32 - bits));
}

/* SHA-1 d'un message court (un seul bloc : 55 octets au plus). */
static void condenser(const unsigned char *message, unsigned int longueur, unsigned char *sortie)
{
    unsigned char bloc[64];
    unsigned int w[80];
    unsigned int h0 = 0x67452301, h1 = 0xEFCDAB89, h2 = 0x98BADCFE, h3 = 0x10325476, h4 = 0xC3D2E1F0;
    unsigned int a, b, c, d, e, f, k, tmp, i;

    memset(bloc, 0, sizeof(bloc));
    memcpy(bloc, message, longueur);
    bloc[longueur] = 0x80;
    bloc[62] = (unsigned char)((longueur * 8) >> 8);
    bloc[63] = (unsigned char)(longueur * 8);

    for (i = 0; i < 16; i++)
        w[i] = ((unsigned int)bloc[4 * i] << 24) | ((unsigned int)bloc[4 * i + 1] << 16)
             | ((unsigned int)bloc[4 * i + 2] << 8) | bloc[4 * i + 3];
    for (i = 16; i < 80; i++)
        w[i] = rotation(w[i - 3] ^ w[i - 8] ^ w[i - 14] ^ w[i - 16], 1);

    a = h0; b = h1; c = h2; d = h3; e = h4;
    for (i = 0; i < 80; i++) {
        if (i < 20)      { f = (b & c) | (~b & d);          k = 0x5A827999; }
        else if (i < 40) { f = b ^ c ^ d;                   k = 0x6ED9EBA1; }
        else if (i < 60) { f = (b & c) | (b & d) | (c & d); k = 0x8F1BBCDC; }
        else             { f = b ^ c ^ d;                   k = 0xCA62C1D6; }
        tmp = rotation(a, 5) + f + e + k + w[i];
        e = d; d = c; c = rotation(b, 30); b = a; a = tmp;
    }
    h0 += a; h1 += b; h2 += c; h3 += d; h4 += e;

    for (i = 0; i < 4; i++) {
        sortie[i]      = (unsigned char)(h0 >> (24 - 8 * i));
        sortie[4 + i]  = (unsigned char)(h1 >> (24 - 8 * i));
        sortie[8 + i]  = (unsigned char)(h2 >> (24 - 8 * i));
        sortie[12 + i] = (unsigned char)(h3 >> (24 - 8 * i));
        sortie[16 + i] = (unsigned char)(h4 >> (24 - 8 * i));
    }
}

static unsigned int somme(const unsigned char *tampon, unsigned int longueur)
{
    unsigned int i = 0, total = 0;

    for (i = 0; i < longueur; i++)
        total += tampon[i];

    return total;
}

/* L'empreinte de chaque palier est rangee chiffree, et dechiffree avec ce que la contrainte vient de valider. */
static void palier(unsigned int numero, unsigned int graine)
{
    static const unsigned char chiffres[NB_PALIERS][TAILLE_EMPREINTE] = O_EMPREINTES;
    static const char *messages[NB_PALIERS] = O_MESSAGES;
    unsigned int i = 0;

    printf("%s", messages[numero]);
    printf("%s", O_ETIQUETTE);
    for (i = 0; i < TAILLE_EMPREINTE; i++) {
        graine = graine * 1103515245u + 12345u;
        putchar(chiffres[numero][i] ^ ((graine >> 16) & 0xFF));
    }
    printf("\n\n");
}

int main(int argc, char **argv)
{
    const char *compte = NULL;
    unsigned char licence[TAILLE_LICENCE];
    unsigned char condense[TAILLE_CONDENSE];
    unsigned int magie = 0, controle = 0, i = 0;

    if (argc != 3) {
        printf("%s", O_USAGE);
        return 1;
    }
    compte = argv[1];

    if (!forme_compte(compte) || !forme_licence(argv[2]))
        goto refus;
    palier(0, ((unsigned int)compte[0] << 16) | ((unsigned int)compte[1] << 8) | (unsigned int)compte[2]);

    decoder(argv[2], licence);
    for (i = 0; i < sizeof(CLES); i++)
        demeler(licence, TAILLE_LICENCE, CLES[i]);

    magie = ((unsigned int)licence[0] << 16) | ((unsigned int)licence[1] << 8) | licence[2];
    if (magie != O_MAGIE)
        goto refus;
    palier(1, magie);

    condenser((const unsigned char *)compte, TAILLE_COMPTE, condense);
    if (memcmp(condense, licence, TAILLE_CONDENSE) != 0)
        goto refus;
    palier(2, ((unsigned int)condense[3] << 24) | ((unsigned int)condense[4] << 16)
            | ((unsigned int)condense[5] << 8) | condense[6]);

    controle = somme((const unsigned char *)compte, TAILLE_COMPTE) + O_DECALAGE;
    if (licence[TAILLE_CONDENSE] != (controle & 0xFF))
        goto refus;
    palier(3, controle ^ ((unsigned int)condense[19] << 24));

    printf("%s", O_VALIDE);
    return 0;

refus:
    printf("%s", O_REFUS);
    return 1;
}

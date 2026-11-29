---
title: "Cadre pédagogique"
sous-titre: "À lire avant le premier TP"
---

::: objectifs
- Administrer des serveurs Linux comme en production : installer, sécuriser, observer, dépanner.
- Comprendre tout ce que vous exécutez, que la commande vienne de vous, d'une documentation ou d'une IA.
:::

# Déroulement des modules

Chaque module dure 4 jours : 2 avant Noël, 2 après. Le **jour 4** a lieu en salle informatique : révision le matin, puis épreuve.

- **Vos VM sont votre production.** Vous les installez, les configurez et les sauvegardez vous-même. Comme en entreprise, personne ne le fera à votre place, et une erreur se répare.
- **Chaque TP** comporte un tronc commun, obligatoire, et une partie « pour aller plus loin », facultative.
- **Les jalons** sont des étapes vérifiables de votre infrastructure, par exemple « connexion SSH par clé, mot de passe refusé ». Ils se valident avec le formateur.
- **Bloqué ?** Demandez de l'aide tôt : n'attendez pas la fin de la séance.
- **Conseil : tenez un journal de bord** : les commandes passées, vos réponses aux questions, ce que l'IA vous a proposé. C'est aussi votre meilleure fiche de révision.
- **Coupure de Noël** : avant de partir, atteignez le jalon demandé, faites un snapshot de vos VM et exportez-les (`.ova`) sur un support externe. Un TP est à faire à la maison pendant les vacances.

::: a-completer
Contenu et modalités du TP à la maison pendant la coupure de Noël.
:::

# L'IA pendant les TP

Les assistants IA font partie des outils d'un administrateur. Ils sont **autorisés en TP**, avec quatre règles.

1. **Essayer d'abord par vous-même** : chercher, lire le `man`, vous tromper. L'IA ensuite.
2. **Comprendre avant d'exécuter.** Ne lancez jamais en root une commande que vous ne savez pas expliquer. En production, c'est vous qui répondez de ce qui tourne.
3. **Ne jamais donner la main à un agent** sur vos VM. Un agent IA avec un accès SSH fera le TP à votre place : le jalon sera atteint, mais vous n'aurez rien appris.
4. **Ne rien confier de sensible** : ni mot de passe, ni clé privée, ni fichier de configuration, ni journal réel. En entreprise, c'est une fuite de données.

Commencez vos conversations par :

```text
Je suis étudiant en Bachelor cybersécurité et j'apprends l'administration
système Linux. Ne me donne pas la réponse : guide-moi vers la solution,
avec des questions et des indices.
```

Puis : « **Je bloque sur…** » (ce que vous voulez faire, ce que vous avez essayé, le message d'erreur), « **Explique-moi…** » (une commande, une option, un concept) ou « **Recherche…** » (la documentation officielle, les bonnes pratiques).

::: attention
On a le temps d'apprendre et de comprendre : **ce n'est pas une course**. Une IA peut faire tout le TP à votre place ; elle ne passera pas l'épreuve pour vous.
:::

# Évaluation

Chaque module est évalué séparément, le jour 4, en salle informatique, **individuellement et sans IA**. Chacun part de VM fournies, identiques pour tous :

- **construction** d'une infrastructure selon un cahier des charges ;
- **écrit sur papier** : questions sur votre propre infrastructure, et questions de compréhension.

La note de chaque module combine les jalons validés pendant les TP et l'épreuve. En cas d'écart important entre votre infrastructure et votre écrit, vous pourrez être reçu individuellement pour un court échange. Toute fraude relève du règlement de l'école.

::: a-completer
Pondération (jalons / épreuve), format exact de l'épreuve, documentation autorisée (pages `man`, `--help`).
:::

# Pour aller plus loin

## Livre

- Philippe Banquet, Sébastien Rohaut, *Linux : maîtrisez l'administration du système*, Éditions ENI, 7e édition, 2024.

## Documentation

| Ressource | Pour quoi |
|---|---|
| [doc.ubuntu-fr.org](https://doc.ubuntu-fr.org/) | la documentation communautaire d'Ubuntu, en français |
| [documentation.ubuntu.com/server](https://documentation.ubuntu.com/server/) | la documentation officielle d'Ubuntu Server |
| [debian-handbook.info](https://debian-handbook.info/) | le *Cahier de l'administrateur Debian*, libre et traduit en français |
| [wiki.archlinux.org](https://wiki.archlinux.org/) | le wiki d'Arch Linux : très complet, utile quelle que soit la distribution |
| [man7.org/linux/man-pages](https://man7.org/linux/man-pages/) | les pages `man` en ligne |
| [xubuntu.fr](https://xubuntu.fr/) | la communauté francophone de Xubuntu |

## Comprendre, s'entraîner, se tenir à jour

| Ressource | Pour quoi |
|---|---|
| [explainshell.com](https://explainshell.com/) | décortiquer une ligne de commande, option par option |
| [OverTheWire : Bandit](https://overthewire.org/wargames/bandit/) | s'entraîner au shell sous forme de défis, dans l'esprit d'un CTF |
| ANSSI, *Recommandations de sécurité relatives à un système GNU/Linux* ([cyber.gouv.fr](https://cyber.gouv.fr/)) | le guide de référence pour durcir un serveur |
| [CERT-FR](https://www.cert.ssi.gouv.fr/) | les alertes et avis de sécurité : la veille |
| [docs.netgate.com/pfsense](https://docs.netgate.com/pfsense/en/latest/) · [wiki.nftables.org](https://wiki.nftables.org/) | la documentation des pare-feu du module |

## Vidéos

- Chaînes francophones : **Xavki** (Linux, DevOps, Ansible), **Adrien Linuxtricks** (administration Linux), **Cocadmin** (serveurs et sécurisation).
- En anglais : **Learn Linux TV**, **NetworkChuck**.

Vérifiez toujours la date d'un tutoriel : préférez ceux qui portent sur une version récente (Ubuntu 24.04 ou 26.04).

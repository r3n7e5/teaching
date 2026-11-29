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

- Philippe Banquet, *Linux : administration système et exploitation des services réseau*, Éditions ENI.

## Documentation

| Ressource | Pour quoi |
|---|---|
| [doc.ubuntu-fr.org](https://doc.ubuntu-fr.org/) | la documentation communautaire d'Ubuntu, en français |
| [documentation.ubuntu.com/server](https://documentation.ubuntu.com/server/) | la documentation officielle d'Ubuntu Server |
| [httpd.apache.org/docs](https://httpd.apache.org/docs/) · [nginx.org/en/docs](https://nginx.org/en/docs/) | les serveurs web du module |
| [mariadb.com/kb](https://mariadb.com/kb/) | la base de connaissances de MariaDB |
| [docs.docker.com](https://docs.docker.com/) | Docker et docker compose |
| [bind9.readthedocs.io](https://bind9.readthedocs.io/) | le serveur DNS BIND 9 |
| [elastic.co/guide](https://www.elastic.co/guide/) | Elasticsearch et Kibana |

## Sécuriser, se tenir à jour

| Ressource | Pour quoi |
|---|---|
| [ssl-config.mozilla.org](https://ssl-config.mozilla.org/) | générer une configuration TLS correcte pour Apache ou Nginx |
| ANSSI, recommandations TLS et GNU/Linux ([cyber.gouv.fr](https://cyber.gouv.fr/)) | les guides de référence pour durcir un service |
| [CERT-FR](https://www.cert.ssi.gouv.fr/) | les alertes et avis de sécurité : la veille |
| [explainshell.com](https://explainshell.com/) | décortiquer une ligne de commande, option par option |

## Vidéos

- Chaînes francophones : **Xavki** (Docker, docker compose, ELK, Ansible), **Adrien Linuxtricks** (administration Linux), **Cocadmin** (serveurs et sécurisation).
- En anglais : **Learn Linux TV**, **TechWorld with Nana** (Docker, DevOps).

Vérifiez toujours la date d'un tutoriel : préférez ceux qui portent sur une version récente (Ubuntu 24.04 ou 26.04).

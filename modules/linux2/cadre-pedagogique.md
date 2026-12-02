---
title: "Cadre pédagogique"
sous-titre: "À lire avant le premier TP"
---

::: objectifs
- Administrer des serveurs Linux comme en production : installer, sécuriser, observer, dépanner.
- Comprendre tout ce que vous exécutez, que la commande vienne de vous, d'une documentation ou d'une IA.
:::

# Déroulement des modules

Chaque module dure 4 jours : 2 avant Noël, 2 après. Dans ce module, le **jour 4** est entièrement consacré à l'épreuve, en salle informatique.

- **Vos VM sont votre production.** Vous les installez, les configurez et les sauvegardez vous-même. Comme en entreprise, personne ne le fera à votre place, et une erreur se répare.
- **Un TP par jour**, découpé en phases. Chaque TP comporte un tronc commun, obligatoire, et une partie « pour aller plus loin », facultative, qui propose notamment d'automatiser la phase avec Ansible.
- **Les jalons** sont des étapes vérifiables de votre infrastructure, par exemple « connexion SSH par clé, mot de passe refusé ». Ils se valident avec le formateur.
- **Bloqué ?** Demandez de l'aide tôt : n'attendez pas la fin de la séance.
- **Conseil : tenez un journal de bord** : les commandes passées, vos réponses aux questions, ce que l'IA vous a proposé. C'est aussi votre meilleure fiche de révision.
- **Coupure de Noël** : avant de partir, atteignez le jalon demandé, faites un snapshot de vos VM et exportez-les (`.ova`) sur un support externe. Pas de TP à la maison pour ce module.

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

L'épreuve a lieu le jour 4, en salle informatique, **sans IA**. Chaque groupe part de VM fournies, identiques pour tous :

- **construction en groupe** (3 ou 4) d'une infrastructure selon un cahier des charges : chacun est responsable de services attribués à l'avance, et toute la configuration passe par un dépôt git de playbooks Ansible, où chacun commite sous son nom ;
- **incident individuel** : redéployer l'infrastructure du groupe sur vos propres VM, puis réparer une panne ;
- **écrit individuel sur papier** : questions sur vos services, sur ceux de vos coéquipiers, et questions de compréhension.

La note combine les jalons validés pendant les TP et l'épreuve. Travailler en équipe ne dispense pas de comprendre ce que les autres ont fait : l'incident et l'écrit le vérifient. En cas d'écart important entre votre part du travail et votre écrit, vous pourrez être reçu individuellement pour un court échange. Toute fraude relève du règlement de l'école.

La pondération, le format exact de l'épreuve et la documentation autorisée vous seront précisés avant la coupure de Noël.

# Pour aller plus loin

## Livre

- Philippe Banquet, *Linux : administration système et exploitation des services réseau*, Éditions ENI.

## Documentation

| Ressource | Pour quoi |
|---|---|
| [doc.ubuntu-fr.org](https://doc.ubuntu-fr.org/) | la documentation communautaire d'Ubuntu, en français |
| [documentation.ubuntu.com/server](https://documentation.ubuntu.com/server/) | la documentation officielle d'Ubuntu Server |
| [httpd.apache.org/docs](https://httpd.apache.org/docs/2.4/fr/) · [nginx.org/en/docs](https://nginx.org/en/docs/) | les serveurs web du module |
| [mariadb.com/kb](https://mariadb.com/kb/) | la base de connaissances de MariaDB |
| [bind9.readthedocs.io](https://bind9.readthedocs.io/) | le serveur DNS BIND 9 |
| [postfix.org/documentation.html](https://www.postfix.org/documentation.html) | le serveur de mail Postfix |
| [docs.docker.com](https://docs.docker.com/) | Docker et docker compose |
| [docs.ansible.com](https://docs.ansible.com/) | Ansible ; hors ligne : `ansible-doc <module>` |
| [elastic.co/guide](https://www.elastic.co/guide/) | Elasticsearch et Kibana (TP bonus) |

## Sécuriser, se tenir à jour

| Ressource | Pour quoi |
|---|---|
| [ssl-config.mozilla.org](https://ssl-config.mozilla.org/) | générer une configuration TLS correcte pour Apache ou Nginx |
| ANSSI, recommandations TLS et GNU/Linux ([cyber.gouv.fr](https://cyber.gouv.fr/)) | les guides de référence pour durcir un service |
| [CERT-FR](https://www.cert.ssi.gouv.fr/) | les alertes et avis de sécurité : la veille |
| [mxtoolbox.com](https://mxtoolbox.com/) · [learndmarc.com](https://www.learndmarc.com/) | vérifier et comprendre SPF, DKIM, DMARC |
| [explainshell.com](https://explainshell.com/) | décortiquer une ligne de commande, option par option |

## Vidéos

- Chaînes francophones : **Xavki** (Docker, docker compose, ELK, Ansible), **Adrien Linuxtricks** (administration Linux), **Cocadmin** (serveurs et sécurisation).
- En anglais : **Learn Linux TV**, **TechWorld with Nana** (Docker, DevOps).

Vérifiez toujours la date d'un tutoriel : préférez ceux qui portent sur une version récente (Ubuntu 24.04 ou 26.04).

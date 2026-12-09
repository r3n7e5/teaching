# CLAUDE.md

Dépôt des supports pédagogiques : slides de cours, supports écrits, TP/TD, corrigés et évaluations.
Tout le contenu est rédigé **en français**.

## Migration en cours

Le matériel historique est au format Office (`.pptx`, `.docx`) et se trouve dans les dossiers `_old/` de chaque module. Il est progressivement converti vers :

| Type de contenu | Ancien format | Nouveau format | Rendu final |
|---|---|---|---|
| Slides de cours | `.pptx` | Markdown **Marp** | PDF (+ HTML si besoin) |
| Supports écrits, TP/TD, corrigés, évaluations | `.docx` | Markdown (Pandoc) | PDF |

Règles pour `_old/` :
- **Lecture seule** : ne jamais modifier, renommer ni supprimer ces fichiers. Ils servent de source pour la migration.
- Pour lire un `.docx` : `pandoc "fichier.docx" -t gfm --extract-media=<dossier-assets>`.
- Pour lire un `.pptx` : utiliser python-pptx (ou le skill pptx) pour extraire texte et notes.
- La conversion n'est pas un copier-coller : reformuler en Markdown propre, corriger les fautes évidentes (ex. le dossier `evalutions/`), et signaler à l'utilisateur ce qui semble obsolète plutôt que de le réécrire silencieusement.

## Organisation

```
modules/
  <module>/              # ex. linux1, linux2, reverse1
    module.yaml          # école/client, logo, année : métadonnées communes des documents
    README.md            # présentation du module : objectifs, prérequis, plan des séances
    slides/              # NN-sujet.md (Marp)
    supports/            # NN-sujet.md (support de cours écrit)
    tp/                  # tp-NN-sujet.md  +  tp-NN-sujet.solution.md
    evaluations/         # eval-<A|B>-partN.md  +  .solution.md
    assets/              # images, schémas, fichiers fournis aux étudiants
    vm/                  # préparation des images VM fournies (scripts formateur, ex. prepare-srv.sh)
    _old/                # archive Office (ne pas toucher)
  commun/                # documents partagés entre modules (ex. memo-virtualbox.md, en-tête YAML complet car pas de module.yaml)
logo/                    # logos ELIDEN officiels + logos des écoles/clients — sources, ne pas modifier
scripts/_build/          # rendu : build.py (PDF), slides.py + marp-eliden.css (slides), template, style, polices, logos
dist/                    # HTML/PDF générés (non versionnés, .gitignore)
```

Conventions :
- Noms de fichiers en minuscules, sans espaces ni accents, numérotés sur deux chiffres (`01-`, `02-`…) pour garder l'ordre.
- Les corrigés sont dans des fichiers séparés suffixés `.solution.md` — jamais dans le sujet — pour pouvoir distribuer le sujet seul.
- Correction **étudiant** (facultative) : `.correction.md`, l'essentiel et la démarche, **sans** les réponses propres à l'image (comptes, fichiers, adresses, dates de l'enquête), car le matériel circule d'une promotion à l'autre. Distribuée avec `archive.py --corrections`.
- Fiche mémo remise **avec** un TP (facultative) : `tp-NN-sujet.memo.md`, jointe à ce TP par `archive.py`. À rattacher au TP suivant si elle contient des réponses du précédent.
- Images dans `assets/` du module, référencées en chemin relatif (`../assets/xxx.png`).
- Fichiers **fournis aux étudiants** avec un TP (configuration à reprendre, journaux…) : `assets/tp-NN/` ; `archive.py` les embarque dans `tp/fichiers/tp-NN/`. Jamais de solution dans ce dossier.
- Une séance = idéalement un fichier slides + un support + un TP portant le même numéro.

## Slides (Marp)

Thème **`scripts/_build/marp-eliden.css`** (même charte que les PDF), rendu par **`scripts/_build/slides.py`** — ne pas appeler Marp directement : le script embarque polices et logos et injecte le pied de page « ELIDEN · client · année » et le logo client lus dans `module.yaml`.

```bash
python scripts/_build/slides.py modules/linux1/slides/01-introduction.md          # PDF
python scripts/_build/slides.py modules/linux1/slides/01-introduction.md --html   # HTML (présentation, notes orateur)
python scripts/_build/slides.py modules/linux1/slides/*.md --pptx                 # PowerPoint (images)
python scripts/_build/slides.py modules/linux1/slides/01-introduction.md --etudiant # version à distribuer
```

En-tête type :

```markdown
---
marp: true
theme: eliden
paginate: true
title: "Linux — Administration avancée : introduction"
lang: fr-FR
---
```

Classes de diapo (`<!-- _class: … -->`) :
- `titre` : couverture (`### Sur-titre`, `# Titre`, paragraphe auteur) ; ajouter `<!-- _paginate: skip -->`.
- `chapitre` : intercalaire (`### 01` puis `# Titre`).
- `frise` : liste chronologique `- **1991** texte`. Garder des dates courtes (année seule, le reste dans le texte).
- `image` : image seule en grand, légende/crédit en paragraphe dessous.
- `sombre` : contenu sur fond bleu nuit.

Conventions :
- Titre de diapo en `##`, rédigé comme une **commande shell** (`## less Unix`, `## man vim`) : le thème ajoute l'invite `$`. Les commandes doivent rester syntaxiquement justes (`find . -name usages`, pas `find --name`). Cette convention vaut pour les modules Linux ; un module sans rapport avec le shell (ex. `asm_x86`) garde des titres classiques et remplace l'invite par un `<style>` en tête du deck (`h2::before { content: "; "; }`, le commentaire de l'assembleur).
- Diapo réservée au formateur (présentation perso, solution…) : y mettre `<!-- formateur -->` ; `--etudiant` produit `<deck>.etudiant.pdf` sans ces diapos.
- Correction d'un TP à projeter : deck séparé `slides/tp-NN-sujet.solution.md` (même nom que le sujet). Le suffixe `.solution` l'exclut de l'archive étudiant ; `archive.py --formateur` l'ajoute dans `tp/corriges/` (PDF et HTML).
- Blocs du thème : `<div class="topo">` (schéma de zones : `z internet|lan|fw|dmz|admin`), `<div class="cartes">` (4 cartes), `<div class="punch">` (message fort, avec `_class: sombre`).
- HTML autorisé : `<div class="colonnes">` (ou `colonnes d-1-2`), `<div class="pile">` (couches empilées avec flèches), `<div class="attention|astuce|encadre">`. Laisser une ligne vide entre les balises et le Markdown qu'elles contiennent.
- Une idée par diapo, peu de texte : le détail va dans le support écrit. Code ≈ 15 lignes max.
- Notes orateur en commentaires `<!-- … -->` ; y signaler les points `À VÉRIFIER` plutôt que d'affirmer un fait douteux.
- Images du module dans `../assets/`, avec la source et la licence en légende.

## Supports, TP/TD et évaluations (Markdown → PDF)

Chaîne de rendu de référence : **`scripts/_build/`**, à la charte ELIDEN. Toujours l'utiliser (pas de XeLaTeX ni de `pandoc -o x.pdf` direct).

```bash
python scripts/_build/build.py modules/linux1/tp/tp-01-shell.md            # un fichier → HTML + PDF
python scripts/_build/build.py modules/linux1/tp/*.md                      # plusieurs à la suite
python scripts/_build/build.py modules/linux1/supports/cours               # dossier metadata.yaml + NN-*.md
```

Options : `--html` (relecture rapide sans PDF), `--docx`, `--final` (échoue s'il reste des encadrés `::: a-completer`). Sortie dans `dist/` en reproduisant l'arborescence (`dist/modules/linux1/tp/tp-01-shell.pdf`).

Fonctionnement : Pandoc → HTML autonome (`template.html`, `style.css`, polices embarquées) → impression PDF A4 par Chrome/Edge headless. Le filtre `typographie.lua` applique la typographie française (insécables devant `; : ! ?`, guillemets « ») : écrire le Markdown normalement, sans insécables à la main.

**Deux formes de document :**
- **Fichier seul** (TP, TD, évaluation, corrigé) : en-tête YAML dans le fichier, mise en page `compact` par défaut (bandeau en tête de page 1, pas de sommaire).
- **Dossier** (support de cours long) : `metadata.yaml` + chapitres `NN-*.md` (`00-*.md` = avant-propos non numéroté), couverture pleine page et sommaire par défaut.

**Métadonnées.** Chaque module a un `module.yaml` (école/client, logo, année) lu automatiquement ; l'en-tête du document l'emporte. Le pied de page affiche : titre · client · année · n° de page.

```yaml
# modules/<module>/module.yaml
module: "Linux 1"
client: "ESIEA"                            # école ou client : couverture + pied de page
client-logo: "logo/Logo_ESIEA_2020.png"    # chemin depuis la racine du dépôt ; logos clients dans logo/
client-logo-sans-cadre: true               # logo déjà sur aplat ; sinon il est posé sur un cartouche blanc
annee: "2026-2027"
lang: fr-FR
```

```yaml
# en-tête d'un TP
---
title: "TP 1 — Installation d'un serveur"
sous-titre: "Travaux pratiques"     # badge : Travaux pratiques / Support de cours / Évaluation / Corrigé
# classe: cours                     # couverture pleine page au lieu du bandeau compact
# sommaire: true  |  numerotation: false  |  auteur: "…"  |  date: "…"  |  fichier: "nom-du-pdf"
---
```

**Blocs disponibles** (divs Pandoc `::: nom … :::`) — `scripts/_build/exemple/exemple-tp.md` les montre tous ; le régénérer après toute modification du style :
- `objectifs`, `prerequis`, `info`, `astuce`, `attention`, `solution` (encadrés titrés) ; `encadre` (neutre) ; ajouter `.long` pour autoriser la coupure de page.
- `{.reponse lignes=N}` (N = 1, 2, 3, 4, 6, 8, 12) : zone de réponse manuscrite ; le paragraphe juste avant passe en gras (la question).
- `::: grille` autour d'un tableau : tableau à remplir à la main (cases hautes et bordées).
- `[3 pts]{.points}` / `[20 min]{.points}` : pastille de barème ou de durée, dans un titre.
- ```` ```{.console} ```` : sortie de commande sur fond sombre ; ```` ```bash ```` etc. pour le code coloré.
- `# Titre {.saut-page}` : la section commence sur une nouvelle page (annexe d'indices…).
- `colonnes`, `bloc` (insécable), `chiffres`, `photos deux|trois`, `a-completer` ; images `{.capture}` `{.droite}` `{.gauche}` `{.etroite}` ; `<kbd>Ctrl</kbd>` ; listes de tâches `- [ ]`.

**Droits d'auteur** : `module.yaml` (ou l'en-tête d'un document de `commun/`) définit `droits-titulaire`, `droits-court` et `droits-mention`. `build.py` place la mention complète sous le bandeau et `© <droits-court>` dans le pied de page ; `slides.py` ajoute `©` au pied des diapos et une dernière diapo « Avez-vous des questions ? » (classe `fin`), avec la mention de droits en petit en bas. Après une modification de ces champs, régénérer avec `archive.py --reconstruire` (les PDF ne sont pas vus comme périmés).

**Version Word à remplir** (`--docx`, ou `docx: true` dans l'en-tête pour l'obtenir à chaque rendu) : pour les TP que les étudiants complètent à l'écran et rendent. `docx.lua` traduit les blocs en styles du modèle `reference.docx` : `{.reponse lignes=N}` devient un cadre où taper, les encadrés gardent fond et filet, tous les tableaux sont bordés ; une ligne « Nom et prénom » est ajoutée en tête des TP, TD et évaluations (`docx-nom: false` pour l'éviter). `build.py` pose le logo en en-tête et le pied de page (python-docx requis). Le modèle est **généré** par `python scripts/_build/reference-docx.py` : modifier ce script, pas le `.docx`. Polices Calibri et Consolas, et non celles de la charte : le fichier est ouvert sur le poste de l'étudiant. Pour un sujet qui porte `docx: true`, l'archive étudiant contient le `.docx` **sans** le PDF (doublon) ; l'archive formateur a les deux. Le Markdown reste la seule source : ne jamais éditer un `.docx` généré.

**Charte** (`style.css`) : bleu nuit `#0c3542`, ambre `#f2a93b`, blanc cassé `#f3f5f2` (couleurs du logo) ; Jost (titres), Inter (texte), JetBrains Mono (code). Logos de rendu détourés dans `scripts/_build/eliden-*.png`, générés depuis `logo/` (ne pas retoucher les originaux).

Versions des documents distribués :
- Un document déjà distribué porte `version: "X.Y"` dans son en-tête (affiché dans le bandeau et le pied de page), dans le sujet comme dans le corrigé.
- Même champ `version` dans l'en-tête d'un deck de slides : `slides.py` l'ajoute au pied des diapos.
- La section `# Historique des versions` (version, date, modifications) est **uniquement dans le corrigé formateur**, jamais dans le sujet.
- Correction en cours d'année : `Y + 1` (1.0 → 1.1). Nouvelle année avec des changements : `X + 1` (1.x → 2.0). Le corrigé suit la version du sujet.
- Toute modification d'un document versionné met à jour la version des deux fichiers et ajoute une ligne à l'historique du corrigé. Une version pas encore distribuée peut être complétée sans changer de numéro.

Rédaction des TP/TD :
- Commencer par les **objectifs** et les **prérequis**, puis des exercices numérotés (`## Exercice 1 — …`).
- Commandes à taper en blocs de code ; sortie attendue dans un bloc séparé si utile.
- Le fichier `.solution.md` reprend la même numérotation d'exercices.
- Pour les évaluations, indiquer le barème par question.

## Archives à distribuer

`scripts/_build/archive.py` assemble un `.zip` par module (et régénère les PDF absents ou périmés) :

```bash
python scripts/_build/archive.py linux1 --slides 01 --tp 1            # étudiant : slides « étudiant », sujets, cadre, documents commun/
python scripts/_build/archive.py linux1 --tp 1 2 bonus --formateur    # + slides complètes (PDF, HTML) et corrigés
```

Les documents de `modules/commun/` sont ajoutés à chaque archive ; `commun: false` dans le `module.yaml` l'évite pour un module qui n'en a pas besoin.

L'archive étudiant refuse tout corrigé et toute version formateur des slides ; toute archive est refusée s'il reste un encadré `::: a-completer` dans un document sélectionné. Sortie : `dist/archives/<module>-<etudiant|formateur>-<date>.zip`.

## Outils disponibles sur la machine

- Python (pour `scripts/_build/build.py`)
- Pandoc 3.1
- Chrome ou Edge (rendu PDF headless)
- Node / `npx` (Marp CLI 4.1.2 via npx, version figée dans `slides.py`)
- XeLaTeX (MiKTeX) et wkhtmltopdf sont installés mais **ne pas les utiliser** pour les supports.

## Travailler dans ce dépôt

- Ne pas versionner les PDF générés : tout ce qui est dans `dist/` est reproductible.
- Ne jamais commiter sans demande explicite.
- Lors d'une conversion depuis `_old/`, produire le Markdown puis générer le PDF pour vérifier le rendu (accents, code, images) avant de déclarer le travail terminé.
- Respecter le niveau des étudiants indiqué dans le `README.md` du module ; en cas de doute sur le contenu technique ou pédagogique, demander plutôt que d'inventer.

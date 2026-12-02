# Source apmep — annales du bac S via MathALÉA

Export des sujets de bac S 2015 à 2020 (complexes, arithmétique et matrices de
spécialité) relus dans MathALÉA (`src/exercicesStatiques/term_a_relire/`, branche
`Maxime-Term-TexARelire`) vers `content/exercises/apmep/terminale/`, au niveau
`Terminale`. Les sujets « vrai ou faux, justifier » partent en QCM vrai/faux
dans `content/qcm/apmep/terminale/` (voir plus bas). La provenance de chaque
sujet est dans `content/provenance/apmep.json`.

## Contenu

- `convert.py` : découpe chaque sujet en énoncé et corrigé, apparie questions et
  réponses (sous-questions comprises), développe les macros des préambules APMEP
  en LaTeX standard et insère les figures TikZ. `--write` écrit dans `content/`.
- `parse.py`, `figures.py` : lecture des sujets et repérage des figures PSTricks.
- `uuids.json` : UUID attribué à chaque sujet (`fichier|titre`). Le garder pour
  qu'une nouvelle conversion réutilise les mêmes UUID.
- `pstricks/` : figures d'origine, extraites des sujets. `tikz/` : leur
  version TikZ, redessinée et comparée à l'original, insérée telle quelle dans
  l'exercice (OpenYourMath compile les `tikzpicture` en SVG).
- `qcm/` : les 31 sujets « vrai ou faux » ou QCM, publiés en qcm sous l'UUID du
  sujet. `qcm/sujets.json` en donne la liste.
- `sources/BacSComplexes2012.tex` : recueil APMEP d'énoncés sans corrigé (voir plus bas).
- `tikzcheck.py` : compile une figure de `tikz/` avec le préambule d'OpenYourMath.
- `render_ref.py` : compile les figures d'origine en PNG, pour comparaison.
- `check_render.mjs` : passe chaque bloc par le prétraitement d'OpenYourMath, puis
  Pandoc et KaTeX, et signale le texte perdu ou les formules qui ne se rendent pas.

## Rejouer l'export

```bash
python3 migrations/apmep/convert.py           # construit dans migrations/apmep/out/
node migrations/apmep/check_render.mjs migrations/apmep/out/terminale
python3 tools/check_exercise_sources.py migrations/apmep/out/terminale
python3 migrations/apmep/convert.py --write   # écrit content/exercises/apmep/, content/qcm/apmep/ et la provenance
python3 tools/validate/check_qcm_sources.py content/qcm/apmep
```

## Sujets « vrai ou faux » publiés en QCM

Un sujet où chaque question est une affirmation à déclarer vraie ou fausse se
joue mieux en QCM qu'en exercice. Pour les 31 sujets de `qcm/sujets.json`,
`--write` n'écrit pas l'exercice (et retire celui qui existait) ; il copie le
qcm de `qcm/`, qui garde l'UUID et le titre du sujet :

- une **série ordonnée** (`\serie{ordonnee}`) par sujet, une question par
  affirmation, dans l'ordre de l'épreuve : le sujet reste une unité, comme au
  bac. Un sujet d'une seule affirmation (7Ie3, f71z, K9fy) est un qcm simple ;
  un sujet dont chaque question propose plusieurs propositions (YRjn) garde
  une question par item, avec ses propositions comme réponses à cocher ;
- `\texte{}` : la consigne « Pour chacune des affirmations suivantes… » et le
  contexte commun à tout le sujet (repère, nombre $c$…) ;
- chaque question : son contexte propre (équation, ensemble de points…), sauf
  s'il vient d'être posé à la question précédente, puis l'affirmation ;
- `\qtype{truefalse}`, réponses `Vrai` puis `Faux` (`\qkeeporder`) ;
- `explanations` : la justification du corrigé APMEP, conclue par le verdict ;
- thème complété de « vrai ou faux ».

Ces qcm sont des sources relues, comme les figures de `tikz/` : un premier jet a
été extrait des exercices exportés, puis corrigé à la main (verdicts vérifiés
contre le corrigé, étiquettes « Affirmation n » et mises en page de copie
retirées, sous-chapitres fixés un à un, tableau de la soustraction membre à
membre de l'affirmation 1 de 2yKp réécrit, figure d'illustration du corrigé de
l'affirmation 1 de 3CIb retirée car un qcm ne porte pas de TikZ). Une
correction de ces sujets dans MathALÉA ne s'y répercute donc pas : la reporter
dans le fichier de `qcm/` concerné.

Les chemins vers MathALÉA et OpenYourMath sont écrits en dur en tête des scripts.

## Doublons et sujets réunis

- Les cinq sujets 2019 communs à `arithmetique_2019.tex` et `matrices_2019.tex`
  (Amérique du Nord, Polynésie, Asie, Métropole 21 juin, Amérique du Sud) ne sont
  exportés qu'une fois, depuis `matrices_2019.tex`.
- Plus généralement, un sujet recopié mot pour mot dans un second fichier est
  ignoré la seconde fois (sept sujets 2015-2016) : l'ordre de `FILES` dans
  `parse.py` décide du fichier retenu, donc du chapitre.
- `MERGE` réunit les exercices de spécialité 2016 que MathALÉA découpe entre
  `arithmetique_2016.tex` et `matrices_2016.tex` : Antilles-Guyane 20 juin
  (parties A et B, 5Pi2) et Polynésie 10 juin (propositions 1 à 5, etvv).

## Lots

Le lot 2017-2020 est daté du 29 novembre 2026, le lot 2015-2016 (`LOT2` dans
`parse.py`) du 1er décembre 2026. `SOUS_CHAPITRE` fixe à la main un
sous-chapitre que les mots-clés ne trouvent pas.

## Recueil BacSComplexes2012 (énoncés seuls)

`sources/BacSComplexes2012.tex` est le recueil APMEP des exercices de bac S sur
les complexes de septembre 1999 à juin 2012 (https://www.apmep.fr/IMG/tex/BacSComplexes2012.tex,
tapuscrit Denis Vergès). Il n'a **pas de corrigé** : ses 141 exercices sont
publiés sans `\reponse` (`build_contenu_enonce`), consignes en `\question`,
contexte en `\texte`. L'en-tête du fichier note les réparations faites à
l'import : encodage latin-1 mêlé de MacRoman ramené en UTF-8, une liste non
fermée, une faute de commande.

Ses 12 QCM et vrai/faux entiers sont publiés en qcm (dont Centres étrangers
juin 2012 et Liban juin 2008, des affirmations à juger sans que le recueil donne la consigne) : faute de corrigé, les
réponses et leurs justifications ont été établies pour l'export, vérifiées par le
calcul (Python), puis revérifiées par une relecture indépendante. Métropole 22 juin
2011 (FcJ4), question 2 : le sujet annonce une seule bonne réponse, mais deux
propositions sont justes (la médiatrice de [AD] est aussi celle de [BC]) ; les
deux sont marquées justes. Les deux exercices qui mêlent une partie classique et
un vrai/faux (8EQL, ysEE) restent des exercices.

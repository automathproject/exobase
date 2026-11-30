# Source apmep — annales du bac S via MathALÉA

Export des sujets de bac S 2017 à 2020 (complexes, arithmétique et matrices de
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
- `qcm/` : 29 QCM vrai/faux, un par affirmation, tirés des 11 sujets « vrai ou
  faux, justifier ». `qcm/sujets.json` associe chaque sujet aux UUID de ses qcm.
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
joue mieux en QCM qu'en exercice. Pour les 11 sujets de `qcm/sujets.json`,
`--write` n'écrit pas l'exercice (et retire celui qui existait) ; il copie les
qcm de `qcm/`, un par affirmation :

- `\qtype{truefalse}`, réponses `Vrai` puis `Faux` (`\qkeeporder`) ;
- `\texte{}` : le contexte de l'affirmation (équation, repère, suite…), sans la
  consigne de l'épreuve ;
- l'énoncé de la question : l'affirmation seule ;
- `explanations` : la justification du corrigé APMEP, conclue par le verdict ;
- titre du sujet suivi de « affirmation n », thème complété de « vrai ou faux ».

Ces qcm sont des sources relues, comme les figures de `tikz/` : un premier jet a
été extrait des exercices exportés, puis corrigé à la main (verdicts vérifiés
contre le corrigé, étiquettes « Affirmation n » et mises en page de copie
retirées, sous-chapitres fixés un à un, tableau de la soustraction membre à
membre de l'affirmation 1 de 2yKp réécrit, figure d'illustration du corrigé de
l'affirmation 1 de 3CIb retirée car un qcm ne porte pas de TikZ). Une
correction de ces sujets dans MathALÉA ne s'y répercute donc pas : la reporter
dans le fichier de `qcm/` concerné.

Les chemins vers MathALÉA et OpenYourMath sont écrits en dur en tête des scripts.
Les cinq sujets 2019 communs à `arithmetique_2019.tex` et `matrices_2019.tex`
(Amérique du Nord, Polynésie, Asie, Métropole 21 juin, Amérique du Sud) ne sont
exportés qu'une fois, depuis `matrices_2019.tex`.

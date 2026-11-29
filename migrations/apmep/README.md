# Source apmep — annales du bac S via MathALÉA

Export des sujets de bac S 2017 à 2020 (complexes, arithmétique et matrices de
spécialité) relus dans MathALÉA (`src/exercicesStatiques/term_a_relire/`, branche
`Maxime-Term-TexARelire`) vers `content/exercises/apmep/terminale/`, au niveau
`Terminale`. La provenance de chaque exercice est dans
`content/provenance/apmep.json`.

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
- `tikzcheck.py` : compile une figure de `tikz/` avec le préambule d'OpenYourMath.
- `render_ref.py` : compile les figures d'origine en PNG, pour comparaison.
- `check_render.mjs` : passe chaque bloc par le prétraitement d'OpenYourMath, puis
  Pandoc et KaTeX, et signale le texte perdu ou les formules qui ne se rendent pas.

## Rejouer l'export

```bash
python3 migrations/apmep/convert.py           # construit dans migrations/apmep/out/
node migrations/apmep/check_render.mjs migrations/apmep/out/terminale
python3 tools/check_exercise_sources.py migrations/apmep/out/terminale
python3 migrations/apmep/convert.py --write   # écrit content/exercises/apmep/ et la provenance
```

Les chemins vers MathALÉA et OpenYourMath sont écrits en dur en tête des scripts.
Les cinq sujets 2019 communs à `arithmetique_2019.tex` et `matrices_2019.tex`
(Amérique du Nord, Polynésie, Asie, Métropole 21 juin, Amérique du Sud) ne sont
exportés qu'une fois, depuis `matrices_2019.tex`.

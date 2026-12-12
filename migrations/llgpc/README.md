# Source llgpc : devoirs de la PC*3 du lycée Louis-le-Grand

Devoirs de mathématiques de la PC*3 du lycée Louis-le-Grand, année 2026-2027,
publiés sur <https://le-meilleur-des-mondes.lescigales.org/devoirs/devoirs.html>
(page en ISO-8859-1) : TD hebdomadaires avec corrigé, compositions, révisions,
« Opus » (problèmes longs), feuilles d'été et TD d'oraux ; les sujets d'oraux
« pour amateurs » sont sur
<https://le-meilleur-des-mondes.lescigales.org/devoirs/devoirs_bis.html>.
Niveau PC, valable en grande partie pour la PSI.

## Transcription (conversion commencée le 11 décembre 2026)

Les sources LaTeX ne sont pas publiées (PDF compilés par pdfTeX). Comme pour
la source `llg`, les PDF sont rendus en images (130 dpi, 260-300 dpi pour les
passages délicats) et transcrits exercice par exercice au format
`content/FORMAT.md`, en relisant chaque formule sur l'image ; le texte de
`pdftotext` ne sert qu'aux mots.

- Un dossier par document : `content/exercises/llgpc/pc/<document>/<uuid>.tex`
  (`td01` à `td12`, puis `composition01`, `revision01`, `opus01`, `ete2026`,
  `oraux01`…). Un TD est découpé en un fichier par exercice (A, B, C…) ; un
  Opus ou un problème long reste un seul exercice à plusieurs questions, avec
  son préambule en `\texte{}`.
- Première ligne de chaque fichier :
  `% Source : Lycée Louis-le-Grand, PC*3 (2026-2027), <document> (« titre »), exercice <n>`,
  avec l'origine quand l'enseignant la donne (« début du sujet Centrale 2024 »).
- Énoncés recopiés tels quels. Seules retouches : accents sur les capitales,
  orthographe évidente, `\circ`, questions « 1) », « a) » en `enumerate`,
  longues formules en formule affichée `\[ \]`. `\left( … \right)` est gardé.
  Les coquilles de sens sont listées dans `manifeste.json` (`remarques`) ;
  les plus importantes ont été corrigées ensuite (voir plus bas).
- Corrigé publié par l'enseignant (fichier `_c.pdf` ou `c.pdf`) : en
  `\reponse` sous chaque question correspondante ; indications : en
  `\indication`. Aucune solution n'est rédigée ailleurs.
- Pas de niveau de difficulté dans les documents : `\difficulte{1|2|3}` est
  estimé d'après le degré de réflexion demandé (1 : application directe du
  cours ; 2 : une idée ou une étape non immédiate ; 3 : raisonnement long ou
  astucieux, problème de composition). Les (★) de l'enseignant en tiennent
  compte sans fixer seuls la note.
- `\auteur{PC*3 Louis-le-Grand}` (l'enseignant n'est pas nommé sur le site),
  `\organisation{Lycée Louis-le-Grand}`, `\datecreate{2026-12-12}`.
- `\niveau{L2}` en général ; `\niveau{L1}` pour les révisions dont tout le
  contenu relève de la première année (rattachement `\cpge` aux seuls nœuds
  PCSI), avec un chapitre Exo7 de première année (codes 1xx du référentiel
  `content/referentials/exo7`) ; `\niveau{Terminale}` pour le seul exercice
  faisable avec le programme de Terminale (TD 01 A, `New5`).
- `\cpge{}` : nœuds du programme PC, plus le nœud PSI correspondant quand la
  notion figure aussi au programme PSI. Les exercices de révision qui ne
  portent que sur des notions de première année (TD 01 notamment) sont
  rattachés au programme PCSI, faute de nœud PC pertinent ; c'est signalé dans
  le manifeste. Les notions hors programme sont rattachées au nœud le plus
  proche et signalées. Rattachements faits à la main, sans outil d'IA.

Les PDF ne sont pas versionnés : ils sont téléchargés dans `sources/raw/llgpc/`,
que le `.gitignore` local de ce dossier exclut entièrement. Le site limite le
débit (erreurs 429) : télécharger un PDF à la fois, avec une pause d'une minute.

`manifeste.json` donne pour chaque exercice son document, son numéro dans le
document, son titre, sa rubrique (titre de l'exercice dans le TD), la présence
d'un corrigé ou d'indications et les remarques de transcription ;
`content/provenance/llgpc.json` donne les adresses des PDF. Les deux fichiers
sont produits par `maj_manifeste.py` (voir son en-tête) à partir des
exercices, de la table `DOCUMENTS` du script et d'un fichier de lot donnant
rubriques et remarques.

Validation : `python3 tools/check_exercise_sources.py content/exercises/llgpc/pc/<document>`.

## Corrections du 12 décembre 2026

À la demande de l'utilisateur, les coquilles importantes (résultat faux,
signe, hypothèse ou notation qui rend l'énoncé ou le corrigé faux ou
inintelligible) ont été corrigées dans les 63 exercices des TD 01 à 12, des
Compositions 01 à 03 et des Opus 01 et 02 : 118 corrections dans 40
exercices. Chaque exercice corrigé garde `\auteur{PC*3 Louis-le-Grand}` et
porte le champ IA `\ia{Claude Opus 5.5 (Anthropic) ; correction ; 2026-12-12}`
(format validé dans exobase#4 ; une IA n'est pas un auteur), et le champ
`corrections` du manifeste décrit chaque correction. Les coquilles mineures
(indices muets, renvois sans ambiguïté) restent telles quelles et listées dans
`remarques` ; une remarque qui dit « conservée » est à lire avec le champ
`corrections`. Les Opus 03 à 16, transcrits par une autre exécution, ont été
corrigés de la même façon le même jour : 130 corrections dans leurs 19
exercices. Les cas d'abord laissés en l'état ont ensuite été corrigés après
validation de l'utilisateur : Opus 03 bis C 2) (corrigé, écrit pour une
version antérieure avec uₙ = qⁿ, réécrit pour (uₙ)), Opus 05 bis 11 a)
(b supprimé) et c) (xₙ ≤ x₀), Opus 06 bis 2 a) (majoration de φ et
domination réécrites), Opus 12 1 b) (encadrement de Tₙ − Sₙ), 2) et 5),
Opus 13 A 3 b) (facteur ½), Opus 16 3) (renvoi). Au total, 257 corrections
dans 59 exercices.

Exercices très modifiés (au moins 8 corrections, ou un raisonnement du
corrigé réécrit) : Maxime Nguyen, qui a validé les corrections, y est
co-auteur, `\auteur{PC*3 Louis-le-Grand ; Maxime Nguyen}` (TD 05 B, TD 06 B,
Composition 03 second problème, Opus 02, 03 bis, 06 bis, 07, 10, 11 et 12).
`content/authors.json` a une entrée `llgpc` (« PC*3 Louis-le-Grand »,
« Tous droits réservés », lien vers la page des devoirs) : les textes sont
à l'enseignant, qui n'a pas publié de licence. Les exercices de la seule
classe affichent donc « Tous droits réservés » sur openyourmath ; pour les
10 exercices co-signés, les deux licences diffèrent et aucune n'est
affichée (sans cette entrée, ils auraient pris la CC BY-NC 4.0 de Maxime
Nguyen).

Le même jour : module `Probabilité et statistique` remplacé par le module
canonique `Probabilité` (TD 11 et 12), conformément à
`content/referentials/amscc/referentiel.md`.

## Avancement

### Faits

| Document | Dossier | Exercices | Corrigés | Indications |
| --- | --- | --- | --- | --- |
| TD 01 « Inégalités » | `td01` | 6 | 5 | 0 |
| TD 02 « Points fixes » (dont l'interrogation n°3 de 2019-2020, découpée par question) | `td02` | 9 | 4 | 1 |
| TD 03 « Fonctions intégrables » | `td03` | 7 | 7 | 2 |
| TD 04 « Séries » | `td04` | 6 | 6 | 2 |
| TD 05 « Formes linéaires » | `td05` | 2 | 2 | 1 |
| TD 06 « Matrices » | `td06` | 2 | 2 | 0 |
| TD 07 « Déterminants » | `td07` | 2 | 2 | 0 |
| TD 08 « Réduction » | `td08` | 4 | 4 | 0 |
| TD 09 « Réduction (suite) » | `td09` | 3 | 3 | 0 |
| TD 10 « Espaces euclidiens » | `td10` | 4 | 4 | 1 |
| TD 11 « Probabilités » | `td11` | 4 | 4 | 1 |
| TD 12 « Probabilités » | `td12` | 3 | 3 | 0 |
| Composition 01 (2 problèmes ; corrigé illisible, voir plus bas) | `composition01` | 2 | 0 | 0 |
| Composition 02 (3 exercices longs : Gevrey, Euler-MacLaurin, Legendre-Fenchel) | `composition02` | 3 | 3 | 0 |
| Composition 03 (bêta d'Euler, transformation d'Euler, deux exercices courts) | `composition03` | 4 | 4 | 0 |
| Opus 01 « Notions de logique » (un exercice à 14 questions) | `opus01` | 1 | 1 | 1 |
| Opus 02 « Principe de récurrence » (un exercice à 7 questions) | `opus02` | 1 | 1 | 0 |
| Opus 03 « Combinatoire et dénombrement » (6 exemples ; solutions dans le document, sans corrigé séparé) | `opus03` | 1 | 1 | 0 |
| Opus 03 bis « Systèmes de numération » (exercices A, B, C en un seul exercice à 9 questions) | `opus03bis` | 1 | 1 | 0 |
| Opus 04 « Racines de polynômes » (un exercice à 13 questions) | `opus04` | 1 | 1 | 0 |
| Opus 04 bis « Dérivation discrète dans les polynômes » (un exercice à 4 questions ; corrigé dans le même PDF) | `opus04bis` | 1 | 1 | 0 |
| Opus 05 « Intégrations par parties et transformations d'Abel » (un exercice à 8 questions) | `opus05` | 1 | 1 | 1 |
| Opus 05 bis « Fonctions convexes » (lien sans libellé ; un exercice à 11 questions, sans corrigé) | `opus05bis` | 1 | 0 | 1 |
| Opus 06 « Intégrales dépendant d'un paramètre » (exercices A à E en un seul exercice à 15 questions) | `opus06` | 1 | 1 | 0 |
| Opus 06 bis « Intégrales de Dirichlet » (un exercice à 4 questions ; corrigé des questions 1 à 3 dans le même PDF) | `opus06bis` | 1 | 1 | 1 |
| Opus 07 « Algèbre linéaire » (exercices A à F en un seul exercice à 18 questions) | `opus07` | 1 | 1 | 1 |
| Opus 08 « Matrices compagnons et endomorphismes cycliques » (un exercice à 5 questions) | `opus08` | 1 | 1 | 1 |
| Opus 09 « Polynômes orthogonaux » (un exercice à 5 questions) | `opus09` | 1 | 1 | 1 |
| Opus 10 « Matrices symétriques réelles » (un exercice à 6 questions) | `opus10` | 1 | 1 | 1 |
| Opus 11 « Réduction des matrices réelles » (parties A à G en un seul exercice à 19 questions ; corrigé jusqu'à la partie F) | `opus11` | 1 | 1 | 0 |
| Opus 12 « Permutation de l'ordre des termes dans une série » (un exercice à 7 questions) | `opus12` | 1 | 1 | 1 |
| Opus 13 « Probabilités » (Ehrenfest + Bernstein/Stone-Weierstrass, un exercice à 7 questions) | `opus13` | 1 | 1 | 1 |
| Opus 14 « Fonction caractéristique et théorème de Lévy » (un exercice à 6 questions) | `opus14` | 1 | 1 | 0 |
| Opus 14 bis « Espérance conditionnelle et formule de Wald » (un exercice à 5 questions) | `opus14bis` | 1 | 1 | 0 |
| Opus 15 « Théorème d'Abel » (un exercice à 11 questions) | `opus15` | 1 | 1 | 1 |
| Opus 16 « Théorème de Poincaré » (un exercice à 4 questions) | `opus16` | 1 | 1 | 1 |

### Restants, dans l'ordre prévu

1. Opus 17 (`../opus/`) :
   17 fonctions harmoniques.
2. Été 2026 (`../ete/00_ete2026_exemples.pdf` + corrigé,
   `../ete/00_ete2026.pdf` + indications), interrogation 12
   (`../interros2025-2026/interro12.pdf` + corrigé), TD oraux 00 à 08
   (`../devoirs_oraux/`, sans corrigé).
3. Oraux séries 01 à 29 de `devoirs_bis.html` (`oraux/oral_NN_*.pdf` +
   corrigés).

### En attente (problème côté site)

- Corrigé de la Composition 01 (`../compositions/composition%2001c.pdf`) :
  le fichier servi est tronqué (14 600 octets, sans table xref ni page
  lisible ; deux téléchargements identiques le 11 décembre 2026). Les deux
  problèmes sont importés sans `\reponse` ; à compléter si l'enseignant
  republie le fichier.
- Révisions 1 « Galton-Watson » et 2 « développements eulériens »
  (`../compositions/revision%2001.pdf`, `revision%2001c.pdf`,
  `revision%2002.pdf`, `revision%2002c.pdf`) : erreur 404 le 11 décembre
  2026. À réessayer.

- « Opus 10 bis : adjoint d'un endomorphisme + corrigé » : simple texte sur
  devoirs.html (12 décembre 2026), sans lien vers un PDF. À importer s'il est
  publié.

### Exclus

- Composition 04 = sujet Mines PSI 2017 (`../concours/mines_PSI_2017.pdf` et
  corrigé) : sujet de concours recopié.
- Devoir 1 = partie I du sujet de l'X 2014 (son lien pointe d'ailleurs vers
  `06_matrices_c.pdf`).
- Révision 3 « lois de Poisson » = sujet Mines PC (`../compositions/revision%2003.pdf`).
- Résumé de cours `../rev_26/cours_probas.pdf` (pas des exercices).
- Doublon de lien `opus/opus_02_recurrence.pdf` (sans `../`) : erreur 404,
  ignoré (l'Opus 02 est pris par le lien `../opus/`).
- Doublons de liens sans libellé `../opus/opus_10_matrices%20compagnons.pdf`
  et `../opus/opus_11_polynomes%20orthogonaux.pdf` (anciennes numérotations des
  Opus 08 et 09) : erreur 404 le 12 décembre 2026, donc rien à comparer ; les
  Opus 08 et 09 sont pris par leurs liens à libellé. Lien sans libellé
  `04_bis_norme_convexe.pdf` : erreur 404.
- Lien sans libellé `../opus/opus_14_bis_probas.pdf` (« Opus n°14 bis.
  Probabilités ») : mêmes énoncés que l'Opus 13 (Bernstein/Stone-Weierstrass
  et Ehrenfest, dans l'ordre inverse, sans corrigé) ; ancienne version,
  doublon non importé.
- Pages d'actualité (planning, interrogation de la semaine).

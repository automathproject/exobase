# Source cours-sup : « Cours de Mathématiques Sup MPSI PCSI PTSI TSI »

Livre d'Alain Soyeur, François Capaces et Emmanuel Vieillard-Baron, en
partenariat avec Sésamath et Les-Mathematiques.net. PDF de 1232 pages daté du
16 septembre 2010, « document en cours de relecture ». Le PDF n'est pas
versionné : le placer dans `sources/raw/cours-sup/livre-2010-09-16.pdf`
(dossier ignoré par Git).

## Points ouverts

- **Licence.** CC BY-NC-SA 4.0, déclarée pour les trois auteurs dans
  `content/authors.json`. Les exercices transcrits et corrigés sont une adaptation du
  livre : ils restent sous BY-NC-SA, et non sous la licence BY-NC des autres contenus.
  Sources consultées le 29 décembre 2026 :
  - [YouScribe](https://en.youscribe.com/catalogue/documents/education/classwork/cours-de-mathematiques-1ere-annee-de-cpge-scientifique-voies-mpsi-2305983),
    publié par « cours-cpge », même édition (1 232 pages, 2010) : « Paternité, pas
    d'utilisation commerciale, partage des conditions initiales à l'identique », sans
    numéro de version.
  - [sillages.info](https://sillages.info/index.php/nos-ressources-en-sciences-fondamentales/) :
    lien vers le PDF hébergé par Unisciel (même taille que le nôtre, 10 642 893 octets) ;
    logo BY-NC-SA 4.0 en pied de page, pour tout le site.
  - Notice « module292 » du ministère (404 aujourd'hui) : CC BY-NC 2.0 FR, d'après le
    résumé d'un moteur de recherche.
  - FAQ des manuels Sésamath : GNU FDL et CC BY-SA, pour les manuels et cahiers de
    Sésamath ; ce livre n'y est pas cité.
  - PDF du 16 septembre 2010 : aucune mention de licence (pages liminaires et finales
    regardées en image, texte entier fouillé).
  - La 4.0 est retenue parce que c'est la version affichée par Sillages et que les
    versions 2.0 et 3.0 autorisent une adaptation sous une version ultérieure.
  - Les auteurs n'ont pas été contactés.
- **Version.** La transcription est partie de l'édition du 16 septembre 2010, puis a été
  mise à jour le 29 décembre 2026 d'après celle du 2 juillet 2013 (1 305 pages,
  1 530 exercices) : <http://les.mathematiques.free.fr/livre.pdf>, copiée dans
  `sources/raw/cours-sup/livre-2013-07-02.pdf` (non versionné). Voir « Édition de 2013 ».
  Elle ne contient pas non plus de mention de licence. Aucune source LaTeX trouvée.

## Énoncés adaptés par Maxime Nguyen

Treize exercices dont l'énoncé a changé de sens portent aussi Maxime Nguyen comme auteur, à la
suite des trois auteurs du livre : 1.45, 8.34, 10.53, 16.6, 25.100, 26.35, C3.5, C3.6 et,
dans l'édition de 2013, 19.58, 28.4, 28.5, 28.19 et 28.21. Ils déclarent `\licence{CC BY-NC-SA 4.0}` :
c'est celle du livre, et elle ne se déduit plus des auteurs, dont les licences diffèrent.

## Fichiers

| Fichier | Rôle |
| --- | --- |
| `inventaire.json` | Les 1504 exercices : numéro, section, page, cœurs, corrigé, indication. Produit par `inventaire.py`. |
| `classement.json` | Pour chacune des 199 sections : chapitre Exo7 et nœuds CPGE candidats. Tenu à la main. |
| `lot.py` | Prépare les gabarits d'une section, puis intègre ceux qui sont complétés. |
| `manifeste.json` | Les exercices intégrés et leurs remarques de transcription. |
| `edition-2013.json` | Correspondance des numéros entre les éditions de 2010 et de 2013. |

Les numéros des annexes sont préfixés par leur lettre : `A1.3`, `B2.1`, `C3.12`.

## Transcrire une section

```bash
python3 -I migrations/cours-sup/lot.py preparer 1.11.2
# compléter sources/staged/cours-sup/1.11.2/*.tex d'après sources/raw/cours-sup/pages/
python3 -I migrations/cours-sup/lot.py integrer 1.11.2           # contrôle
python3 -I migrations/cours-sup/lot.py integrer 1.11.2 --apply
python3 tools/check_exercise_sources.py content/exercises/cours-sup
node migrations/apmep/check_render.mjs content/exercises/cours-sup/chap01
```

Conventions (celles de `llg` et `llgpc`) :

- Chaque formule est relue sur l'image ; le texte de `pdftotext` ne sert
  qu'aux mots.
- Énoncés et corrigés recopiés tels quels. Retouches admises : orthographe
  évidente, longues formules en `\[ \]`, corrigé réparti sous chaque question.
  Les encadrés du livre sont rendus par `\boxed{}`.
- Les renvois au cours (« voir proposition 1.24 page 28 ») sont supprimés.
- Chapitres 1 et 2 : les coquilles de sens ont été conservées et signalées par `% Remarque : …`, que
  `lot.py` reporte dans le manifeste, puis corrigées après validation.
- À partir du chapitre 3, elles sont corrigées dès la transcription. La ligne
  `% Correction : … (livre : …)` du gabarit garde le texte du livre : `lot.py`
  la reporte dans `corrections` et ajoute le champ `\ia{… ; correction ; …}`.
- Transposée : toujours `A^\top` (le livre écrit `{}^tA`), y compris pour une application
  linéaire ; `(P^\top)^{-1}` quand il y a déjà un exposant.
- `\cpge{}` : ne garder que les candidats dont l'exercice utilise les notions.
- `\difficulte{}` : nombre de cœurs du livre, vide s'il n'y en a pas.

## Classement

Le livre suit le programme de 2003 ; les rattachements visent ceux de 2021.

| Statut de la section | Exercices | Contenu |
| --- | --- | --- |
| 1re année | 1377 | MPSI, PCSI ou PTSI |
| mixte | 12 | 1re et 2e année |
| 2e année | 83 | courbes, coniques, isométries vectorielles, dérivées partielles d'ordre 2 |
| hors programme 2021 | 32 | intégrales doubles, isométries affines |

Le référentiel universitaire (Exo7) était prérempli par section dans
`classement.json`, qui garde ces valeurs par défaut. Il a été revu exercice par
exercice le 29 décembre 2026 : 269 exercices ont changé de sous-chapitre, dont 54
de chapitre. Le classement qui fait foi est celui des fichiers
(`\module`, `\chapitre`, `\sousChapitre`), et non celui de `classement.json`.

- Seuls les codes de `migrations/exo7/chapitres_complet.json` sont utilisés.
- `\niveau` vaut L1 dès qu'un programme CPGE de 1re année est cité dans `\cpge`,
  L2 sinon, y compris pour les exercices hors programme.
- Faute de sous-chapitre adapté dans Exo7, sont rangés sous « Autre » : les calculs
  de sommes et de produits (120.99), les équations fonctionnelles (123.99, 124.99),
  les suites d'intégrales (127.99), les suites de solutions d'équations (121.99),
  les formes linéaires (107.99) et la trace (108.99).

## Édition de 2013

Les exercices gardent leur numéro de 2010 dans l'en-tête et dans le manifeste ; ceux qui
ne figurent que dans l'édition de 2013 y sont notés « 28.1 (2013) », car les deux
éditions emploient parfois le même numéro pour deux exercices différents.

- **Mis à jour : 60 exercices.** Ligne `% Mise à jour : …` dans le fichier, détail dans le
  champ `edition_2013` du manifeste. Pour les autres exercices communs, les écarts sont de
  mise en page ou déjà couverts par nos corrections.
- **Corrigés récupérés : 10** (1.33, 10.87, 10.88, 23.27, 24.87, 26.5, 28.1 à 28.4).
  Restent sans corrigé : 23.26, 23.28 et C3.7.
- **3.30** (`xsTG`) : données des auteurs, à la place de notre reconstitution.
- **25.100** : les auteurs ont corrigé le critère d'inversibilité comme nous.
- **Ajoutés : 48 exercices**, dont 37 avec corrections ou compléments. B2.12, B2.17 et B2.20
  ont le même énoncé : un seul exercice (`85SN`), avec les trois méthodes.
  - Énoncés modifiés : 19.58 (H sous-groupe de ℝ₊*), 28.4 (k₁k₂ ≠ 1), 28.5 (M sur D′),
    28.19 (1 : isomorphismes affines), 28.21 (3 : similitude directe ou indirecte).
  - Résultats faux corrigés : 19.58 (5c), 24.100, 28.9, 28.13, 28.15, B2.16.
  - Démonstrations refaites ou complétées : 12.61, 16.3, 28.4, 28.8, 28.18, 28.21, 28.22, B2.13, B2.21.
- **Présents seulement en 2010 : 24 numéros**, conservés (sauf les doublons déjà écartés).

Le bilan par chapitre ci-dessous décrit la transcription de l'édition de 2010.

## Avancement

- Chapitre 1, nombres complexes (29 décembre 2026) : 46 exercices sur 46, sections 1.11.1 à 1.11.5.
  - 1.33 (`wwmv`) : corrigé vide dans le livre (« On calcule pour cela : »), donc sans `\reponse`.
  - 1.35 (`7PVV`) : trois niveaux de questions ramenés à deux.
  - 1.29, 1.34, 1.41 : figures du livre redessinées en TikZ.
  - Erreurs du livre corrigées le 29 décembre 2026 à la demande de l'utilisateur, dans 29 exercices :
    champ `\ia{… ; correction ; …}` dans l'exercice, détail et texte d'origine dans le champ
    `corrections` de `manifeste.json`. 1.45 (`pqTL`) est une reconstitution de l'énoncé, à relire.
- Chapitre 2, géométrie du plan (29 décembre 2026) : 58 exercices sur 58, sections 2.7.1 à 2.7.6.
  - Figures de 2.27 et 2.44 à 2.48 redessinées en TikZ.
  - 2.42 (`8tVp`) : corrigé du livre redistribué entre les réponses 2 à 5, sa numérotation étant décalée.
  - Erreurs du livre corrigées le 29 décembre 2026 à la demande de l'utilisateur, dans 35 exercices, avec
    la même convention qu'au chapitre 1. Énoncés modifiés : 2.2, 2.19, 2.26, 2.42 et 2.45.
- Chapitre 3, géométrie de l'espace (29 décembre 2026) : 30 exercices sur 30, sections 3.9.1 à 3.9.3.
  - Erreurs du livre corrigées dès la transcription (lignes `% Correction` des gabarits), dans 18 exercices.
    Énoncés modifiés : 3.6, 3.18 et 3.30. 3.30 (`xsTG`) est une reconstitution de l'énoncé, à relire.
  - 3.24 (`2Mgb`) : méthode du livre fausse pour la perpendiculaire commune, question 1 refaite.
  - 3.18, 3.19, 3.20, 3.23 : renvoi à l'exercice 3.17 (`0PZU`) remplacé dans l'indication.
- Chapitre 4, fonctions usuelles (29 décembre 2026) : 38 exercices, dont 24 corrigés dès la transcription.
  - 4.2, imprimé deux fois dans le livre, n'est pas repris : voir 4.10 (`msmr`). `DOUBLONS` de `lot.py` le dispense de gabarit.
  - Énoncés modifiés : 4.13, 4.15 et 4.29. Solutions de 4.5 (2) et 4.5 (3) interverties dans le livre.
  - Tableaux de variations en `array`, figures de 4.1, 4.10, 4.13, 4.19 et 4.28 redessinées en TikZ.
- Chapitre 5, équations différentielles linéaires (29 décembre 2026) : 35 exercices, dont 23 corrigés dès la transcription.
  - 5.25 a le même énoncé que 5.28 (`bE08`), seul repris ; l'équation est xy′ + y = 1, le livre écrit x²y′ + y = 1.
  - Corrigés complétés : 5.15, 5.29, 5.30 (simples indications dans le livre).
  - Conclusions fausses dans le livre : 5.20 (raccord), 5.34, 5.36.
  - Toutes les solutions vérifiées numériquement dans leur équation.
- Chapitre 6, courbes planes (29 décembre 2026) : 22 exercices, dont 15 corrigés dès la transcription.
  - Section 6.4.1 (fonctions vectorielles) et courbes : programme de 2e année (PT surtout).
  - 20 figures redessinées en TikZ, converties sans erreur par l'outil d'OpenYourMath.
  - Conclusions fausses dans le livre : 6.9 (position par rapport à la tangente), 6.10 (parabole asymptote), 6.17 (ordonnée de l'asymptote dans le repère polaire), 6.18 (sens de variation).
  - Énoncés modifiés : 6.8 (fragment supprimé), 6.22 (roue de rayon b).
  - Dérivées, tableaux et asymptotes vérifiés numériquement.
- Chapitre 7, coniques (29 décembre 2026) : 28 exercices, dont 22 corrigés dès la transcription.
  - Programme de 2e année (PT, courbes implicites) pour tout le chapitre.
  - 11 figures redessinées en TikZ.
  - Conclusions fausses dans le livre : 7.8 (a² + b²), 7.14 (produit scalaire), 7.25 (excentricité supérieure à 1), 7.26 (excentricité).
  - Énoncés modifiés : 7.11 (tangente à ℰ′), 7.13 (hyperbole quelconque), 7.21 à 7.24 (« centre et excentricité » sans objet).
  - Réductions et propriétés vérifiées numériquement.
- Chapitre 8, entiers naturels, ensembles finis, dénombrement (29 décembre 2026) : 56 exercices, dont 39 corrigés dès la transcription.
  - Résultats faux dans le livre : 8.15 (4), 8.19 (1), 8.22 (n = 0 oublié), 8.25 (5), 8.26 (4), 8.34, 8.38 (2 et 3), 8.41 (2), 8.47, 8.53, 8.55.
  - Énoncés modifiés : 8.24 (p ⩾ 1), 8.27 (8, somme à partir de k = 0), 8.34 (coefficient non élevé au carré), 8.39 (couleur = cinq cartes), 8.41 (intersections hors sommets), 8.50 (n ⩾ 1), 8.51 (a ≠ b).
  - 8.56 (2) : démonstration remplacée par un argument de parité.
  - Sommes et dénombrements vérifiés par énumération.
- Chapitre 9, corps des nombres réels (29 décembre 2026) : 17 exercices, dont 12 corrigés dès la transcription.
  - 9.9 : corrigé refait (majoration par g et non par |g|) ; 9.11 : exemple ajouté ; 9.15 : relations posées sur les réels positifs.
- Chapitre 10, suites de nombres réels (29 décembre 2026) : 87 exercices, dont 45 corrigés dès la transcription.
  - 10.56 non repris (même énoncé et même corrigé que 10.55).
  - 10.53 : question 2 (irrationalité de la limite) retirée, la preuve du livre est fausse.
  - 10.14, 10.76 : démonstrations refaites ; 10.77 (Stirling) : dérivée seconde, rapport des termes et facteurs 2^(4n) rétablis.
  - 10.87 et 10.88 sont sans corrigé dans le livre.
- Chapitre 11, limites et continuité (29 décembre 2026) : 77 exercices, dont 34 corrigés dès la transcription.
  - Limites fausses corrigées : 11.11 (2 et 3), 11.21 (2 et 6), 11.22 ; 11.9 (3) posée en l'infini.
  - Énoncés rectifiés : 11.33 (3), 11.38 (g), 11.63, 11.67, 11.68 (continuité de f).
  - Démonstrations complétées : 11.40 (2), 11.50 (limite de la suite), 11.64 (2).
- Chapitre 12, dérivation (29 décembre 2026) : 70 exercices, dont 28 corrigés dès la transcription.
  - Résultats faux corrigés : 12.4 (4 et 6), 12.8 (4), 12.11 (continuité oubliée), 12.23 (5), 12.26, 12.30 (2), 12.41 (4b), 12.51.
  - Démonstrations refaites : 12.15, 12.32 (2), 12.37 (2), 12.58 (3), 12.64.
  - Énoncé rectifié : 12.19 (2). Tracé ajouté : 12.40.
- Chapitre 13, intégration (29 décembre 2026) : 122 exercices, dont 60 corrigés dès la transcription.
  - 13.30 non repris (même intégrale et même résultat que 13.18).
  - Énoncés modifiés : 13.38 (exposant 2 au dénominateur, seul cas traité par le corrigé), 13.77 (constante par intervalles), 13.73, 13.74 (domaines).
  - Résultats faux dans le livre : 13.5 (2), 13.7 (2, 3), 13.9 (6), 13.14, 13.17 (5, 6, 8, 9), 13.19 (2), 13.20 (3, 4, 5), 13.29, 13.43, 13.55, 13.83 (g′(0) = 0), 13.95 (4), 13.110, 13.111, 13.116, 13.118, 13.121, 13.122.
  - Démonstrations refaites : 13.54, 13.57, 13.65, 13.72, 13.97, 13.102 (3), 13.106.
  - 13.103 et 13.120 ont le même énoncé mais deux méthodes différentes : les deux sont gardés.
- Chapitre 14, développements limités (29 décembre 2026) : 47 exercices, dont 24 corrigés dès la transcription.
  - Résultats faux dans le livre : 14.8 (2, 5), 14.18 (limite 8 et non 1/8), 14.24 (2), 14.32 et 14.33 (comportement en 1 et en −1), 14.35 (tangente en 0, dérivée de g), 14.37 (dérivée, signe de x⁹/24), 14.42, 14.45 (4), 14.47 (dérivée en −1).
  - Calculs intermédiaires rectifiés, résultat inchangé : 14.3 à 14.7, 14.10, 14.14, 14.19, 14.38, 14.40.
  - Tracés ajoutés : 14.31, 14.35 (demandés par l'énoncé, absents du livre).
- Chapitre 15, courbure et longueur (29 décembre 2026) : 6 exercices, dont 6 corrigés dès la transcription.
  - Résultats faux dans le livre : 15.1 (3) (longueur de la chaînette, 2 sh a), 15.4 (origine de la développée).
  - 15.4 : calcul ajouté, le livre ne donne que le résultat. 15.6 : M distinct du sommet.
- Chapitre 16, suites et fonctions à valeurs complexes (29 décembre 2026) : 6 exercices, dont 2 corrigés dès la transcription.
  - Énoncé modifié : 16.6 (2), facteur π ajouté au majorant (inégalité de Hilbert, fausse sans lui).
  - 16.2 : rédaction de la limite de l'argument reprise.
- Chapitre 17, fonctions de deux variables (29 décembre 2026) : 43 exercices, dont 21 corrigés dès la transcription.
  - Énoncés modifiés : 17.9 (2 et 5, conditions), 17.22 (f de classe C¹), 17.25 (f homogène hors de l'origine, t > 0), 17.40 (c inutile), 17.43 (hypothèses et définition de Δ).
  - Résultats faux corrigés : 17.10, 17.29 (1, 2, 5 : maximum local, 7, 8), 17.32, 17.38, 17.39.
  - 17.33 : minimum global démontré par l'inégalité arithmético-géométrique ; 17.15, 17.28, 17.41 : justifications ajoutées.
- Chapitre 18, intégrales multiples (29 décembre 2026) : 29 exercices, dont 13 corrigés dès la transcription.
  - Hors programme CPGE 2021 : aucun nœud \cpge, niveau L2.
  - Résultats faux corrigés : 18.7 (1) (3π/32), 18.14, 18.22 (−1/4 + (3/4) ln(3/2)).
  - Énoncé modifié : 18.14 (D dépend de p et q).
  - Figures : 18.2, 18.12 (ajoutée), 18.20, 18.25.
- Chapitre 19, structures algébriques (29 décembre 2026) : 60 exercices, dont 19 corrigés dès la transcription.
  - Énoncés modifiés : 19.28 (groupe seulement pour n impair), 19.30 (groupe quelconque), 19.55 (2) (restriction inutile supprimée), 19.10 (2) et 19.43 (6) précisés.
  - Démonstrations refaites ou complétées : 19.29 (groupe diédral), 19.30, 19.58 (3).
  - 19.50 : questions renumérotées de 1 à 7.
- Chapitre 20, arithmétique (29 décembre 2026) : 28 exercices, dont 14 corrigés dès la transcription.
  - Énoncés modifiés : 20.9 (a + b = 126 et non ab = 126), 20.19 (a > b ; z = p + q), 20.20 (p ⩾ 1), 20.25 (p impair, a ⩾ 2).
  - Résultats faux corrigés : 20.15 (y = 20 + 110k, k ∈ ℕ), 20.19 (facteur δ et triplets échangés), 20.21 (u₁₉ = 4181).
  - 20.17 : démonstration remplacée.
- Chapitre 21, polynômes (29 décembre 2026) : 70 exercices, dont 40 corrigés dès la transcription.
  - Énoncés modifiés : 21.2 (qᵏ ≠ 1), 21.18 (racine multiple), 21.19 (a < b, c < d), 21.24 (n ⩾ 3), 21.34 (égalité à une constante près), 21.36 (ℝ₄[X]), 21.38 (n ⩾ 2), 21.54 (4 : P(−1)), 21.56 (7), 21.57 (cos nα), 21.69 (y = b sin t).
  - Résultats faux corrigés : 21.9 (2), 21.19, 21.26 (3), 21.30, 21.38 (ordre 3), 21.45, 21.47 (5), 21.52, 21.56 (6), 21.57, 21.62 (λ = −12 convient aussi).
  - Démonstrations refaites ou complétées : 21.4 (seconde méthode), 21.12, 21.21, 21.54 (3), 21.60 (2), 21.69 (réciproque).
- Chapitre 22, fractions rationnelles (29 décembre 2026) : 49 exercices, dont 25 corrigés dès la transcription.
  - 22.36 non repris : énoncé et solution vides dans le livre (`VIDES` de `lot.py`).
  - Énoncés modifiés : 22.20 (2), 22.32 (4 et 17), 22.33 (9 : (x + 1)⁷ − x⁷ − 1), 22.43, 22.48 (seconds membres), 22.50 (renvois internes).
  - Résultats faux corrigés : 22.17, 22.19, 22.21 (2 et 4), 22.25, 22.30, 22.31 (5), 22.32 (11, 16, 29), 22.34 (2, 5, 6, 7, 9), 22.35, 22.43, 22.48.
  - Réponses ajoutées : 22.7 (3), 22.12, 22.17 (Bézout), 22.38 ; réciproques en 22.49 et 22.50.
- Chapitre 23, espaces vectoriels (29 décembre 2026) : 105 exercices, dont 24 corrigés dès la transcription.
  - 23.94 non repris : même énoncé et même preuve que 23.100.
  - Énoncés modifiés : 23.14 (1 : inclusion au lieu de l'égalité, fausse), 23.17 (4 : seconde équation tronquée), 23.28, 23.73 (F ≠ E).
  - Résultats faux corrigés : 23.1 (2), 23.17 (3, 4), 23.37, 23.39, 23.56 (3), 23.85, 23.86, 23.89, 23.90, 23.104, 23.105 ; démonstrations refaites : 23.14 (2 à 4), 23.87.
  - Réponses ajoutées : 23.57 (solution vide dans le livre), 23.91 (2), 23.106 (1) ; figure en 23.58.
  - Sans corrigé dans le livre : 23.26, 23.27, 23.28.
- Chapitre 24, dimension des espaces vectoriels (29 décembre 2026) : 108 exercices, dont 23 corrigés dès la transcription.
  - 24.72 non repris : même énoncé et même preuve que 24.71.
  - Énoncés modifiés : 24.10 (3), 24.11, 24.61 (intervalle [0, 1[), 24.101 (a ≠ 0), 24.102 (2 : k ∈ ⟦0, n⟧, l ∈ ℤ), 24.106 (n ⩾ 3), 24.107 (2a : phrase tronquée).
  - Résultats faux corrigés : 24.1 (2), 24.19 (1), 24.21, 24.29 (2), 24.30 (3d), 24.40, 24.56 (2), 24.66, 24.71, 24.102 (3 : combinaisons entières des Pₖ et non ℤₙ[X]), 24.107 (1b), 24.108, 24.109.
  - Démonstrations refaites ou complétées : 24.22, 24.45, 24.59 (4, 5), 24.68, 24.76 (2, 4).
  - Sans corrigé dans le livre : 24.87.
- Chapitre 25, matrices (29 décembre 2026) : 117 exercices, dont 60 corrigés dès la transcription.
  - 25.81 non repris : même énoncé que 25.72, où sa preuve figure comme deuxième méthode.
  - Énoncés modifiés : 25.8, 25.14, 25.25 (6), 25.42, 25.45 (2), 25.47 (2), 25.55, 25.58, 25.59 (6), 25.61 (4), 25.66 (2), 25.74, 25.79 (3), 25.82, 25.99 (2), 25.100 (critère d'inversibilité inversé dans le livre).
  - Résultats faux corrigés : 25.7, 25.12 (3), 25.20 (3, 5), 25.21 (3), 25.26 (6, 7), 25.29, 25.31, 25.39 (2), 25.47 (1), 25.50 (2), 25.52, 25.53, 25.55 (2), 25.56, 25.58 (2), 25.59 (3, 5), 25.62, 25.70 (3), 25.71, 25.80 (I.1), 25.89 (3), 25.90 (2), 25.91, 25.92 (1), 25.93 (1, 4), 25.94, 25.97, 25.105 (8), 25.107, 25.113 (m = 5), 25.114, 25.115, 25.117.
  - Démonstrations refaites ou complétées : 25.43, 25.45, 25.95, 25.102, 25.111 ; réponses explicites ajoutées en 25.109 et 25.116.
- Chapitre 26, groupe symétrique, déterminant (29 décembre 2026) : 43 exercices, dont 21 corrigés dès la transcription.
  - 26.5 : corrigé vide dans le livre.
  - Énoncés modifiés : 26.10 (n ⩾ 2), 26.19 (aᵢ + bⱼ ≠ 0 pour tous i et j), 26.35 (hypothèse AB = BA, sans laquelle le résultat est faux), 26.36 (matrices d'ordre n).
  - Résultats faux corrigés : 26.12 (cas x = −1), 26.14 (2), 26.15, 26.19 (2), 26.20, 26.23, 26.25, 26.27.
  - Démonstrations refaites ou complétées : 26.6 (3), 26.24, 26.29, 26.36, 26.40, 26.41 (2).
- Chapitre 27, produit scalaire, groupe orthogonal (29 décembre 2026) : 49 exercices, dont 20 corrigés dès la transcription.
  - Non repris, énoncés et corrigés identiques : 27.33 (27.31), 27.35 (27.32), 27.43 (27.37).
  - Énoncés modifiés : 27.13 (f non nul), 27.32 (base orthonormale).
  - Résultats faux corrigés : 27.1, 27.2, 27.13 (1), 27.17, 27.25 (distances échangées), 27.29 (b et c échangés), 27.31 (vecteurs non normés), 27.47, 27.50, 27.52.
  - Démonstrations ou réponses ajoutées : 27.4, 27.6, 27.13 (2), 27.23, 27.31 (matrices), 27.32 (1 à 3), 27.40 (3), 27.41, 27.44 (1), 27.51.
- Chapitre 28, géométrie affine (29 décembre 2026) : 4 exercices, dont 1 corrigés dès la transcription.
  - Aucun corrigé dans le livre.
  - Énoncé modifié : 28.2 (ℝ³ au lieu de ℝ²).
- Chapitre A1, annexe A, raisonnement et ensembles (29 décembre 2026) : 11 exercices, dont 2 corrigés dès la transcription.
  - Complétés : A1.7 (notation), A1.11 (constante k, contre-exemple).
  - A1.10 : famille notée ℱ au lieu de 𝒫.
- Chapitre B2, annexe B, techniques d'algèbre (29 décembre 2026) : 9 exercices, dont 5 corrigés dès la transcription.
  - Résultats corrigés : B2.1 (1), B2.2 (1).
  - Énoncé modifié : B2.8 (n ⩾ 2, 𝕂).
  - Complétés : B2.6, B2.9.
- Chapitre C3, annexe C, techniques d'analyse (29 décembre 2026) : 23 exercices, dont 11 corrigés dès la transcription.
  - Énoncés modifiés : C3.1 (x²/2), C3.5 (majorée au lieu de bornée), C3.6 (20).
  - Résultats faux corrigés : C3.2 (3), C3.6 (1, 2, 12), C3.9 (4, 6, 8, 9), C3.10 (3), C3.14, C3.16, C3.21.
  - Sans corrigé dans le livre : C3.7.

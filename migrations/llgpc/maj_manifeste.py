#!/usr/bin/env python3
"""Met à jour migrations/llgpc/manifeste.json et content/provenance/llgpc.json.

Usage :
    python3 migrations/llgpc/maj_manifeste.py [lot.json]

`lot.json` (facultatif) est une liste d'objets {"uuid", "rubrique", "remarques",
"corrections"} qui complète ou remplace ces champs dans le manifeste
(« corrections » : coquilles corrigées après transcription, voir le README). Tout le reste est
relu dans les fichiers d'exercices (titre, numéro dans le document, présence
d'un corrigé ou d'indications) et dans la table DOCUMENTS ci-dessous (adresses
des PDF). Les exercices sont triés par document puis par numéro.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXOS = ROOT / "content" / "exercises" / "llgpc" / "pc"
MANIFESTE = ROOT / "migrations" / "llgpc" / "manifeste.json"
PROVENANCE = ROOT / "content" / "provenance" / "llgpc.json"

BASE = "https://le-meilleur-des-mondes.lescigales.org/"

# dossier -> (libellé, titre, énoncé, complément, nature du complément)
DOCUMENTS = {
    "td01": ("TD 01", "Inégalités", "devoirs/01_inegalites.pdf", "devoirs/01_inegalites_c.pdf", "corrigé"),
    "td02": ("TD 02", "Points fixes", "devoirs/02_point%20fixe.pdf", "devoirs/02_point%20fixe_c.pdf", "corrigé"),
    "td03": ("TD 03", "Fonctions intégrables", "devoirs/03_integrale.pdf", "devoirs/03_integrale_c.pdf", "corrigé"),
    "td04": ("TD 04", "Séries", "devoirs/04_series.pdf", "devoirs/04_series_c.pdf", "corrigé"),
    "td05": ("TD 05", "Formes linéaires", "devoirs/05_formes%20lineaires.pdf", "devoirs/05_formes%20lineaires_c.pdf", "corrigé"),
    "td06": ("TD 06", "Matrices", "devoirs/06_matrices.pdf", "devoirs/06_matrices_c.pdf", "corrigé"),
    "td07": ("TD 07", "Déterminants", "devoirs/07_determinants.pdf", "devoirs/07_determinants_c.pdf", "corrigé"),
    "td08": ("TD 08", "Réduction", "devoirs/08_reduction.pdf", "devoirs/08_reduction_c.pdf", "corrigé"),
    "td09": ("TD 09", "Réduction (suite)", "devoirs/09_reduction.pdf", "devoirs/09_reduction_c.pdf", "corrigé"),
    "td10": ("TD 10", "Espaces euclidiens", "devoirs/10_euclidiens.pdf", "devoirs/10_euclidiens_c.pdf", "corrigé"),
    "td11": ("TD 11", "Probabilités", "devoirs/11_probas.pdf", "devoirs/11_probas_c.pdf", "corrigé"),
    "td12": ("TD 12", "Probabilités", "devoirs/12_probas2.pdf", "devoirs/12_probas2_c.pdf", "corrigé"),
    "composition01": ("Composition 01", "Composition n°1", "compositions/composition%2001.pdf", "compositions/composition%2001c.pdf", "corrigé"),
    "composition02": ("Composition 02", "Composition n°2", "compositions/composition%2002.pdf", "compositions/composition%2002c.pdf", "corrigé"),
    "composition03": ("Composition 03", "Composition n°3", "compositions/composition%2003.pdf", "compositions/composition%2003c.pdf", "corrigé"),
    "revision01": ("Révision 1", "Galton-Watson", "compositions/revision%2001.pdf", "compositions/revision%2001c.pdf", "corrigé"),
    "opus01": ("Opus 01", "Notions de logique", "opus/opus_01_logique.pdf", "opus/opus_01_logique_c.pdf", "corrigé"),
    "opus02": ("Opus 02", "Principe de récurrence", "opus/opus_02_recurrence.pdf", "opus/opus_02_recurrence_c.pdf", "corrigé"),
    "opus03": ("Opus 03", "Combinatoire et dénombrement", "opus/opus_03_combinatoire_new.pdf", None, "solutions dans le document"),
    "opus03bis": ("Opus 03 bis", "Systèmes de numération", "opus/opus_03_systeme%20numeration_new.pdf", "opus/opus_03_systeme%20numeration_new_c.pdf", "corrigé"),
    "opus04": ("Opus 04", "Racines de polynômes", "opus/opus_04_racines%20polynomes.pdf", "opus/opus_04_racines%20polynomes_c.pdf", "corrigé"),
    "opus04bis": ("Opus 04 bis", "Dérivation discrète dans les polynômes", "opus/opus_04_derivation%20discrete.pdf", None, "corrigé dans le document"),
    "opus05": ("Opus 05", "Intégrations par parties et transformations d'Abel", "opus/opus_05_abel.pdf", "opus/opus_05_abel_c.pdf", "corrigé"),
    "opus05bis": ("Opus 05 bis", "Fonctions convexes", "opus/opus_05_bis_convexes.pdf", None, "sans corrigé"),
    "opus06": ("Opus 06", "Intégrales dépendant d'un paramètre", "opus/opus_06_integrales%20parametres.pdf", "opus/opus_06_integrales%20parametres_c.pdf", "corrigé"),
    "opus06bis": ("Opus 06 bis", "Intégrales de Dirichlet", "opus/opus_06_bis_integrale%20Dirichlet.pdf", None, "corrigé dans le document"),
    "opus07": ("Opus 07", "Algèbre linéaire", "opus/opus_07_algebre%20lineaire.pdf", "opus/opus_07_algebre%20lineaire_c.pdf", "corrigé"),
    "opus08": ("Opus 08", "Matrices compagnons et endomorphismes cycliques", "opus/opus_08_matrices%20compagnons.pdf", "opus/opus_08_matrices%20compagnons_c.pdf", "corrigé"),
    "opus09": ("Opus 09", "Polynômes orthogonaux", "opus/opus_09_polynomes%20orthogonaux.pdf", "opus/opus_09_polynomes%20orthogonaux_c.pdf", "corrigé"),
    "opus10": ("Opus 10", "Matrices symétriques réelles", "opus/opus_10_matrices%20symetriques.pdf", "opus/opus_10_matrices%20symetriques_c.pdf", "corrigé"),
    "opus11": ("Opus 11", "Réduction des matrices réelles", "opus/opus_11_reduction%20reel.pdf", "opus/opus_11_reduction%20reel_c.pdf", "corrigé"),
    "opus12": ("Opus 12", "Permutation de l'ordre des termes dans une série", "opus/opus_12_series%20permut.pdf", "opus/opus_12_series%20permut_c.pdf", "corrigé"),
    "opus13": ("Opus 13", "Probabilités (Ehrenfest, Stone-Weierstrass)", "opus/opus_13_probas.pdf", "opus/opus_13_probas_c.pdf", "corrigé"),
    "opus14": ("Opus 14", "Fonction caractéristique d'une variable aléatoire et théorème de Lévy", "opus/opus_14_levy.pdf", "opus/opus_14_levy_c.pdf", "corrigé"),
    "opus14bis": ("Opus 14 bis", "Espérance conditionnelle et formule de Wald", "opus/opus_14_Wald.pdf", "opus/opus_14_Wald_c.pdf", "corrigé"),
    "opus15": ("Opus 15", "Théorème d'Abel", "opus/opus_15_th%20Abel.pdf", "opus/opus_15_th_Abel_c.pdf", "corrigé"),
    "opus16": ("Opus 16", "Théorème de Poincaré", "opus/opus_16_fonctions%20plusieurs%20variables.pdf", "opus/opus_16_fonctions%20plusieurs%20variables_c.pdf", "corrigé"),
    "revision02": ("Révision 2", "Développements eulériens", "compositions/revision%2002.pdf", "compositions/revision%2002c.pdf", "corrigé"),
}

SOURCE_RE = re.compile(r"^% Source : .*, exercice (.+)$", re.M)


def champ(texte: str, nom: str) -> str:
    m = re.search(r"\\" + nom + r"\{([^\n]*)\}\s*$", texte, re.M)
    return m.group(1) if m else ""


def cle_numero(numero: str):
    m = re.match(r"([A-Z]|\d+)", numero)
    tete = m.group(1) if m else numero
    if tete.isdigit():
        return (0, int(tete), numero)
    if len(tete) == 1 and tete.isupper():
        return (0, ord(tete) - ord("A") + 1, numero)
    return (1, 0, numero)


def main() -> None:
    anciens = {}
    if MANIFESTE.exists():
        anciens = {e["uuid"]: e for e in json.loads(MANIFESTE.read_text(encoding="utf-8"))}
    lot = {}
    if len(sys.argv) > 1:
        lot = {e["uuid"]: e for e in json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))}

    entrees = []
    for fichier in sorted(EXOS.glob("*/*.tex")):
        dossier = fichier.parent.name
        if dossier not in DOCUMENTS:
            print(f"ignoré (dossier absent de DOCUMENTS) : {fichier.relative_to(ROOT)}")
            continue
        texte = fichier.read_text(encoding="utf-8")
        uuid = champ(texte, "uuid")
        m = SOURCE_RE.search(texte)
        numero = m.group(1) if m else ""
        numero = re.sub(r" \(.*\)$", "", numero)
        ancien = anciens.get(uuid, {})
        nouveau = lot.get(uuid, {})
        entrees.append({
            "uuid": uuid,
            "document": DOCUMENTS[dossier][0],
            "exercice": numero,
            "titre": champ(texte, "titre"),
            "rubrique": nouveau.get("rubrique", ancien.get("rubrique", "")),
            "corrige": "\\reponse{" in texte,
            "indications": "\\indication{" in texte,
            "remarques": nouveau.get("remarques", ancien.get("remarques", "")),
            "corrections": nouveau.get("corrections", ancien.get("corrections", "")),
            "dossier": dossier,
            "fichier": str(fichier.relative_to(ROOT)),
        })
    entrees.sort(key=lambda e: (e["dossier"], cle_numero(e["exercice"])))
    MANIFESTE.write_text(json.dumps(entrees, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")

    faits = sorted({e["dossier"] for e in entrees})
    provenance = {
        "source": "Lycée Louis-le-Grand, PC*3 (2026-2027) — devoirs de mathématiques (TD, compositions, opus)",
        "url": BASE + "devoirs/devoirs.html",
        "format_source": "PDF compilés par pdfTeX, sans source .tex disponible",
        "transformation": "transcription des PDF vers le format exobase ; énoncés fidèles ; corrigés publiés par l'enseignant en \\reponse, indications en \\indication ; aucune solution ajoutée ailleurs ; rattachements \\cpge au programme PC (et PSI quand la notion y figure), au programme PCSI pour les révisions de première année",
        "exercices": len(entrees),
        "datecreate": "2026-12-12",
        "niveau": "L2",
        "notes": "Les PDF ne sont pas versionnés (droits de l'enseignant) : les adresses sont dans « documents » et pour chaque exercice. Voir migrations/llgpc/README.md pour l'avancement et les exclusions.",
        "documents": [
            {
                "dossier": d,
                "document": DOCUMENTS[d][0],
                "titre": DOCUMENTS[d][1],
                "enonce_url": BASE + DOCUMENTS[d][2],
                "complement_url": BASE + DOCUMENTS[d][3] if DOCUMENTS[d][3] else None,
                "complement": DOCUMENTS[d][4],
                "exercices": sum(1 for e in entrees if e["dossier"] == d),
            }
            for d in faits
        ],
        "contenus": [
            {
                "uuid": e["uuid"],
                "fichier": e["fichier"],
                "document": e["document"],
                "exercice": e["exercice"],
                "enonce_url": BASE + DOCUMENTS[e["dossier"]][2],
                "complement_url": (BASE + DOCUMENTS[e["dossier"]][3])
                if (DOCUMENTS[e["dossier"]][3] and (e["corrige"] or e["indications"])) else None,
            }
            for e in entrees
        ],
    }
    PROVENANCE.write_text(json.dumps(provenance, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"{len(entrees)} exercices, documents : {', '.join(faits)}")


if __name__ == "__main__":
    main()

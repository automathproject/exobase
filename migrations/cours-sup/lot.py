#!/usr/bin/env python3
"""Prépare puis intègre un lot d'exercices du livre (une section = un lot).

    python3 -I migrations/cours-sup/lot.py preparer 1.11.2
        rend les pages de la section en PNG (sources/raw/cours-sup/pages/) et
        écrit un gabarit par exercice dans sources/staged/cours-sup/<section>/,
        en-tête déjà rempli (uuid neuf, chapitre Exo7, nœuds CPGE candidats).
    python3 -I migrations/cours-sup/lot.py integrer 1.11.2 [--apply]
        contrôle les gabarits complétés, puis (--apply) les déplace dans
        content/exercises/cours-sup/chapNN/ et met à jour le manifeste.

Dans un gabarit, chaque « À COMPLÉTER » doit disparaître. Une ligne
« % Remarque : … » (coquille conservée, figure absente…) est retirée du .tex
et reportée dans manifeste.json ; « Corrigé vide » y signale une solution
annoncée par le livre mais non rédigée. Une ligne « % Correction : … (livre : …) »
va de même dans le champ corrections, et ajoute le champ \\ia à l'exercice.
"""

from __future__ import annotations

import datetime
import json
import re
import secrets
import string
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ICI = Path(__file__).resolve().parent
RAW = ROOT / "sources" / "raw" / "cours-sup"
STAGED = ROOT / "sources" / "staged" / "cours-sup"
EXOS = ROOT / "content" / "exercises" / "cours-sup"
MANIFESTE = ICI / "manifeste.json"
IA = "Claude Opus 5.6 (Anthropic)"
AUTEURS = "Alain Soyeur ; François Capaces ; Emmanuel Vieillard-Baron"
TROU = "À COMPLÉTER"
# Exercices imprimés deux fois dans le livre : numéro écarté -> numéro repris.
DOUBLONS = {"4.2": "4.10", "5.25": "5.28", "10.56": "10.55", "13.30": "13.18", "23.94": "23.100", "24.72": "24.71", "25.81": "25.72", "27.33": "27.31", "27.35": "27.32", "27.43": "27.37"}
# Exercices dont l'énoncé et la solution sont vides dans le livre.
VIDES = {"22.36"}


def lire(nom: str):
    return json.loads((ICI / nom).read_text(encoding="utf-8"))


def exercices_de(section: str) -> list[dict]:
    exos = [e for e in lire("inventaire.json")
            if (e["sous_section"] or e["section"]).split(" ")[0] == section]
    if not exos:
        sys.exit(f"section inconnue ou sans exercice : {section}")
    return exos


def dossier_chapitre(numero: str) -> str:
    chap = numero.split(".")[0]
    return f"chap{int(chap):02d}" if chap.isdigit() else f"annexe{chap[0]}"


def preparer(section: str) -> None:
    exos = exercices_de(section)
    classe = next(s for s in lire("classement.json")["sections"] if s["section"] == section)
    deja = {m["exercice"] for m in lire("manifeste.json")} if MANIFESTE.exists() else set()
    dossier = STAGED / section
    if dossier.exists() or deja & {e["numero"] for e in exos}:
        sys.exit(f"{section} : lot déjà préparé ou intégré")

    pages = RAW / "pages"
    pages.mkdir(parents=True, exist_ok=True)
    debut, fin = exos[0]["page"], exos[-1]["page_fin"] + 1  # +1 : corrigé qui déborde
    subprocess.run(["pdftoppm", "-r", "110", "-png", "-f", str(debut), "-l", str(fin),
                    str(RAW / "livre-2010-09-16.pdf"), str(pages / "p")], check=True)

    # Uuid unique dans toute la banque, casse ignorée (systèmes de fichiers).
    pris = {p.stem.lower() for d in ("exercises", "qcm") for p in (ROOT / "content" / d).rglob("*.tex")}
    pris |= {p.stem.lower() for p in STAGED.rglob("*.tex")}
    dossier.mkdir(parents=True)
    for e in exos:
        while (uuid := "".join(secrets.choice(string.ascii_letters + string.digits)
                               for _ in range(4))).lower() in pris:
            pass
        pris.add(uuid.lower())
        lignes = [
            f"% Source : A. Soyeur, F. Capaces, E. Vieillard-Baron, Cours de Mathématiques Sup"
            f" (16 septembre 2010), exercice {e['numero']}, p. {e['page']}",
            f"\\uuid{{{uuid}}}",
            f"\\titre{{{TROU}}}",
            f"\\auteur{{{AUTEURS}}}",
            f"\\datecreate{{{datetime.date.today()}}}",
            "\\niveau{" + ("L1" if classe["statut"] in ("1re année", "mixte") else "L2") + "}",
            f"\\module{{{classe['module']}}}",
            f"\\chapitre{{{classe['chapitre']}}}",
            f"\\sousChapitre{{{classe['sousChapitre']}}}",
            f"\\theme{{{TROU}}}",
            "\\organisation{Les-Mathematiques.net}",
            "\\difficulte{" + (str(min(e["coeurs"], 3)) if e["coeurs"] else "") + "}",
        ]
        if classe["cpge"]:
            lignes.append("\\cpge{" + ", ".join(classe["cpge"]) + "}")
        lignes += ["", "\\contenu{", f"% {TROU} : pages {e['page']} à {e['page_fin']},"
                   f" corrigé : {'oui' if e['corrige'] else 'non'},"
                   f" indication : {'oui' if e['indication'] else 'non'}", "}", ""]
        (dossier / f"{uuid}.tex").write_text("\n".join(lignes), encoding="utf-8")
        print(e["numero"], uuid)
    print(f"{len(exos)} gabarits dans {dossier.relative_to(ROOT)} ; pages {debut} à {fin}")


def integrer(section: str, appliquer: bool) -> None:
    exos = {e["numero"]: e for e in exercices_de(section)}
    erreurs, lot = [], []
    for f in sorted((STAGED / section).glob("*.tex")):
        texte = f.read_text(encoding="utf-8")
        numero = re.search(r", exercice (\S+), p\. ", texte)[1]
        e = exos.pop(numero)
        if TROU in texte:
            erreurs.append(f"{numero} ({f.name}) : « {TROU} » restant")
        remarques = re.findall(r"^% Remarque : (.*)\n", texte, re.M)
        corrige = e["corrige"] and not any("Corrigé vide" in r for r in remarques)
        for macro, attendu in (("reponse", corrige), ("indication", e["indication"])):
            if (f"\\{macro}{{" in texte) != attendu:
                erreurs.append(f"{numero} ({f.name}) : \\{macro} {'absent' if attendu else 'inattendu'}")
        corrections = re.findall(r"^% Correction : (.*)\n", texte, re.M)
        texte = re.sub(r"^% (Remarque|Correction) : .*\n", "", texte, flags=re.M)
        if corrections:
            jour = datetime.date.today()
            texte = texte.replace("\\datecreate{", f"\\ia{{{IA} ; correction ; {jour}}}\n\\datecreate{{", 1)
            corrections.insert(0, f"Corrigé le {jour} (IA : {IA}, champ \\ia) :")
        cible = EXOS / dossier_chapitre(numero) / f.name
        lot.append((f, cible, texte, {
            "uuid": f.stem,
            "exercice": numero,
            "titre": re.search(r"\\titre\{(.*)\}", texte)[1],
            "rubrique": e["sous_section"] or e["section"],
            "page": e["page"],
            "coeurs": e["coeurs"],
            "corrige": corrige,
            "indication": e["indication"],
            "remarques": " ".join(remarques),
            "corrections": " ".join(corrections),
            "fichier": str(cible.relative_to(ROOT)),
        }))
    erreurs += [f"{n} : gabarit absent" for n in exos if n not in DOUBLONS and n not in VIDES]
    if erreurs:
        sys.exit("\n".join(erreurs))
    print(f"{section} : {len(lot)} exercices prêts")
    if not appliquer:
        return
    rang = {e["numero"]: i for i, e in enumerate(lire("inventaire.json"))}
    manifeste = lire("manifeste.json") if MANIFESTE.exists() else []
    for source, cible, texte, fiche in lot:
        cible.parent.mkdir(parents=True, exist_ok=True)
        cible.write_text(texte, encoding="utf-8")
        source.unlink()
        manifeste.append(fiche)
    (STAGED / section).rmdir()
    # Les exercices propres à l'édition de 2013 (« 28.1 (2013) ») suivent ceux de leur chapitre.
    fin = {n.split(".")[0]: i for n, i in rang.items()}
    manifeste.sort(key=lambda m: rang.get(m["exercice"], fin[m["exercice"].split(".")[0]] + 0.5))
    MANIFESTE.write_text(json.dumps(manifeste, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"intégrés ; manifeste : {len(manifeste)} exercices sur {len(rang)}")


if __name__ == "__main__":
    if len(sys.argv) < 3 or sys.argv[1] not in ("preparer", "integrer"):
        sys.exit(__doc__)
    if sys.argv[1] == "preparer":
        preparer(sys.argv[2])
    else:
        integrer(sys.argv[2], "--apply" in sys.argv[3:])

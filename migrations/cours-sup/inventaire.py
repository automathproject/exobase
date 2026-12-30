#!/usr/bin/env python3
"""Inventaire des exercices du « Cours de Mathématiques Sup » (PDF du 16-9-2010).

Usage :
    python3 -I migrations/cours-sup/inventaire.py [--pdf chemin.pdf]

Repère dans le PDF, par la position et la taille des mots (pdftotext -bbox),
les titres de section, les en-têtes « Exercice n.m », les cœurs de difficulté,
les « Indication » et les « Solution », puis écrit inventaire.json : un objet
par exercice, dans l'ordre du livre. Aucun texte d'énoncé n'y est recopié.
"""

from __future__ import annotations

import argparse
import collections
import html
import json
import re
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PDF = ROOT / "sources" / "raw" / "cours-sup" / "livre-2010-09-16.pdf"
SORTIE = Path(__file__).with_name("inventaire.json")
PREMIERE, DERNIERE, PAS = 18, 1232, 60  # avant : table des matières

MOT = re.compile(
    r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">(.*?)</word>'
)
NUMERO = re.compile(r"\d{1,2}\.\d{1,3}")
SECTION = re.compile(r"(?:\d{1,2}|[A-D])(?:\.\d{1,2}){1,2}")


def lire_tranche(pdf: Path, debut: int) -> list[tuple]:
    fin = min(debut + PAS - 1, DERNIERE)
    xml = subprocess.run(
        ["pdftotext", "-bbox", "-f", str(debut), "-l", str(fin), str(pdf), "-"],
        capture_output=True, text=True, check=True,
    ).stdout
    reperes = []
    for page, bloc in enumerate(xml.split("<page ")[1:], debut):
        mots = [(*map(float, m[:4]), html.unescape(m[4])) for m in MOT.findall(bloc)]
        for x0, y0, x1, y1, mot in mots:
            h = y1 - y0
            milieu = (y0 + y1) / 2

            def ligne() -> list[str]:
                return [m[4] for m in sorted(
                    m for m in mots
                    if abs((m[1] + m[3]) / 2 - milieu) < 5 and m[0] >= x0 - 1)]

            if mot.startswith("Exercice") and not mot.startswith("Exercices") and 95 < x0 < 104:
                reperes.append((page, y0, "EX", ligne()))
            elif mot == "Solution" and x0 < 75:
                reperes.append((page, y0, "SOL", []))
            elif mot.startswith("Indication") and x0 < 110:
                reperes.append((page, y0, "IND", []))
            elif x0 < 62 and h > 9.5 and SECTION.fullmatch(mot):
                reperes.append((page, y0, "SEC", [round(h, 1), *ligne()]))
    return reperes


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--pdf", type=Path, default=PDF)
    pdf = ap.parse_args().pdf
    with ThreadPoolExecutor(8) as pool:
        tranches = pool.map(lambda d: lire_tranche(pdf, d), range(PREMIERE, DERNIERE + 1, PAS))
        reperes = sorted((r for t in tranches for r in t), key=lambda r: r[:2])

    exercices, section, sous_section, courant = [], None, None, None
    for page, y, genre, mots in reperes:
        if courant and genre in ("SEC", "EX"):
            # L'exercice s'arrête au repère suivant ; en haut de page, à la page d'avant.
            courant["page_fin"] = max(courant["page"], page - (y < 75))
        if genre == "SEC":
            titre = " ".join(mots[2:])
            if mots[1].count(".") == 1:
                section, sous_section = (mots[1], titre), None
            else:
                sous_section = (mots[1], titre)
            courant = None
        elif genre == "EX":
            numero = next((m.group() for m in map(NUMERO.search, mots) if m), None)
            if numero is None:  # « Exercice. » dans une phrase du cours (p. 1090)
                continue
            annexe = section[0][0] if section and section[0][0].isalpha() else ""
            courant = {
                "numero": f"{annexe}{numero}",
                "section": " ".join(section or ()),
                "sous_section": " ".join(sous_section or ()),
                "coeurs": sum(m.count("♥") for m in mots),
                "page": page,
                "page_fin": page,
                "y": round(y),
                "corrige": False,
                "indication": False,
            }
            exercices.append(courant)
        elif courant and genre == "SOL":
            courant["corrige"] = True
        elif courant and genre == "IND":
            courant["indication"] = True
    SORTIE.write_text(json.dumps(exercices, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    vus = collections.Counter(e["numero"] for e in exercices)
    print(len(exercices), "exercices ;", sum(e["corrige"] for e in exercices), "corrigés ;",
          sum(e["indication"] for e in exercices), "avec indication")
    print("doublons :", [n for n, k in vus.items() if k > 1])
    par_chapitre = collections.defaultdict(list)
    for e in exercices:
        chap, n = e["numero"].split(".")
        par_chapitre[chap].append(int(n))
    for chap, ns in par_chapitre.items():
        print(chap, len(ns), "manquants", sorted(set(range(1, max(ns) + 1)) - set(ns)))


if __name__ == "__main__":
    main()

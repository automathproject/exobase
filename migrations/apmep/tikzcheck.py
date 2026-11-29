"""Compile tikz/<key>.tex exactly like OpenYourMath (standalone + its preamble, pdflatex) -> tikzpng/<key>.png.
Usage: python3 -I tikzcheck.py <key> [<key>...]   Prints OK or the LaTeX errors."""
import sys, re, subprocess, pathlib, tempfile
HERE = pathlib.Path(__file__).parent
PRE = r"""\documentclass[crop,tikz,border=2pt]{standalone}
\usepackage{pgfplots}
\usepackage{tikz-cd}
\usepackage{circuitikz}
\usepackage{tkz-tab}
\usepackage{amsmath}
\usepackage{amssymb}
\pgfplotsset{compat=1.18}
\usepackage{tikz}
\usetikzlibrary{arrows,shapes,backgrounds,patterns}
\usetikzlibrary{positioning}
\usetikzlibrary{calc}
\usetikzlibrary{arrows.meta}
\usetikzlibrary{fit}
\usetikzlibrary{shapes.geometric}
\usetikzlibrary{decorations.pathmorphing}
\usetikzlibrary{decorations.markings}
\begin{document}
%s
\end{document}
"""
for key in sys.argv[1:]:
    src = (HERE / "tikz" / f"{key}.tex").read_text(encoding="utf-8").strip()
    problems = []
    if not src.startswith(r"\begin{tikzpicture}") or not src.endswith(r"\end{tikzpicture}"):
        problems.append("le fichier doit contenir exactement un environnement tikzpicture, du début à la fin")
    if re.search(r"\\(usetikzlibrary|usepackage|documentclass|newcommand|def)\b", src):
        problems.append("pas de \\usetikzlibrary, \\usepackage, \\newcommand ou \\def dans le fragment")
    with tempfile.TemporaryDirectory() as d:
        (pathlib.Path(d) / "f.tex").write_text(PRE % src, encoding="utf-8")
        r = subprocess.run(["pdflatex", "-interaction=nonstopmode", "-halt-on-error", "f.tex"], cwd=d, capture_output=True, text=True, timeout=120)
        log = (pathlib.Path(d) / "f.log").read_text(errors="replace")
        errs = re.findall(r"^!.*(?:\n.*){0,2}", log, re.M)
        if errs: problems += errs[:3]
        if (pathlib.Path(d) / "f.pdf").exists():
            subprocess.run(["pdftocairo", "-png", "-r", "150", "-singlefile", "f.pdf", str(HERE / "tikzpng" / key)], cwd=d)
    print(f"{key}: " + ("OK -> tikzpng/%s.png" % key if not problems else "PROBLÈME\n  " + "\n  ".join(problems)))

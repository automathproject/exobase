"""Compile each PSTricks figure (figs/<key>.pst.tex) to figs/<key>.png using its source file's preamble."""
import json, re, subprocess, pathlib, shutil, sys
HERE = pathlib.Path(__file__).parent
SRC = pathlib.Path("/home/maxime/Documents/coopmath/mathalea/src/exercicesStatiques/term_a_relire")
rep = json.loads((HERE / "report.json").read_text())
file_of = {p["uuid"]: pathlib.Path(p.get("fichier_mathalea") or p["fichier_source"]).name for p in rep["provenance"]}
SOURCES = HERE / "sources"
work = HERE / "figwork"; work.mkdir(exist_ok=True)
ok = []
only = set(sys.argv[1:])  # clés à rendre (toutes par défaut)
for src in sorted((HERE / "pstricks").glob("*.pst.tex")):
    key = src.name[:-len(".pst.tex")]; uuid = key.split("-")[0]
    name = file_of.get(uuid)
    if name is None: continue  # figure d'un sujet qui n'est plus exporté
    if only and key not in only: continue
    full = ((SOURCES if (SOURCES / name).exists() else SRC) / name).read_text(encoding="utf-8")
    pre, body = full.split(r"\begin{document}", 1)
    pre = re.sub(r"\\usepackage(\[[^\]]*\])?\{(hyperref|fancyhdr)\}", "", pre)
    i = pre.find(r"\hypersetup")
    while i >= 0:
        j = pre.index("{", i); depth = 0
        for k in range(j, len(pre)):
            if pre[k] == "{": depth += 1
            elif pre[k] == "}":
                depth -= 1
                if depth == 0: break
        pre = pre[:i] + pre[k + 1:]; i = pre.find(r"\hypersetup")
    defs = ""
    doc = pre + "\\pagestyle{empty}\n\\begin{document}\n" + defs + "\n" + src.read_text(encoding="utf-8") + "\n\\end{document}\n"
    tex = work / f"{key}.tex"; tex.write_text(doc, encoding="utf-8")
    run = lambda *c: subprocess.run(c, cwd=work, capture_output=True, text=True, timeout=120)
    run("latex", "-interaction=nonstopmode", tex.name)
    run("dvips", "-q", f"{key}.dvi", "-o", f"{key}.ps")
    run("ps2pdf", f"{key}.ps", f"{key}-full.pdf")
    run("pdfcrop", "--margins", "6", f"{key}-full.pdf", f"{key}.pdf")
    r = run("pdftocairo", "-png", "-r", "150", "-singlefile", f"{key}.pdf", str(HERE / "pstricks" / key))
    errs = len(re.findall(r"^!", (work / f"{key}.log").read_text(errors="replace"), re.M))
    print(f"{key}: errors={errs} png={(HERE/'figs'/f'{key}.png').exists()}")

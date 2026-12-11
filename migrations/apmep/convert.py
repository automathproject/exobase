"""Convert the MathALÉA term_a_relire sujets into exobase exercises (source apmep, niveau Terminale).

Usage: python3 -I convert.py [--write]
  without --write: builds everything into scratchpad/exo/out/ only.
Figures: each PSTricks region becomes a key <uuid>-<n>; its TikZ replacement is read from
tikz/<key>.tex (a tikzpicture environment). Missing replacements leave a visible TODO marker.
"""
import re, sys, json, random, string, difflib, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from parse import FILES, SRC, LOT2, strip_comments
from figures import find_regions

HERE = pathlib.Path(__file__).parent
EXOBASE = pathlib.Path("/home/maxime/Documents/COET/git/plateformes/exobase")
OUT_DIR = HERE / "out"
TIKZ_DIR = HERE / "tikz"
QCM_DIR = HERE / "qcm"  # sujets « vrai ou faux, justifier » relus et publiés en qcm (voir README)
FIG_DIR = HERE / "pstricks"
DATE = "2026-11-29"
DATE_LOT2 = "2026-12-01"  # lot 2015-2016 et recueil BacSComplexes2012

# ---------------------------------------------------------------- sujets
FOOT = re.compile(r"\{\\(?:small|footnotesize)\s*\\href\{[^}]*\}\{[^}]*\}(?:\s*·\s*\\href\{[^}]*\}\{[^}]*\})?\}\s*(?:\\par)?")
URL = re.compile(r"\\href\{([^}]*)\}\{([^}]*)\}")

# Recueils APMEP d'énoncés seuls (sans corrigé), gardés dans sources/ : un \section par exercice.
INDEX_FILES = {"BacSComplexes2012.tex": "https://www.apmep.fr/IMG/tex/BacSComplexes2012.tex"}
SOURCES = HERE / "sources"

def sujets_index(name):
    t = (SOURCES / name).read_text(encoding="utf-8")
    body = t.split(r"\begin{document}", 1)[1].split(r"\end{document}")[0]
    body = strip_comments(body.split(r"\aldineleft", 1)[0])  # sans le colophon ni les exercices commentés
    parts = re.split(r"\\section\{\\textbf\{([^{}]*)\}\}", body)
    res = []
    for i in range(1, len(parts), 2):
        title = re.sub(r"\s+", " ", parts[i].replace("--", "-")).strip()
        en = re.sub(r"\\vspace\{[^}]*\}\s*\\hfill\s*\\hyperlink\{[^}]*\}\{Retour au tableau\}", "", parts[i + 1])
        en = re.sub(r"\\hypertarget\{[^}]*\}\{\}|\\newpage", "", en)
        # restes de mise en page du livret : \textbf{\Large \item } (un \item enfermé dans un groupe), \textbf{\Large }
        en = re.sub(r"^\s*(?:\\item\s*)?\\textbf\{\s*\\Large\s*(?:\\item\s*)?\}\s*$", "", en, flags=re.M).replace("\xad", "")
        res.append(dict(file=name, title=title, exo="", enonce=en, corrige="", urls={"recueil": INDEX_FILES[name]}))
    return res

def sujets(name):
    if name in INDEX_FILES: return sujets_index(name)
    t = (SRC / name).read_text(encoding="utf-8")
    body = t.split(r"\begin{document}", 1)[1].split(r"\end{document}")[0]
    parts = re.split(r"\\section\*\{([^}]*)\}", body)
    res = []
    for i in range(1, len(parts), 2):
        title, chunk = parts[i].strip(), parts[i + 1]
        if r"\subsection*{Énoncé}" not in chunk: continue  # page de garde du fichier
        head = chunk.split(r"\subsection*{Énoncé}", 1)[0]
        m = re.match(r"\s*(.*?)\\par", head, re.S)
        exo = m.group(1).strip() if m else ""
        if " --- " in title: title, exo = [x.strip() for x in title.split(" --- ", 1)]  # fichiers 2015
        en = chunk.split(r"\subsection*{Énoncé}", 1)[1].split(r"\subsection*{Corrigé}", 1)[0]
        co = chunk.split(r"\subsection*{Corrigé}", 1)[1]
        urls = {}
        for f in FOOT.finditer(en + co):
            for u, lbl in URL.findall(f.group(0)):
                if "sujet" in lbl: urls["sujet"] = u
                elif "orrigé" in lbl: urls["corrige"] = u
                else: urls["annales"] = u
        en, co = FOOT.sub("", en), FOOT.sub("", co)
        res.append(dict(file=name, title=title, exo=exo, enonce=en, corrige=co, urls=urls))
    return res

# ---------------------------------------------------------------- brace helpers
def match_brace(s, i, o="{", c="}"):
    depth = 0; j = i
    while j < len(s):
        ch = s[j]
        if ch == "\\": j += 2; continue
        if ch == o: depth += 1
        elif ch == c:
            depth -= 1
            if depth == 0: return j + 1
        j += 1
    raise ValueError("unbalanced at %d: %r" % (i, s[i:i + 60]))

def replace_cmd(s, name, nargs, fn, opt=False):
    """Replace \\name[opt]{a1}...{an} by fn(args)."""
    pat = re.compile(r"\\" + name + r"(?![A-Za-z])")
    out, pos = [], 0
    while True:
        m = pat.search(s, pos)
        if not m: break
        j = m.end(); args = []
        if opt:
            k = j
            while k < len(s) and s[k] in " \t": k += 1
            if k < len(s) and s[k] == "[": j = match_brace(s, k, "[", "]")
        ok = True
        for _ in range(nargs):
            k = j
            while k < len(s) and s[k] in " \t\n": k += 1
            if k < len(s) and s[k] == "{":
                e = match_brace(s, k); args.append(s[k + 1:e - 1]); j = e
            elif k < len(s) and nargs and re.match(r"[A-Za-z0-9]", s[k]):  # \vect u
                args.append(s[k]); j = k + 1
            else:
                ok = False; break
        if not ok:
            out.append(s[pos:m.end()]); pos = m.end(); continue
        out.append(s[pos:m.start()]); out.append(fn(*args)); pos = j
    out.append(s[pos:])
    return "".join(out)

def env_blocks(s, name):
    """[(start, end, inner_start, inner_end)] of top-level \\begin{name}..\\end{name}."""
    res, depth, start = [], 0, None
    for m in re.finditer(r"\\(begin|end)\{" + re.escape(name) + r"\}", s):
        if m.group(1) == "begin":
            if depth == 0: start, istart = m.start(), m.end()
            depth += 1
        else:
            depth -= 1
            if depth == 0: res.append((start, m.end(), istart, m.start()))
    return res

# ---------------------------------------------------------------- numbers & macros
def numprint(x):
    x = x.strip().replace(" ", "").replace("\\,", "")
    m = re.fullmatch(r"(-?)(\d+)(?:[.,](\d+))?", x)
    if not m: return x
    sign, ip, dp = m.groups()
    if len(ip) > 4:
        ip = re.sub(r"(?<=\d)(?=(\d{3})+$)", r"\\,", ip)
    return sign + ip + ("{,}" + dp if dp else "")

TEXT_OV = lambda *a: r"$\left(\text{O}~;~\overrightarrow{u},~\overrightarrow{v}\right)$"

def expand(t):
    t = re.sub(r"\\(begingroup|endgroup|newpage|clearpage|boldmath|unboldmath|columnbreak|pagebreak)(?![A-Za-z])", "", t)
    t = re.sub(r"\\(?:re)?newcommand\*?\{\\[A-Za-z]+\}(\[\d\])?\{[^{}\n]*(\{[^{}\n]*\}[^{}\n]*)*\}[^\n]*\n?", "", t)
    t = re.sub(r"\\def\\[A-Za-z]+[0-9a-z]*\s*\{[^{}\n]*(\{[^{}\n]*\}[^{}\n]*)*\}[^\n]*\n?", "", t)
    t = t.replace(r"\m2pi", r"~[2\pi]")
    t = re.sub(r"\\\[\s*\\begin\{tabularx\}\{[^{}]*\}\{[^{}]*\}(.*?)\\end\{tabularx\}\s*\\\]",
               lambda m: r"\[\begin{array}{rcl}" + m.group(1).replace("$", "") + r"\end{array}\]", t, flags=re.S)
    t = re.sub(r"\$\s*(\\begin\{tabularx?\}.*?\\end\{tabularx?\})\s*\$", lambda m: m.group(1), t, flags=re.S)
    t = re.sub(r"\\\[\s*(\\begin\{tabularx?\}.*?\\end\{tabularx?\})\s*\\\]", lambda m: m.group(1), t, flags=re.S)
    t = re.sub(r"\\left\\\{\s*\\begin\{tabular\}\{l\}(.*?)\\end\{tabular\}\s*\\right\.",
               lambda m: r"\left\{\begin{array}{l}" + r" \\ ".join(r"\text{%s}" % r.strip() for r in re.split(r"\\\\", m.group(1)) if r.strip()) + r"\end{array}\right.",
               t, flags=re.S)
    t = re.sub(r"\\begin\{array\}\[[tbc]\]", r"\\begin{array}", t)  # KaTeX : pas d'alignement vertical
    t = re.sub(r"\\hspace(\*?)\{(\d+),(\d+)(\w+)\}", r"\\hspace\1{\2.\3\4}", t)
    def no_multicolumn(m):  # KaTeX ne connaît pas \multicolumn dans array : contenu dans la 1re cellule
        return replace_cmd(m.group(0), "multicolumn", 3, lambda n, spec, x: x + " &" * (int(n) - 1) if n.strip().isdigit() else x)
    t = re.sub(r"\\begin\{array\}.*?\\end\{array\}", no_multicolumn, t, flags=re.S)
    def fix_spec(m):
        spec = m.group(2)
        spec = re.sub(r"\*(\d+)\{([^{}]*)\}", lambda r: r.group(2) * int(r.group(1)), spec)
        for _ in range(3): spec = re.sub(r"[!@<>]\{[^{}]*(\{[^{}]*\}[^{}]*)*\}", "", spec)
        spec = re.sub(r"[pmb]\{[^{}]*\}", "l", spec)
        return m.group(1) + "{" + spec + "}"
    t = re.sub(r"(\\begin\{array\})\{((?:[^{}]|\{(?:[^{}]|\{[^{}]*\})*\})*)\}", fix_spec, t)
    t = re.sub(r"\\x(?![A-Za-z])", lambda m: r"\times", t)
    t = replace_cmd(t, "barre", 1, lambda a: r"\overline{%s}" % a.replace(r"\,", "").replace(r"\mathstrut", "").strip())
    t = replace_cmd(t, "abs", 1, lambda a: r"\left|%s\right|" % a)
    t = replace_cmd(t, "norme", 1, lambda a: r"\left\|%s\right\|" % a)
    t = re.sub(r"\\euro(?![A-Za-z])(\{\})?", "€", t)
    t = re.sub(r"\\D(?![A-Za-z])", lambda m: r"\mathbb{D}", t)
    t = re.sub(r"\\strut(?![A-Za-z])", "", t)
    t = re.sub(r"\\textdegree(?![A-Za-z])(\{\})?", "°", t)
    t = replace_cmd(t, "cline", 1, lambda a: "")
    t = replace_cmd(t, "psset", 1, lambda a: "")
    t = replace_cmd(t, "newrgbcolor", 2, lambda a, b: "")
    t = re.sub(r"\\begin\{solution\}|\\end\{solution\}", "", t)
    t = re.sub(r"\\renewcommand\s*\\arraystretch\s*\{[^}]*\}", "", t)
    if INDEX:  # restes de mise en page du livret
        t = re.sub(r"\\vspace\*?\{[^}]*\}|\\hfill(?![A-Za-z])|\\parbox\{[^{}]*\}\{\s*\}", "", t)
        t = re.sub(r"\\fbox\{\s*Annexe[^{}]*\}|\\textbf\{\s*EXERCICE\s*\d+\s*\}", "", t)
    t = replace_cmd(t, "index", 1, lambda a: "")
    t = replace_cmd(t, "nombre", 1, numprint)
    t = re.sub(r"\\degre(?![A-Za-z])(\{\})?", "°", t)
    t = re.sub(r"\\No(?![A-Za-z])(\{\})?", "n°", t)
    for acc, table in (("`", dict(a="à", e="è", u="ù", A="À", E="È")), ("'", dict(e="é", E="É")),
                       ("^", dict(a="â", e="ê", i="î", o="ô", u="û")), ('"', dict(e="ë", i="ï", u="ü"))):
        for k, v in table.items():
            t = re.sub(r"\\" + re.escape(acc) + r"(?:\{\\?" + k + r"\}|\\" + k + r"(?![A-Za-z])|" + k + ")", v, t)
    t = replace_cmd(t, "mat", 1, lambda a: r"\begin{pmatrix}%s\end{pmatrix}" % a)
    t = replace_cmd(t, "syst", 2, lambda a, b: r"\left\{\begin{array}{%s}%s\end{array}\right." % (a, b))
    t = replace_cmd(t, "ofg", 1, lambda a: r"«~%s~»" % a.strip())
    t = replace_cmd(t, "coord", 2, lambda a, b: r"\left(%s\,;\,%s\right)" % (a, b))
    t = re.sub(r"\\subsubsection\*?\{([^{}]*)\}", lambda m: r"\textbf{%s}" % m.group(1), t)
    t = re.sub(r"\\eurologo(?![A-Za-z])(\{\})?", "€", t)
    t = re.sub(r"\\Ouv(?![A-Za-z])", lambda m: TEXT_OV(), t)
    t = re.sub(r"\\Oij(?![A-Za-z])", lambda m: r"$\left(\text{O}~;~\overrightarrow{\imath},~\overrightarrow{\jmath}\right)$", t)
    t = re.sub(r"\\Oijk(?![A-Za-z])", lambda m: r"$\\left(\\text{O}~;~\\overrightarrow{\\imath},~\\overrightarrow{\\jmath},~\\overrightarrow{k}\\right)$", t)
    t = replace_cmd(t, "vectt", 1, lambda a: r"\overrightarrow{\text{%s}}" % a)
    t = replace_cmd(t, "vect", 1, lambda a: r"\overrightarrow{%s}" % a.replace(r"\,", "").replace(r"\mathstrut", "").strip())
    t = replace_cmd(t, "np", 1, numprint)
    t = replace_cmd(t, "numprint", 1, numprint)
    t = replace_cmd(t, "Lim", 3, lambda a, b, c: r"$\displaystyle\lim_{%s\to%s}%s$" % (a, b, c))
    t = replace_cmd(t, "hmod", 1, lambda a: r"\;[%s]" % a)
    t = replace_cmd(t, "surj", 1, lambda a: r"\textbf{%s}" % a)
    t = replace_cmd(t, "textcolor", 2, lambda c, a: a)
    t = replace_cmd(t, "color", 1, lambda c: "")
    t = replace_cmd(t, "wideparen", 1, lambda a: r"\overset{\frown}{%s}" % a)
    t = replace_cmd(t, "cdashline", 1, lambda a: "")
    t = re.sub(r"\\(red|blue)(?![A-Za-z])\s*", "", t)
    simple = {"i": r"\mathrm{i}", "im": r"\mathrm{i}", "e": r"\mathrm{e}", "equi": r"\Longleftrightarrow",
              "imp": r"\Longrightarrow", "ssi": r"\Leftrightarrow", "dc": r"\Longrightarrow", "j": r"\mathrm{j}", "pg": r"\geqslant", "pp": r"\leqslant", "ds": r"\displaystyle",
              "cg": r"\texttt{]}", "cd": r"\texttt{[}", "ca": r"\centering\arraybackslash", "degres": "°"}
    for k, v in simple.items():
        t = re.sub(r"\\" + k + r"(?![A-Za-z])(\{\})?", lambda m, v=v: v + (" " if False else ""), t)
    t = re.sub(r"\\mathrm\{i\}(?=[A-Za-z])", r"\\mathrm{i} ", t)
    t = re.sub(r"\\mathrm\{e\}(?=[A-Za-z])", r"\\mathrm{e} ", t)
    t = re.sub(r"\\og(\{\})?\s*", "«~", t)
    t = re.sub(r"\s*\\fg(\{\})?", "~»", t)
    # list with custom label -> itemize
    t = replace_cmd(t, r"begin\{list\}", 2, lambda a, b: r"\begin{itemize}")
    t = t.replace(r"\end{list}", r"\end{itemize}")
    # \\[-28pt]-style hacks and whitespace
    t = re.sub(r"\n{3,}", "\n\n", t)
    return t.strip()

TRIVIAL = re.compile(r"^(?:\s|~|\\(?:medskip|smallskip|bigskip|par|noindent|hfill|vfill|newline|centering)(?![A-Za-z])|\\(?:vspace|hspace)\*?\{[^}]*\}|\\\\(\[[^\]]*\])?)*$")
CANDIDATS = re.compile(r"^\s*(\\textbf\{|\\textsc\{|\{\\bf\s*)?(Pour les |Commun|Candidats)[^\n]*\n?", re.M)

def is_trivial(t): return bool(TRIVIAL.match(t))

# ---------------------------------------------------------------- structure
ENV = re.compile(r"\\(begin|end)\{([^}]*)\}")

def top_blocks(s):
    blocks = []; pos = 0
    while True:
        m = re.search(r"\\begin\{enumerate\}(\[[^\]]*\])?", s[pos:])
        if not m:
            blocks.append(("text", s[pos:])); break
        start = pos + m.start(); blocks.append(("text", s[pos:start]))
        depth = 0
        for mm in ENV.finditer(s, start):
            if mm.group(2) == "enumerate":
                depth += 1 if mm.group(1) == "begin" else -1
                if depth == 0: end = mm.end(); break
        inner = s[start + len(m.group(0)): end - len(r"\end{enumerate}")]
        blocks.append(("enum", split_items(inner), m.group(1) or ""))
        pos = end
    return [b for b in blocks if not (b[0] == "text" and is_trivial(b[1]))]

def split_items(inner):
    depth = 0; starts = []
    for t in re.finditer(r"\\(begin|end)\{(enumerate|itemize|list|description)\}|\\item(?![A-Za-z])(\[[^\]]*\])?", inner):
        if t.group(0).startswith("\\item"):
            if depth == 0: starts.append(t)
        elif t.group(1) == "begin": depth += 1
        else: depth -= 1
    return [inner[a.end(): b.start() if b else len(inner)] for a, b in zip(starts, starts[1:] + [None])]

def norm(t): return re.sub(r"\s+", " ", re.sub(r"\\(medskip|smallskip|bigskip|par)\b", " ", t)).strip()

FIGKEY = re.compile(r"\\FIGPLACEHOLDER\{([^}]*)\}")
def similar_inside(c, e_all):
    """Fraction of c (normalized) found as matching blocks inside e_all."""
    if set(FIGKEY.findall(c)) - set(FIGKEY.findall(e_all)): return 0.0
    c, e = norm(c), norm(e_all)
    if not c: return 1.0
    sm = difflib.SequenceMatcher(None, c, e, autojunk=False)
    return sum(b.size for b in sm.get_matching_blocks()) / len(c)

def env_balanced(t):
    stack = []
    for m in ENV.finditer(t):
        if m.group(1) == "begin": stack.append(m.group(2))
        elif not stack or stack.pop() != m.group(2): return False
    return not stack

def strip_restated(c, e):
    """Remove from corrigé text c a leading restatement of énoncé text e."""
    if r"\begin{solution}" in c:
        sols = [c[a:b] for _, _, a, b in env_blocks(c, "solution")]
        return "\n\n".join(x.strip() for x in sols)
    ne = e.strip()
    if len(norm(ne)) < 15: return c
    lead = len(c) - len(c.lstrip())
    sm = difflib.SequenceMatcher(None, ne, c, autojunk=False)
    blocks = [b for b in sm.get_matching_blocks() if b.size > 0]
    if not blocks or blocks[0].b > lead + 5 or blocks[0].a > 5: return c
    span = [b for b in blocks if b.b <= blocks[0].b + len(ne) * 1.2 + 10]
    covered = sum(b.size for b in span)
    if covered / len(ne) < 0.9: return c
    cut = max(b.b + b.size for b in span)
    unmatched = cut - sum(min(b.b + b.size, cut) - b.b for b in span if b.b < cut)
    if unmatched > max(8, 0.08 * cut): return c
    if set(FIGKEY.findall(c[:cut])) - set(FIGKEY.findall(e)): return c
    rest = c[cut:]
    if not env_balanced(rest) or not env_balanced(c[:cut]): return c
    if len(re.findall(r"(?<!\\)\$", c[:cut])) % 2: return c
    return re.sub(r"^\s*[:;,.]\s*", "", rest)

def nested(item):
    """split an item into (stem, enum_items or None, tail) when it holds exactly one nested enumerate."""
    blocks = env_blocks(item, "enumerate")
    if len(blocks) != 1: return item, None, ""
    a, b, ia, ib = blocks[0]
    inner = item[ia:ib]
    inner = re.sub(r"^\s*\[[^\]]*\]", "", inner)
    return item[:a], split_items(inner), item[b:]

class Builder:
    def __init__(self): self.lines = []
    def add(self, s): self.lines.append(s)

EDGE = r"(?:\s|\\(?:medskip|smallskip|bigskip|par|noindent)(?![A-Za-z])|\\vspace\*?\{[^}]*\})"
def block(cmd, body, indent=""):
    body = re.sub(r"^" + EDGE + "+", "", body); body = re.sub(EDGE + "+$", "", body).strip()
    if not body or is_trivial(body): return None
    return f"{indent}\\{cmd}{{{body}}}"

def emit_items(eitems, citems, b, depth=1):
    ind = "  " * depth
    flat = all(nested(e)[1] is None for e in eitems)
    if flat and all(is_trivial(expand(strip_restated(c, e))) for e, c in zip(eitems, citems)):
        # descriptive list of the statement (no answer behind any item): keep it as text
        body = "\\begin{itemize}\n" + "\n".join("\\item " + expand(e).strip() for e in eitems) + "\n\\end{itemize}"
        b.add(ind[:-2] + block("texte", body)); return
    b.add(ind[:-2] + r"\begin{enumerate}")
    for k, (ei, ci) in enumerate(zip(eitems, citems)):
        es, ek, et = nested(ei); cs, ck, ct = nested(ci)
        if ek is not None and ck is not None and len(ek) == len(ck):
            stem_q = expand(es); stem_r = expand(strip_restated(cs, es))
            pre = None
            if not is_trivial(stem_q):
                b.add(f"{ind}\\item {block('question', stem_q)}")
                r = block("reponse", stem_r, ind)
                if r: b.add(r)
            else:
                b.add(f"{ind}\\item")
                if not is_trivial(stem_r): pre = stem_r
            sub_c = list(ck)
            if pre: sub_c[0] = pre + "\n\n" + sub_c[0]
            if ct.strip() and not is_trivial(expand(ct)): sub_c[-1] = sub_c[-1] + "\n\n" + ct
            sub_e = list(ek)
            if et.strip() and not is_trivial(expand(et)): sub_e[-1] = sub_e[-1] + "\n\n" + et
            emit_items(sub_e, sub_c, b, depth + 1)
        else:
            q = expand(ei); r = expand(strip_restated(ci, ei))
            if is_trivial(q): q = "Traiter cette question."
            b.add(f"{ind}\\item {block('question', q)}")
            rb = block("reponse", r, ind)
            if rb: b.add(rb)
    b.add(ind[:-2] + r"\end{enumerate}")

# ---------------------------------------------------------------- balisage fin (lot 2015-2016)
# Les sujets du lot 2 passent par un découpage plus fin : un énoncé de question est coupé en
# paragraphes, le contexte (sans consigne) part dans \texte, une « question chapeau » sans consigne
# devient un \texte, et les paragraphes d'une réponse qui recopient l'énoncé sont retirés.
STRUCT = False
INDEX = False  # recueil d'énoncés seuls : règles de découpage supplémentaires
QVERB = (r"(?:Déterminer|Montrer|Démontrer|Calculer|Justifier|Exprimer|Donner|En déduire|Résoudre|Vérifier|"
         r"Placer|Construire|[ÉE]tablir|Prouver|Conjecturer|Interpréter|Compléter|Recopier|[ÉE]crire|Expliquer|"
         r"Préciser|Tracer|Représenter|[ÉE]tudier|Trouver|Décoder|Coder|Crypter|Décrypter|Chiffrer|Déchiffrer|"
         r"Proposer|Indiquer|Dresser|Traduire|Utiliser|Identifier|Comparer|[ÉE]noncer|Factoriser|Développer|"
         r"Simplifier|Discuter|Encadrer|Choisir|Retrouver|Conclure|Lister|Citer|Reproduire|Associer|Décrire|"
         r"Illustrer|Modifier|Effectuer|Exécuter|Tester|Appliquer|Faire|Déduire|Quel|Quelle|Quels|Quelles|Que |Qu'|"
         r"Combien|Pourquoi|Comment|Existe-t-il|Peut-on|Est-il|Est-elle|Sont-ils|Sont-elles|Cet algorithme)")
QSTART = re.compile(r"(?:^\s*|[.:;!?]\s+|\n\s*|\\item(?:\[[^\]]*\])?\s*|\}\s*)" + QVERB)
CONTEXT_START = re.compile(r"^\s*(?:\\(?:textbf|emph)\{\s*)?(?:Dans (?:toute )?la suite|Pour (?:toute )?la suite|"
                           r"On admet|On suppose|On pose|On note|On considère|On définit|On appelle|On rappelle|On munit|On désigne|On cherche|Le plan |Dans le plan |"
                           r"Soit |Soient |Généralisation|Partie )")
HEADING = re.compile(r"^\s*(?:\\textbf\{|\{\\bf\s*|\\subsubsection\*?\{)?\s*Partie\s+[A-Z0-9][^\n]{0,90}?\}?\s*(?:\\par|\\medskip|\\smallskip|\s)*$")

def strip_math(t):
    t = re.sub(r"\\\[.*?\\\]|\$\$.*?\$\$|\\\(.*?\\\)", " ", t, flags=re.S)
    return re.sub(r"(?<!\\)\$.*?(?<!\\)\$", " ", t, flags=re.S)

QLOWER = re.compile(r"[,:;]\}?\s*(?:chiffrer|utiliser|déduire|écrire|déterminer|montrer|démontrer|calculer|justifier|exprimer|donner|en déduire|résoudre|"
                    r"vérifier|construire|trouver|placer|décoder|coder|tracer|établir)\b")

def is_question(t):
    # un tableau, un algorithme ou une figure sont des données, pas une consigne
    u = re.sub(r"\\begin\{(tabularx?|array|pspicture\*?|tikzpicture)\}.*?\\end\{\1\}", " ", t, flags=re.S)
    u = strip_math(u)
    return "?" in u or bool(QSTART.search(u)) or bool(QLOWER.search(u))

def balanced_chunk(t):
    if not env_balanced(t): return False
    depth = 0; i = 0
    while i < len(t):
        if t[i] == "\\": i += 2; continue
        depth += {"{": 1, "}": -1}.get(t[i], 0); i += 1
    if depth: return False
    if t.count(r"\[") != t.count(r"\]"): return False
    return len(re.findall(r"(?<!\\)\$", t)) % 2 == 0

def paragraphs(t):
    out, cur = [], ""
    for p in re.split(r"\n[ \t]*\n", t):
        cur = p if not cur else cur + "\n\n" + p
        if balanced_chunk(cur): out.append(cur); cur = ""
    if cur: out.append(cur)
    return [p for p in out if not is_trivial(p)]

def split_question(t):
    """(contexte avant, consigne, contexte après) ; consigne None si aucun paragraphe n'en contient."""
    ps = paragraphs(t)
    qi = [i for i, p in enumerate(ps) if is_question(p)]
    if not qi: return t, None, ""
    a, z = qi[0], qi[-1]
    if INDEX and CONTEXT_START.match(ps[a]):
        # « On note A et B … . Placer ces points … » : la définition part dans le contexte
        for m in re.finditer(r"(?:(?<=[.!?])|(?<=\\\]))\s+(?=" + QVERB + ")", ps[a]):
            head = ps[a][:m.start()]
            if balanced_chunk(head) and not is_question(head):
                ps = ps[:a] + [head, ps[a][m.end():]] + ps[a + 1:]
                a += 1; z += 1
                break
    if INDEX:
        # contexte coupé au milieu d'une phrase (« … où », « On pose ») : il appartient à la consigne
        while a > 0 and not re.search(r"[.:;!?]\s*(?:\$|\\\]|\})?\s*$", ps[a - 1].rstrip()):
            a -= 1
        # « … Dans toute la suite, M est différent de Ω. » en fin de consigne : contexte des questions suivantes
        m = re.search(r"(?<=[.!?])\s+(?=(?:Dans (?:toute )?la suite|Pour (?:toute )?la suite|Dans la suite))", ps[z])
        if m and balanced_chunk(ps[z][:m.start()]):
            ps = ps[:z] + [ps[z][:m.start()], ps[z][m.end():]] + ps[z + 1:]
    post = ps[z + 1:]
    keep = []
    while post and not CONTEXT_START.match(post[0]) and not re.search(r"\bon admet\b", strip_math(post[0]), re.I) \
            and not (INDEX and (re.fullmatch(r"\s*\\textbf\{[^{}]*\}\s*", post[0]) or re.match(r"\s*(Dans (toute )?la suite|Pour (toute )?la suite)", post[0]))):  # formule ou suite de la consigne
        keep.append(post.pop(0))
    return "\n\n".join(ps[:a]), "\n\n".join(ps[a:z + 1] + keep), "\n\n".join(post)

def copied_from(c, e, min_block=12):
    """Part de c (normalisé) retrouvée dans e par blocs d'au moins min_block caractères consécutifs."""
    c, e = norm(c), norm(e)
    if not c: return 1.0
    sm = difflib.SequenceMatcher(None, c, e, autojunk=False)
    return sum(b.size for b in sm.get_matching_blocks() if b.size >= min_block) / len(c)

def clean_reponse(r, e_all):
    """Retire de la réponse les paragraphes de tête qui recopient l'énoncé et les titres de partie."""
    r = re.sub(r"\\(?:begingroup|endgroup)(?![A-Za-z])", "", r)
    r = re.sub(r"^\s*(?:\\textbf\{|\{\\bf\s*|\\subsubsection\*?\{)\s*Partie\s+[A-Z0-9][^{}\n]{0,90}\}\s*(?:\\par|\\medskip|\\smallskip)?\s*", "", r)
    ps = paragraphs(r)
    while ps and (HEADING.match(ps[0]) or (not FIGKEY.search(ps[0]) and copied_from(ps[0], e_all) > 0.9)):
        ps.pop(0)
    while ps and HEADING.match(ps[-1]): ps.pop()
    # rappel d'une hypothèse de l'énoncé pour la suite (« On admet que… ») recopié en fin de réponse
    while ps and re.search(r"\bon admet\b", ps[-1], re.I) and copied_from(ps[-1], e_all) > 0.9: ps.pop()
    r = "\n\n".join(ps)
    return re.sub(r"(?:\s|\\par\b|\\(?:medskip|smallskip|bigskip)\b)*(?:\\textbf\{|\{\\bf\s*|\\subsubsection\*?\{)\s*Partie\s+[A-Z0-9][^{}\n]{0,90}\}(?:\s|\\par\b|\\(?:medskip|smallskip|bigskip)\b)*$", "", r)

PART_LINE = re.compile(r"^\s*(?:\\textbf\{|\{\\bf\s*|\\subsubsection\*?\{)\s*Partie\s+[A-Z0-9][^\n]*$", re.M)

def split_parts(t):
    """Coupe un texte aux titres « Partie X » ; chaque morceau garde son titre."""
    starts = [m.start() for m in PART_LINE.finditer(t)]
    if len(starts) < 2: return [t]
    chunks = [t[:starts[0]]] if not is_trivial(t[:starts[0]]) else []
    if chunks: return [t]  # du texte avant le premier titre : on ne découpe pas
    return [t[a:b] for a, b in zip(starts, starts[1:] + [len(t)])]

def emit_items2(eitems, citems, b, e_all, depth=1):
    """Variante fine d'emit_items. Renvoie le contexte resté en fin de liste (à placer après elle)."""
    ind = "  " * depth
    flat = all(nested(e)[1] is None for e in eitems)
    if flat and all(is_trivial(expand(clean_reponse(strip_restated(c, e), e_all))) for e, c in zip(eitems, citems)):
        body = "\\begin{itemize}\n" + "\n".join("\\item " + expand(e).strip() for e in eitems) + "\n\\end{itemize}"
        b.add(ind[:-2] + block("texte", body)); return ""
    b.add(ind[:-2] + r"\begin{enumerate}")
    carry = ""
    for ei, ci in zip(eitems, citems):
        es, ek, et = nested(ei); cs, ck, ct = nested(ci)
        b.add(f"{ind}\\item")
        if carry:
            b.add(block("texte", expand(carry), ind)); carry = ""
        if ek is not None and ck is not None and len(ek) == len(ck):
            pre_ctx, q, post_ctx = split_question(es)
            stem_r = clean_reponse(strip_restated(cs, es), e_all)
            first_sub = None
            if q is None:  # question chapeau : du contexte seulement
                tb = block("texte", expand(es), ind)
                if tb: b.add(tb)
                if not is_trivial(expand(stem_r)): first_sub = stem_r
            else:
                for cmd, body in (("texte", pre_ctx), ("question", q)):
                    x = block(cmd, expand(body), ind)
                    if x: b.add(x)
                r = block("reponse", expand(stem_r), ind)
                if r: b.add(r)
                x = block("texte", expand(post_ctx), ind)
                if x: b.add(x)
            sub_c = list(ck); sub_e = list(ek)
            if first_sub: sub_c[0] = first_sub + "\n\n" + sub_c[0]
            if ct.strip() and not is_trivial(expand(ct)): sub_c[-1] += "\n\n" + ct
            if et.strip() and not is_trivial(expand(et)): sub_e[-1] += "\n\n" + et
            left = emit_items2(sub_e, sub_c, b, e_all, depth + 1)
            if left: carry = left
        else:
            pre_ctx, q, post_ctx = split_question(ei)
            if q is None: pre_ctx, q, post_ctx = "", ei, ""
            r = expand(clean_reponse(strip_restated(ci, ei), e_all))
            x = block("texte", expand(pre_ctx), ind)
            if x: b.add(x)
            qq = expand(q)
            if is_trivial(qq): qq = "Traiter cette question."
            b.add(block("question", qq, ind))
            rb = block("reponse", r, ind)
            if rb: b.add(rb)
            carry = post_ctx
    b.add(ind[:-2] + r"\end{enumerate}")
    return carry

def build_contenu2(s, E, C, e_enums, c_enums):
    r"""Assemblage fin : un texte de l'énoncé qui pose une question devient \question + \reponse,
    la réponse étant le texte du corrigé placé au même endroit (entre les mêmes listes)."""
    e_all = s["enonce"]
    e_text_all = "\n".join(x[1] for x in E if x[0] == "text") + "\n" + s["enonce"]
    c_items = [list(x[1]) for x in c_enums]
    c_gap = {}; k = 0
    for x in C:
        if x[0] == "enum": k += 1; continue
        txt = CANDIDATS.sub("", x[1])
        if is_trivial(expand(txt)) or similar_inside(txt, e_text_all) > 0.85: continue
        c_gap.setdefault(k, []).append(txt)
    e_gap_q = set(); k = 0
    for x in E:
        if x[0] == "enum": k += 1
        elif split_question(CANDIDATS.sub("", x[1]))[1] is not None and c_gap.get(k): e_gap_q.add(k)
    for g, txts in c_gap.items():  # corrigé d'un texte sans question : rattaché à la réponse voisine
        if g in e_gap_q: continue
        if g == 0 and c_items: c_items[0][0] = "\n\n".join(txts) + "\n\n" + c_items[0][0]
        elif g > 0: c_items[g - 1][-1] += "\n\n" + "\n\n".join(txts)
    b = Builder(); k = 0; carry = ""
    for x in E:
        if x[0] == "text":
            t = CANDIDATS.sub("", x[1])
            if carry: t = carry + "\n\n" + t; carry = ""
            ep, cp = split_parts(t), split_parts("\n\n".join(c_gap.get(k, [])))
            if k in e_gap_q and len(ep) > 1 and len(ep) == len(cp):
                # plusieurs parties sans liste (« Partie B », « Partie C ») : chacune avec sa réponse
                for et_, ct_ in zip(ep, cp):
                    pre, q, post = split_question(et_)
                    if q is None:
                        bb = block("texte", expand(et_))
                        if bb: b.add(bb)
                        continue
                    for cmd, body in (("texte", pre), ("question", q)):
                        bb = block(cmd, expand(body))
                        if bb: b.add(bb)
                    r = block("reponse", expand(clean_reponse(ct_, e_all)))
                    if r: b.add(r)
                    bb = block("texte", expand(post))
                    if bb: b.add(bb)
            elif k in e_gap_q:
                pre, q, post = split_question(t)
                for cmd, body in (("texte", pre), ("question", q)):
                    bb = block(cmd, expand(body))
                    if bb: b.add(bb)
                r = block("reponse", expand(clean_reponse("\n\n".join(c_gap[k]), e_all)))
                if r: b.add(r)
                bb = block("texte", expand(post))
                if bb: b.add(bb)
            else:
                tb = block("texte", expand(t))
                if tb: b.add(tb)
        else:
            if carry:
                tb = block("texte", expand(carry))
                if tb: b.add(tb)
                carry = ""
            carry = emit_items2(x[1], c_items[k], b, e_all); k += 1
    if carry:
        tb = block("texte", expand(carry))
        if tb: b.add(tb)
    return "\n".join(b.lines), "questions appariées"

def emit_enonce(eitems, b, depth=1, force_q=False):
    r"""Liste de l'énoncé sans corrigé : consignes en \question, contexte en \texte."""
    ind = "  " * depth
    force_q = force_q or any(re.search(r"\\textbf\{\s*(?:Affirmation|Proposition)", e) for e in eitems)
    if not force_q and all(nested(e)[1] is None and split_question(e)[1] is None for e in eitems):
        body = "\\begin{itemize}\n" + "\n".join("\\item " + expand(e).strip() for e in eitems) + "\n\\end{itemize}"
        b.add(ind[:-2] + block("texte", body)); return ""
    b.add(ind[:-2] + r"\begin{enumerate}")
    carry = ""
    for ei in eitems:
        es, ek, et = nested(ei)
        b.add(f"{ind}\\item")
        if carry:
            b.add(block("texte", expand(carry), ind)); carry = ""
        if ek is not None:
            pre, q, post = split_question(es)
            if q is None: pre, q, post = es, "", ""
            for cmd, body in (("texte", pre), ("question", q), ("texte", post)):
                x = block(cmd, expand(body), ind)
                if x: b.add(x)
            sub = list(ek)
            if et.strip() and not is_trivial(expand(et)): sub[-1] += "\n\n" + et
            carry = emit_enonce(sub, b, depth + 1, force_q=bool(q) and q.rstrip().endswith(":"))
        else:
            pre, q, post = split_question(ei)
            if q is None and not force_q and CONTEXT_START.match(ei):  # donnée de l'énoncé, pas une consigne
                x = block("texte", expand(ei), ind)
                if x: b.add(x)
                continue
            if q is None: pre, q, post = "", ei, ""
            for cmd, body in (("texte", pre), ("question", q)):
                x = block(cmd, expand(body), ind)
                if x: b.add(x)
            carry = post
    b.add(ind[:-2] + r"\end{enumerate}")
    return carry

VF_LIST = re.compile(r"\\begin\{itemize\}(.*?)\\end\{itemize\}", re.S)

def build_contenu_enonce(s):
    b = Builder(); carry = ""; vf_ctx = False
    for x in top_blocks(s["enonce"]):
        if x[0] == "text":
            t = (carry + "\n\n" if carry else "") + x[1]; carry = ""
            m = VF_LIST.search(t)
            if m and re.search(r"vraies? ou fausses?|vrai ou faux", t[:m.start()], re.I):
                # propositions à déclarer vraies ou fausses : chacune est une question
                bb = block("texte", expand(t[:m.start()]))
                if bb: b.add(bb)
                b.add(r"\begin{enumerate}")
                for it in split_items(m.group(1)):
                    qq = block("question", expand(it), "  ")
                    if qq: b.add("  \\item"); b.add(qq)
                b.add(r"\end{enumerate}")
                bb = block("texte", expand(t[m.end():]))
                if bb: b.add(bb)
                continue
            pre, q, post = split_question(t) if x is not None else (t, None, "")
            if q is None: pre, q, post = t, "", ""
            for cmd, body in (("texte", pre), ("question", q), ("texte", post)):
                bb = block(cmd, expand(body))
                if bb: b.add(bb)
        else:
            if carry:
                bb = block("texte", expand(carry))
                if bb: b.add(bb)
            carry = emit_enonce(x[1], b, force_q=vf_ctx)
        vf_ctx = x[0] == "text" and bool(re.search(r"vraies? ou fausses?|vrai ou faux", x[1], re.I))
    if carry:
        bb = block("texte", expand(carry))
        if bb: b.add(bb)
    return "\n".join(b.lines), "énoncé seul"

def build_contenu(s):
    E = top_blocks(s["enonce"]); C = top_blocks(s["corrige"])
    e_text_all = "\n".join(x[1] for x in E if x[0] == "text") + "\n" + s["enonce"]
    e_enums = [x for x in E if x[0] == "enum"]; c_enums = [x for x in C if x[0] == "enum"]
    b = Builder()
    e_lens, c_lens = [len(x[1]) for x in e_enums], [len(x[1]) for x in c_enums]
    if e_enums and e_lens != c_lens and sum(e_lens) == sum(c_lens):
        # même nombre de questions, découpées autrement (corrigé en plusieurs listes, ou l'inverse) :
        # on remet bout à bout les items du corrigé, puis on les redistribue selon les listes de l'énoncé
        flat, pending = [], []
        for x in C:
            if x[0] == "enum":
                items = list(x[1])
                if pending: items[0] = "\n\n".join(pending) + "\n\n" + items[0]; pending = []
                flat += items
            else:
                txt = CANDIDATS.sub("", x[1])
                if is_trivial(expand(txt)) or similar_inside(txt, e_text_all) > 0.85: continue
                if flat: flat[-1] += "\n\n" + txt
                else: pending.append(txt)
        groups, k = [], 0
        for n in e_lens: groups.append(flat[k:k + n]); k += n
        C = [("enum", g, "") for g in groups]; c_enums = C; c_lens = e_lens
    if not e_enums or e_lens != c_lens:
        q = expand(CANDIDATS.sub("", s["enonce"])); r = expand(s["corrige"])
        r = expand(strip_restated(CANDIDATS.sub("", s["corrige"]), CANDIDATS.sub("", s["enonce"])))
        b.add(block("question", q)); b.add(block("reponse", r) or r"\reponse{Voir le corrigé.}")
        return "\n".join(b.lines), "bloc unique"
    if STRUCT: return build_contenu2(s, E, C, e_enums, c_enums)
    # corrigé texts: keep those not already in the énoncé, attach to neighbouring answers
    c_items = [list(x[1]) for x in c_enums]
    enum_idx = -1; pending = []
    for x in C:
        if x[0] == "enum":
            enum_idx += 1
            if pending:
                c_items[enum_idx][0] = "\n\n".join(pending) + "\n\n" + c_items[enum_idx][0]; pending = []
            continue
        txt = CANDIDATS.sub("", x[1])
        if is_trivial(expand(txt)) or similar_inside(txt, e_text_all) > 0.85: continue
        if enum_idx < 0: pending.append(txt)
        else: c_items[enum_idx][-1] += "\n\n" + txt
    k = 0
    for x in E:
        if x[0] == "text":
            t = expand(CANDIDATS.sub("", x[1]))
            tb = block("texte", t)
            if tb: b.add(tb)
        else:
            emit_items(x[1], c_items[k], b); k += 1
    return "\n".join(b.lines), "questions appariées"

# ---------------------------------------------------------------- figures
def extract_figures(text, uuid, registry, prefix=""):
    """Replace PSTricks regions of text by \\FIGPLACEHOLDER{key}; registry: code->key, key->source."""
    regions = find_regions(text)
    out, pos = [], 0
    for a, b in regions:
        code = text[a:b]
        ctx = [prefix] if prefix else []
        ctx += re.findall(r"^\\def\\[^\n]*", text[:a], re.M)
        for m in re.finditer(r"\\psset\{|\\newrgbcolor\{", text[:a]):
            if any(x <= m.start() < y for x, y in regions): continue
            try:
                e = match_brace(text, m.end() - 1)
                if m.group(0).startswith("\\newrgbcolor"): e = match_brace(text, e)
                ctx.append(text[m.start():e])
            except ValueError: pass
        normcode = re.sub(r"\s+", " ", code).strip()
        key = registry["by_code"].get((uuid, normcode))
        if not key:
            registry["count"][uuid] = registry["count"].get(uuid, 0) + 1
            key = f"{uuid}-{registry['count'][uuid]}"
            registry["by_code"][(uuid, normcode)] = key
            registry["src"][key] = "\n".join(ctx + [code])
        out.append(text[pos:a]); out.append(f"\\FIGPLACEHOLDER{{{key}}}"); pos = b
    out.append(text[pos:])
    return "".join(out)

def insert_figures(t, missing):
    def rep(m):
        key = m.group(1); f = TIKZ_DIR / f"{key}.tex"
        if f.exists():
            return f.read_text(encoding="utf-8").strip()
        missing.add(key)
        return r"\textbf{[Figure à venir : %s]}" % key
    return re.sub(r"\\FIGPLACEHOLDER\{([^}]*)\}", rep, t)

# ---------------------------------------------------------------- merges
# Exercices de spécialité découpés entre deux fichiers MathALÉA (une partie en arithmétique,
# l'autre en matrices) : ils sont réunis en un seul exercice, sous l'UUID de la première partie.
MERGE = {
    ("arithmetique_2016.tex", "Antilles-Guyane 20 juin 2016"): ("matrices_2016.tex", "Antilles-Guyane 20 juin 2016", "Exercice 4 de spécialité"),
    ("arithmetique_2016.tex", "Polynésie 10 juin 2016"): ("matrices_2016.tex", "Polynésie 10 juin 2016", "Exercice 4 de spécialité, propositions 1 à 5"),
    ("arithmetique.tex", "Nouvelle-Calédonie"): ("matrices.tex", "Nouvelle-Calédonie", "Exercice 4 de spécialité, affirmations 1 à 5"),
}

def merged(f, s):
    other = MERGE.get((f, s["title"]))
    if not other: return s, None
    of, ot, exo = other
    o = [x for x in sujets(of) if x["title"] == ot][0]
    s = dict(s, exo=exo, enonce=s["enonce"] + "\n\n" + o["enonce"], corrige=s["corrige"] + "\n\n" + o["corrige"],
             urls={**o["urls"], **s["urls"]})
    return s, o

# ---------------------------------------------------------------- metadata
SHARED = {"Amérique du Nord, 28 mai 2019", "Polynésie, 19 juin 2019", "Asie, 20 juin 2019",
          "Métropole -- La Réunion, 21 juin 2019", "Amérique du Sud, 8 novembre 2019"}
MONTHS = {"janv": "janvier", "fev": "février", "mars": "mars", "avr": "avril", "mai": "mai", "juin": "juin",
          "juil": "juillet", "sept": "septembre", "oct": "octobre", "nov": "novembre", "dec": "décembre"}
MOIS = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre", "novembre", "décembre"]

def lieu(s):
    t = re.sub(r"\s+", " ", s["title"].replace("--", "–")).strip()
    if not re.search(r"\d{4}", t):
        u = s["urls"].get("sujet") or s["urls"].get("corrige") or ""
        m = re.search(r"_(janv|fev|mars|avr|mai|juin|juil|sept|oct|nov|dec)[a-z]*_?(\d{4})", u, re.I)
        if m: t += f", {MONTHS[m.group(1).lower()]} {m.group(2)}"
        else:  # date en chiffres : S_Caledonie_2_12_2020
            m = re.search(r"_(\d{1,2})_(\d{1,2})_(\d{4})(?=[_.])", u)
            if m and 1 <= int(m.group(2)) <= 12:
                t += f", {int(m.group(1))} {MOIS[int(m.group(2)) - 1]} {m.group(3)}"
    return t

KEYS = {
    "Arithmétique dans Z": [
        ("Pgcd, ppcm, algorithme d'Euclide", r"PGCD|Bézout|Gauss|premiers entre eux|Euclide"),
        ("Nombres premiers, nombres premiers entre eux", r"nombre premier|est premier|premiers\b"),
        ("Divisibilité, division euclidienne", r"congru|modulo|\\equiv|division euclidienne|divisible|diviseur")],
    "Nombres complexes": [
        ("Racine carrée, équation du second degré", r"discriminant|\\Delta|équation|racines? carrée"),
        ("Géométrie", r"triangle|cercle|médiatrice|alignés|losange|carré|rectangle|parallélogramme|isocèle|équilatéral"),
        ("Forme cartésienne, forme polaire", r"argument|module|forme exponentielle|forme trigonométrique|forme algébrique"),
        ("Trigonométrie", r"\\cos|\\sin|trigonom")],
    "Matrice": [
        ("Inverse, méthode de Gauss", r"inverse|inversible|\^\{-1\}"),
        ("Propriétés élémentaires, généralités", r"matrice")],
}

def classify(file, s):
    # Les sujets 2019 de SHARED sont des exercices d'arithmétique quand ils viennent des fichiers
    # d'arithmétique ou de matrices ; un exercice de complexes du même sujet reste en complexes.
    if file.startswith("complexes") or "Complexes" in file: chap = "Nombres complexes"
    elif s["title"] in SHARED or file.startswith("arithmetique"): chap = "Arithmétique dans Z"
    else: chap = "Matrice"
    txt = s["enonce"] + s["corrige"]
    scores = [(len(re.findall(p, txt)), name) for name, p in KEYS[chap]]
    best = max(scores)
    return chap, (best[1] if best[0] > 0 else "Autre")

# Sous-chapitres fixés à la main quand les mots-clés ne tranchent pas (« Autre »).
SOUS_CHAPITRE = {"f23C": "Forme cartésienne, forme polaire"}

def theme(file, s, chap):
    th = ["baccalauréat S", "annales APMEP"]
    if "spécialité" in (s["exo"] + s["enonce"][:400]) and "pas suivi" not in s["enonce"][:400]: th.append("spécialité")
    if chap == "Arithmétique dans Z" and re.search(r"matrice", s["enonce"]): th.append("matrices")
    if re.search(r"\bsuite", s["enonce"]): th.append("suites")
    return ", ".join(th)

def new_uuid(existing):
    alphabet = string.ascii_letters + string.digits
    while True:
        u = "".join(random.choice(alphabet) for _ in range(4))
        if u not in existing and u.lower() not in {e.lower() for e in existing}:
            existing.add(u); return u

def existing_uuids():
    ids = set()
    for p in (EXOBASE / "content").rglob("*"):
        if p.suffix in (".tex", ".md", ".json") and len(p.stem) == 4: ids.add(p.stem)
    for p in (EXOBASE / "content" / "exercises").rglob("*.tex"):
        m = re.search(r"\\uuid\{([^}]*)\}", p.read_text(errors="replace"))
        if m: ids.add(m.group(1))
    return ids

# ---------------------------------------------------------------- main
def main(write=False):
    random.seed()
    map_file = HERE / "uuids.json"
    mapping = json.loads(map_file.read_text()) if map_file.exists() else {}
    ids = existing_uuids() | set(mapping.values())
    registry = {"by_code": {}, "count": {}, "src": {}}
    OUT_DIR.mkdir(exist_ok=True); (OUT_DIR / "terminale").mkdir(exist_ok=True); FIG_DIR.mkdir(exist_ok=True)
    report, missing, prov = [], set(), []
    order = ["matrices_2019.tex"] + [f for f in FILES if f != "matrices_2019.tex"] + list(INDEX_FILES)
    seen_body, used_keys = {}, set()
    for f in order:
        for s in sujets(f):
            if f == "arithmetique_2019.tex" and s["title"] in SHARED: continue
            # sujet recopié mot pour mot dans un autre fichier : exporté une seule fois, depuis le premier
            s, part = merged(f, s)
            if part:
                seen_body[re.sub(r"\s+", "", strip_comments(part["enonce"] + part["corrige"]))] = f
            body = re.sub(r"\s+", "", strip_comments(s["enonce"] + s["corrige"]))
            if body in seen_body:
                print(f"  doublon ignoré : {f} | {s['title']} (déjà exporté depuis {seen_body[body]})"); continue
            seen_body[body] = f
            key = f"{f}|{s['title']}"
            if key in used_keys: key += f"|{s['exo']}"  # deux sujets du même centre dans un fichier
            used_keys.add(key)
            if key not in mapping: mapping[key] = new_uuid(ids)
            u = mapping[key]
            s = dict(s)
            en_defs = "\n".join(re.findall(r"^\\def\\[^\n]*", strip_comments(s["enonce"]), re.M))
            s["enonce"] = extract_figures(strip_comments(s["enonce"]), u, registry)
            s["corrige"] = extract_figures(strip_comments(s["corrige"]), u, registry, en_defs)
            global STRUCT, INDEX
            STRUCT = f in LOT2
            INDEX = f in INDEX_FILES
            contenu, mode = build_contenu_enonce(s) if f in INDEX_FILES else build_contenu(s)
            contenu = insert_figures(contenu, missing)
            chap, sous = classify(f, s)
            sous = SOUS_CHAPITRE.get(u, sous)
            exo = s["exo"][0].upper() + s["exo"][1:] if s["exo"] else ""
            titre = f"Bac S – {lieu(s)} – {exo or 'Nombres complexes'}".replace("{", "").replace("}", "")
            meta = [f"\\uuid{{{u}}}", f"\\titre{{{titre}}}", r"\auteur{APMEP}", f"\\datecreate{{{DATE_LOT2 if f in LOT2 or f in INDEX_FILES else DATE}}}",
                    r"\niveau{Terminale}", r"\module{Algèbre}", f"\\chapitre{{{chap}}}", f"\\sousChapitre{{{sous}}}",
                    f"\\theme{{{theme(f, s, chap)}}}", r"\organisation{APMEP}", r"\difficulte{2}"]
            tex = "\n".join(meta) + "\n\n\\contenu{\n" + contenu + "\n}\n"
            (OUT_DIR / "terminale" / f"{u}.tex").write_text(tex, encoding="utf-8")
            report.append((u, f, s["title"], mode))
            src_key = ({"fichier_source": f"migrations/apmep/sources/{f}"} if f in INDEX_FILES
                       else {"fichier_mathalea": f"src/exercicesStatiques/term_a_relire/{f}"})
            prov.append({"uuid": u, **src_key,
                         "sujet": s["title"], "exercice": s["exo"], **{f"url_{k}": v for k, v in s["urls"].items()}})
    map_file.write_text(json.dumps(mapping, ensure_ascii=False, indent=1))
    for k, src in registry["src"].items():
        (FIG_DIR / f"{k}.pst.tex").write_text(src, encoding="utf-8")
    (HERE / "report.json").write_text(json.dumps({"exercises": report, "missing_figures": sorted(missing),
                                                  "provenance": prov}, ensure_ascii=False, indent=1))
    print(f"{len(report)} exercices, {len(registry['src'])} figures, {len(missing)} figures sans TikZ")
    if write:
        qcm_of = set(json.loads((QCM_DIR / "sujets.json").read_text(encoding="utf-8")))
        missing = {k for k in missing if k.split("-")[0] not in qcm_of}  # un qcm ne porte pas de figure
        if missing: sys.exit("refus d'écrire : figures sans TikZ " + " ".join(sorted(missing)))
        dest = EXOBASE / "content" / "exercises" / "apmep" / "terminale"; dest.mkdir(parents=True, exist_ok=True)
        qdest = EXOBASE / "content" / "qcm" / "apmep" / "terminale"; qdest.mkdir(parents=True, exist_ok=True)
        for u, *_ in report:
            if u in qcm_of:
                (dest / f"{u}.tex").unlink(missing_ok=True)
                continue
            (dest / f"{u}.tex").write_text((OUT_DIR / "terminale" / f"{u}.tex").read_text(encoding="utf-8"), encoding="utf-8")
        for old in qdest.glob("*.tex"):
            if old.stem not in qcm_of: old.unlink()  # qcm d'une conversion précédente
        for u in sorted(qcm_of):
            (qdest / f"{u}.tex").write_text((QCM_DIR / f"{u}.tex").read_text(encoding="utf-8"), encoding="utf-8")
        for p in prov:
            p["type"] = "qcm" if p["uuid"] in qcm_of else "exercice"
        manifest = {
            "source": "APMEP — annales du baccalauréat S, via MathALÉA",
            "url": "https://www.apmep.fr/-Annales-Bac-Brevet-BTS-",
            "format_source": "LaTeX APMEP repris dans MathALÉA (src/exercicesStatiques/term_a_relire, branche Maxime-Term-TexARelire), et recueil APMEP BacSComplexes2012.tex gardé dans migrations/apmep/sources",
            "transformation": "conversion vers le format exobase : questions et réponses appariées, macros développées, figures PSTricks redessinées en TikZ",
            "exercices": len(report) - len(qcm_of),
            "qcm": len(qcm_of),
            "datecreate": DATE,
            "niveau": "Terminale",
            "notes": "Sujets de bac S 2015 à 2020 (complexes, arithmétique et matrices de spécialité), en deux lots : 2017-2020 le 29 novembre 2026, 2015-2016 le 1er décembre 2026 (champ datecreate de chaque contenu). S'y ajoutent les exercices de complexes de 1999 à 2012 du recueil APMEP BacSComplexes2012.tex (énoncés seuls, sans corrigé ; champ fichier_source) ; ses QCM et vrai/faux sont publiés en qcm avec des réponses établies et vérifiées pour l'export. Un sujet recopié dans deux fichiers MathALÉA n'est exporté qu'une fois. Deux exercices de spécialité 2016 découpés entre arithmetique_2016.tex et matrices_2016.tex (Antilles-Guyane 20 juin, Polynésie 10 juin) sont réunis en un seul contenu. Les énoncés et corrigés ont été relus et corrigés dans MathALÉA avant l'export. Les sujets « vrai ou faux, justifier » sont publiés en qcm vrai/faux (une série ordonnée par sujet, sous le même UUID) au lieu d'un exercice : champ type de chaque entrée.",
            "fichiers": prov,
        }
        (EXOBASE / "content" / "provenance" / "apmep.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"écrit : {len(report) - len(qcm_of)} exercices dans {dest}, "
              f"{len(qcm_of)} qcm dans {qdest} et content/provenance/apmep.json")
    for r in report:
        if r[3] != "questions appariées": print("  bloc unique :", r)

if __name__ == "__main__":
    main("--write" in sys.argv)

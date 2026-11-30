"""Convert the MathALÉA term_a_relire sujets into exobase exercises (source apmep, niveau Terminale).

Usage: python3 -I convert.py [--write]
  without --write: builds everything into scratchpad/exo/out/ only.
Figures: each PSTricks region becomes a key <uuid>-<n>; its TikZ replacement is read from
tikz/<key>.tex (a tikzpicture environment). Missing replacements leave a visible TODO marker.
"""
import re, sys, json, random, string, difflib, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from parse import FILES, SRC, strip_comments
from figures import find_regions

HERE = pathlib.Path(__file__).parent
EXOBASE = pathlib.Path("/home/maxime/Documents/COET/git/plateformes/exobase")
OUT_DIR = HERE / "out"
TIKZ_DIR = HERE / "tikz"
QCM_DIR = HERE / "qcm"  # sujets « vrai ou faux, justifier » relus et publiés en qcm (voir README)
FIG_DIR = HERE / "pstricks"
DATE = "2026-11-29"

# ---------------------------------------------------------------- sujets
FOOT = re.compile(r"\{\\(?:small|footnotesize)\s*\\href\{[^}]*\}\{[^}]*\}(?:\s*·\s*\\href\{[^}]*\}\{[^}]*\})?\}\s*(?:\\par)?")
URL = re.compile(r"\\href\{([^}]*)\}\{([^}]*)\}")

def sujets(name):
    t = (SRC / name).read_text(encoding="utf-8")
    body = t.split(r"\begin{document}", 1)[1].split(r"\end{document}")[0]
    parts = re.split(r"\\section\*\{([^}]*)\}", body)
    res = []
    for i in range(1, len(parts), 2):
        title, chunk = parts[i].strip(), parts[i + 1]
        m = re.match(r"\s*(.*?)\\par", chunk, re.S)
        exo = m.group(1).strip() if m else ""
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
    t = re.sub(r"\\(begingroup|endgroup|newpage|clearpage|boldmath|unboldmath|columnbreak)(?![A-Za-z])", "", t)
    t = re.sub(r"\\(?:re)?newcommand\*?\{\\[A-Za-z]+\}(\[\d\])?\{[^{}\n]*(\{[^{}\n]*\}[^{}\n]*)*\}[^\n]*\n?", "", t)
    t = re.sub(r"\\def\\[A-Za-z]+[0-9a-z]*\s*\{[^{}\n]*(\{[^{}\n]*\}[^{}\n]*)*\}[^\n]*\n?", "", t)
    t = t.replace(r"\m2pi", r"~[2\pi]")
    t = re.sub(r"\\\[\s*\\begin\{tabularx\}\{[^{}]*\}\{[^{}]*\}(.*?)\\end\{tabularx\}\s*\\\]",
               lambda m: r"\[\begin{array}{rcl}" + m.group(1).replace("$", "") + r"\end{array}\]", t, flags=re.S)
    t = re.sub(r"\$\s*(\\begin\{tabularx?\}.*?\\end\{tabularx?\})\s*\$", lambda m: m.group(1), t, flags=re.S)
    t = re.sub(r"\\left\\\{\s*\\begin\{tabular\}\{l\}(.*?)\\end\{tabular\}\s*\\right\.",
               lambda m: r"\left\{\begin{array}{l}" + r" \\ ".join(r"\text{%s}" % r.strip() for r in re.split(r"\\\\", m.group(1)) if r.strip()) + r"\end{array}\right.",
               t, flags=re.S)
    def fix_spec(m):
        spec = m.group(2)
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
              "imp": r"\Longrightarrow", "pg": r"\geqslant", "pp": r"\leqslant", "ds": r"\displaystyle",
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

def build_contenu(s):
    E = top_blocks(s["enonce"]); C = top_blocks(s["corrige"])
    e_text_all = "\n".join(x[1] for x in E if x[0] == "text") + "\n" + s["enonce"]
    e_enums = [x for x in E if x[0] == "enum"]; c_enums = [x for x in C if x[0] == "enum"]
    b = Builder()
    if not e_enums or [len(x[1]) for x in e_enums] != [len(x[1]) for x in c_enums]:
        q = expand(CANDIDATS.sub("", s["enonce"])); r = expand(s["corrige"])
        r = expand(strip_restated(CANDIDATS.sub("", s["corrige"]), CANDIDATS.sub("", s["enonce"])))
        b.add(block("question", q)); b.add(block("reponse", r) or r"\reponse{Voir le corrigé.}")
        return "\n".join(b.lines), "bloc unique"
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

# ---------------------------------------------------------------- metadata
SHARED = {"Amérique du Nord, 28 mai 2019", "Polynésie, 19 juin 2019", "Asie, 20 juin 2019",
          "Métropole -- La Réunion, 21 juin 2019", "Amérique du Sud, 8 novembre 2019"}
MONTHS = {"janv": "janvier", "fev": "février", "mars": "mars", "avr": "avril", "mai": "mai", "juin": "juin",
          "juil": "juillet", "sept": "septembre", "oct": "octobre", "nov": "novembre", "dec": "décembre"}

def lieu(s):
    t = re.sub(r"\s+", " ", s["title"].replace("--", "–")).strip()
    if not re.search(r"\d{4}", t):
        u = s["urls"].get("sujet") or s["urls"].get("corrige") or ""
        m = re.search(r"_(janv|fev|mars|avr|mai|juin|juil|sept|oct|nov|dec)[a-z]*_?(\d{4})", u, re.I)
        if m: t += f", {MONTHS[m.group(1).lower()]} {m.group(2)}"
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
    if file.startswith("complexes"): chap = "Nombres complexes"
    elif s["title"] in SHARED or file.startswith("arithmetique"): chap = "Arithmétique dans Z"
    else: chap = "Matrice"
    txt = s["enonce"] + s["corrige"]
    scores = [(len(re.findall(p, txt)), name) for name, p in KEYS[chap]]
    best = max(scores)
    return chap, (best[1] if best[0] > 0 else "Autre")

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
    order = ["matrices_2019.tex"] + [f for f in FILES if f != "matrices_2019.tex"]
    for f in order:
        for s in sujets(f):
            if f == "arithmetique_2019.tex" and s["title"] in SHARED: continue
            key = f"{f}|{s['title']}"
            if key not in mapping: mapping[key] = new_uuid(ids)
            u = mapping[key]
            s = dict(s)
            en_defs = "\n".join(re.findall(r"^\\def\\[^\n]*", strip_comments(s["enonce"]), re.M))
            s["enonce"] = extract_figures(strip_comments(s["enonce"]), u, registry)
            s["corrige"] = extract_figures(strip_comments(s["corrige"]), u, registry, en_defs)
            contenu, mode = build_contenu(s)
            contenu = insert_figures(contenu, missing)
            chap, sous = classify(f, s)
            exo = s["exo"][0].upper() + s["exo"][1:] if s["exo"] else ""
            titre = f"Bac S – {lieu(s)} – {exo}".replace("{", "").replace("}", "")
            meta = [f"\\uuid{{{u}}}", f"\\titre{{{titre}}}", r"\auteur{APMEP}", f"\\datecreate{{{DATE}}}",
                    r"\niveau{Terminale}", r"\module{Algèbre}", f"\\chapitre{{{chap}}}", f"\\sousChapitre{{{sous}}}",
                    f"\\theme{{{theme(f, s, chap)}}}", r"\organisation{APMEP}", r"\difficulte{2}"]
            tex = "\n".join(meta) + "\n\n\\contenu{\n" + contenu + "\n}\n"
            (OUT_DIR / "terminale" / f"{u}.tex").write_text(tex, encoding="utf-8")
            report.append((u, f, s["title"], mode))
            prov.append({"uuid": u, "fichier_mathalea": f"src/exercicesStatiques/term_a_relire/{f}",
                         "sujet": s["title"], "exercice": s["exo"], **{f"url_{k}": v for k, v in s["urls"].items()}})
    map_file.write_text(json.dumps(mapping, ensure_ascii=False, indent=1))
    for k, src in registry["src"].items():
        (FIG_DIR / f"{k}.pst.tex").write_text(src, encoding="utf-8")
    (HERE / "report.json").write_text(json.dumps({"exercises": report, "missing_figures": sorted(missing),
                                                  "provenance": prov}, ensure_ascii=False, indent=1))
    print(f"{len(report)} exercices, {len(registry['src'])} figures, {len(missing)} figures sans TikZ")
    if write:
        if missing: sys.exit("refus d'écrire : figures sans TikZ " + " ".join(sorted(missing)))
        dest = EXOBASE / "content" / "exercises" / "apmep" / "terminale"; dest.mkdir(parents=True, exist_ok=True)
        qcm_of = set(json.loads((QCM_DIR / "sujets.json").read_text(encoding="utf-8")))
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
            "format_source": "LaTeX APMEP repris dans MathALÉA (src/exercicesStatiques/term_a_relire, branche Maxime-Term-TexARelire)",
            "transformation": "conversion vers le format exobase : questions et réponses appariées, macros développées, figures PSTricks redessinées en TikZ",
            "exercices": len(report) - len(qcm_of),
            "qcm": len(qcm_of),
            "datecreate": DATE,
            "niveau": "Terminale",
            "notes": "Sujets de bac S 2017 à 2020 (complexes, arithmétique et matrices de spécialité). Les cinq sujets 2019 présents à la fois dans arithmetique_2019.tex et matrices_2019.tex ne sont exportés qu'une fois. Les énoncés et corrigés ont été relus et corrigés dans MathALÉA avant l'export. Les sujets « vrai ou faux, justifier » sont publiés en qcm vrai/faux (une série ordonnée par sujet, sous le même UUID) au lieu d'un exercice : champ type de chaque entrée.",
            "fichiers": prov,
        }
        (EXOBASE / "content" / "provenance" / "apmep.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"écrit : {len(report) - len(qcm_of)} exercices dans {dest}, "
              f"{len(qcm_of)} qcm dans {qdest} et content/provenance/apmep.json")
    for r in report:
        if r[3] != "questions appariées": print("  bloc unique :", r)

if __name__ == "__main__":
    main("--write" in sys.argv)

"""Ajoute aux exercices apmep 2003-2011 (recueil BacSComplexes2012, énoncés seuls) les corrigés
rédigés dans la banque coopmath « annales-maths-expertes ».

Les énoncés, UUID, titres et figures d'exobase restent ceux d'exobase ; seuls des \\reponse{} sont
insérés après les \\question{} correspondantes. Un corrigé coopmath est un texte continu, découpé par
étiquettes (« 1. », « a. », « Question 3 », « Partie B »…) : on le découpe en segments, puis on en
rattache un ou plusieurs à chaque question, dans l'ordre. Quand le nombre de segments diffère du
nombre de questions (consigne sans réponse, « Questions 2 et 3 » traitées ensemble, numérotation
du sujet d'origine…), l'appariement est fixé à la main dans corriges_coopmath.json.

Usage (depuis la racine d'exobase) :
  python3 -I migrations/apmep/corriges_coopmath.py            # rapport d'appariement, rien n'est écrit
  python3 -I migrations/apmep/corriges_coopmath.py --show ID  # segments et questions d'un exercice
  python3 -I migrations/apmep/corriges_coopmath.py --write    # écrit content/exercises/apmep/terminale/
"""
import re, sys, json, pathlib

HERE = pathlib.Path(__file__).resolve().parent
EXOBASE = HERE.parent.parent
COOP = HERE / "sources" / "coopmath-corriges"  # copie des *_cor.tex de coopmath/annales-maths-expertes/sources/Nombres complexes
DEST = EXOBASE / "content" / "exercises" / "apmep" / "terminale"
OVERRIDES = HERE / "corriges_coopmath.json"
OUT = HERE / "out_corriges"

sys.path.insert(0, str(HERE))
from convert import expand, match_brace, replace_cmd, is_trivial  # noqa: E402

# ---------------------------------------------------------------- étiquettes du corrigé
LEAF = re.compile(
    r"^(?:\d+\.(?:[a-z]\.)?(?:\s*(?:VRAIE|FAUSSE)\.?)?"
    r"|[a-z]\.(?:\s*et\s*[a-z]\.)?|[a-z] et [a-z]\.|\d+\.[a-z]\."
    r"|Questions?\s+\d+(?:\.[a-z])?(?:\s+(?:et|à)\s+\d+(?:\.[a-z])?)?(?:\s*(?:\(.*\)|:.*))?"
    r"|Partie\s+[A-Z]+,\s*questions?\s+\d+(?:\s+et\s+\d+)?"
    r"|Construction\s*\(questions?\s+\d+\)"
    r"|Propositions?\s+\d+\s*:.*"
    r"|Vérification)$")
HEAD = re.compile(r"^(?:Partie\s+[A-Z]+\b.*|[IV]+\s*--\s*.*)$")
LABEL_AT = re.compile(r"(?m)(?:^[ \t]*(?:\\(?:medskip|smallskip|bigskip|par|noindent|quad|qquad)(?![A-Za-z])\s*)*|\\q?quad(?![A-Za-z])\s*)\\textbf\{((?:[^{}]|\{[^{}]*\})*)\}")


def clean_edges(t):
    t = re.sub(r"\\nopagebreak(\[\d\])?", "", t)
    t = re.sub(r"^(?:\s|\\par\b|\\medskip\b|\\smallskip\b|\\bigskip\b|\\noindent\b)+", "", t)
    t = re.sub(r"(?:\s|\\par\b|\\medskip\b|\\smallskip\b|\\bigskip\b|\\noindent\b)+$", "", t)
    return t


def seg_desc(label):
    """(numéros, lettres) que désigne une étiquette ; 'b et c.' ou 'Questions 1 et 2' en désignent deux."""
    m = re.match(r"^(\d+)\.([a-z])\.", label)
    if m: return [int(m.group(1))], [ord(m.group(2)) - 96]
    m = re.match(r"^Questions?\s+(\d+)(?:\.([a-z]))?(?:\s+(?:et|à)\s+(\d+)(?:\.([a-z]))?)?", label)
    if m:
        n1, l1, n2, l2 = m.groups()
        nums = [int(n1)] + ([int(n2)] if n2 and int(n2) != int(n1) else [])
        lets = [ord(l) - 96 for l in (l1, l2) if l]
        if l1 and n2 and not l2 and int(n2) != int(n1): lets = lets  # « 1.a et 2 » : tel quel
        return nums, lets
    m = re.match(r"^Partie\s+[A-Z]+,\s*questions?\s+(\d+)(?:\s+et\s+(\d+))?", label) or re.match(r"^Construction\s*\(questions?\s+(\d+)()", label) \
        or re.match(r"^Propositions?\s+(\d+)()", label)
    if m: return [int(x) for x in m.groups() if x], []
    m = re.match(r"^(\d+)\.", label)
    if m: return [int(m.group(1))], []
    m = re.match(r"^([a-z])(?:\.)?(?:\s*et\s*([a-z])\.?)?", label)
    if m and label[:1].islower(): return [], [ord(x) - 96 for x in m.groups() if x]
    return [], []


def segments(text):
    """[(étiquette, corps, numéros, lettres)] ; un éventuel texte avant la première étiquette a l'étiquette ''.
    Une étiquette numérotée suivie d'étiquettes lettrées (« Question 2 » puis « a. », « b. ») est un chapeau :
    son texte passe à la première sous-question, qui devient « 2.a. »."""
    text = re.sub(r"(?m)^%.*\n?", "", text)
    text = re.sub(r"\\(?:begingroup|endgroup)\b", "", text).strip()
    marks = []  # (start, end, label, kind)
    for m in LABEL_AT.finditer(text):
        lab = re.sub(r"\s+", " ", m.group(1)).strip()
        if LEAF.match(lab): marks.append((m.start(), m.end(), lab, "leaf"))
        elif HEAD.match(lab): marks.append((m.start(), m.end(), lab, "head"))
    prefix = clean_edges(text[:marks[0][0] if marks else len(text)])
    raw, pending = [], ""   # raw : (label, body, reset) ; reset : une nouvelle partie recommence la numérotation
    reset = False
    for k, (a, b, lab, kind) in enumerate(marks):
        nxt = marks[k + 1][0] if k + 1 < len(marks) else len(text)
        body = text[b:nxt]
        if kind == "head":
            following = marks[k + 1] if k + 1 < len(marks) else None
            if (following is None or following[3] == "head" or ":" in lab or following[2].startswith("Partie")) and not is_trivial(body):
                raw.append((lab, clean_edges(body), True)); reset = False; continue
            pending += body; reset = True
            continue
        if pending.strip(): body = pending + "\n\n" + body
        pending = ""
        raw.append((lab, clean_edges(body), reset)); reset = False
    segs, carry_num = [], None
    def only_letters(lab):
        n, l = seg_desc(lab); return bool(l) and not n
    # titre sans texte (sauf un chapeau de sous-questions lettrées, traité plus bas)
    raw = [r for k, r in enumerate(raw) if not (is_trivial(r[1]) and k + 1 < len(raw) and not only_letters(raw[k + 1][0]))]
    for k, (lab, body, rs) in enumerate(raw):
        nums, lets = seg_desc(lab)
        if rs: carry_num = None
        intro = bool(nums and not lets and k + 1 < len(raw) and only_letters(raw[k + 1][0]) and not raw[k + 1][2])
        if intro:
            carry_num = nums[0]
            if is_trivial(body): continue
        elif lets and not nums and carry_num is not None: nums = [carry_num]
        elif nums: carry_num = None
        segs.append((lab, body, nums, lets, intro))
    if prefix and not is_trivial(prefix):
        if not re.search(r"[$\\]|tikz", re.sub(r"\\(?:emph|textbf|textit)\{|\}", "", prefix)) and len(prefix) < 50:
            pass  # simple titre (« Première partie ») : abandonné
        else:
            segs.insert(0, ("", prefix, [], [], False))
    return segs


# ---------------------------------------------------------------- questions d'exobase
TOK = re.compile(r"\\(begin|end)\{(enumerate|itemize|description)\}|\\item(?![A-Za-z])|\\(question|reponse)\{")


def leaves(tex):
    """Questions de \\contenu{} dans l'ordre : [{start, end, path, text, indent}]. path : numéros d'item des listes enumerate."""
    res, stack = [], []  # pile de [nom d'environnement, compteur]
    for m in TOK.finditer(tex):
        if m.group(1) == "begin": stack.append([m.group(2), 0])
        elif m.group(1) == "end": stack.pop()
        elif m.group(0).startswith("\\item"): stack[-1][1] += 1
        elif m.group(3) == "reponse": raise ValueError("réponse déjà présente")
        else:
            e = match_brace(tex, m.end() - 1)
            ls = tex.rfind("\n", 0, m.start()) + 1
            indent = re.match(r"[ \t]*", tex[ls:]).group(0)
            path = tuple(c for n, c in stack if n == "enumerate")
            res.append(dict(start=m.start(), end=e, path=path, text=tex[m.end():e - 1], indent=indent))
    return res


# ---------------------------------------------------------------- macros de coopmath
ENV_TITLES = {"horsprog": "Hors programme actuel.", "methode": "Méthode.", "attention": "Attention."}


def corr_repere(a, b, c, d):
    return (r"\draw[very thin,gray!30] (%s,%s) grid (%s,%s); \draw[->] (%s,0)--(%s,0); \draw[->] (0,%s)--(0,%s); "
            r"\draw[->,very thick] (0,0)--(1,0) node[midway,below]{$\overrightarrow{u}$}; "
            r"\draw[->,very thick] (0,0)--(0,1) node[midway,left]{$\overrightarrow{v}$}; "
            r"\node[below left] at (0,0) {O};") % (a, c, b, d, a, b, c, d)


def corr_pt(c, name, pos):
    c = c.strip()
    return r"\fill (%s) circle (1.5pt) node[%s]{%s};" % (c, pos, name)


def tikz_expand(t):
    t = replace_cmd(t, "corrRepere", 4, corr_repere)
    t = replace_cmd(t, "corrPt", 3, corr_pt)
    t = replace_cmd(t, "vect", 1, lambda a: r"\overrightarrow{%s}" % a.replace(r"\,", "").replace(r"\mathstrut", "").strip())
    t = re.sub(r"\\ii(?![A-Za-z])", lambda m: r"\mathrm{i}", t)
    t = re.sub(r"\\e(?![A-Za-z])", lambda m: r"\mathrm{e}", t)  # \x et \y restent : variables de \foreach et de plot
    return t


def coop_expand(t):
    """Corrigé coopmath -> LaTeX de contenu exobase (macros du préambule coopmath développées)."""
    figs = []
    def keep(m):
        figs.append(tikz_expand(m.group(0))); return "\x00FIG%d\x00" % (len(figs) - 1)
    t = re.sub(r"\\begin\{tikzpicture\}.*?\\end\{tikzpicture\}", keep, t, flags=re.S)
    for env, title in ENV_TITLES.items():
        t = re.sub(r"\\begin\{%s\}\s*" % env, r"\\textbf{%s} " % title, t)
        t = re.sub(r"\s*\\end\{%s\}" % env, "", t)
    t = re.sub(r"\\nopagebreak(\[\d\])?", "", t)
    t = re.sub(r"\\ii(?![A-Za-z])", lambda m: r"\mathrm{i}", t)
    t = re.sub(r"\\mathrm\{i\}(?=[A-Za-z])", r"\\mathrm{i} ", t)
    t = expand(t)
    t = re.sub(r"\\p(?![A-Za-z])", lambda m: m.group(0), t)
    t = re.sub(r"\x00FIG(\d+)\x00", lambda m: figs[int(m.group(1))], t)
    return t


def reponse_block(body, indent):
    body = clean_edges(coop_expand(body))
    body = re.sub(r"(?m)^[ \t]+", "", body)  # l'indentation du corrigé coopmath n'a pas de sens ici
    body = re.sub(r"\n[ \t]*\n[ \t]*\n+", "\n\n", body)
    return f"{indent}\\reponse{{{body}}}"


# ---------------------------------------------------------------- appariement
def leaf_desc(path):
    if not path: return None, None
    if len(path) == 1: return path[0], None
    return path[-2], path[-1]


def compat(path, nums, lets, intro=False):
    if intro:  # un chapeau ne correspond qu'à une question sans sous-questions (ou à aucune : il passe alors à la suivante)
        n, l = leaf_desc(path)
        return 2.0 if (l is None and n in nums) else -6.0
    n, l = leaf_desc(path)
    if not nums and not lets: return 0.0
    if nums and lets: return 3.0 if (n in nums and l in lets) else (1.0 if l in lets else -2.0)
    if lets: return 2.0 if l in lets else -2.0
    if n in nums and l in (None, 1): return 2.0
    if n in nums: return 0.5
    return -2.0


def propose(qs, segs):
    """Appariement par programmation dynamique sur les étiquettes. -> liste de spécifications par question."""
    NQ, NS = len(qs), len(segs)
    SK_Q, SK_S = 1.5, 1.5
    NEG = -1e9
    dp = [[NEG] * (NS + 1) for _ in range(NQ + 1)]; bk = [[None] * (NS + 1) for _ in range(NQ + 1)]
    dp[0][0] = 0
    multi = [len(sg[2]) > 1 or len(sg[3]) > 1 for sg in segs]
    def upd(i, j, v, b):
        if v > dp[i][j]: dp[i][j], bk[i][j] = v, b
    for i in range(NQ + 1):
        for j in range(NS + 1):
            if dp[i][j] == NEG: continue
            v = dp[i][j]
            if i < NQ: upd(i + 1, j, v - SK_Q, ("q", i, j))
            if j < NS: upd(i, j + 1, v - SK_S, ("s", i, j))
            if i < NQ and j < NS:
                upd(i + 1, j + 1, v + compat(qs[i]["path"], segs[j][2], segs[j][3], segs[j][4]), ("m", i, j))
                if multi[j] and i + 1 < NQ:
                    c1, c2 = compat(qs[i]["path"], segs[j][2], segs[j][3], segs[j][4]), compat(qs[i + 1]["path"], segs[j][2], segs[j][3], segs[j][4])
                    if c1 > 0 and c2 > 0: upd(i + 2, j + 1, v + c1 + c2 + 1.0, ("mm", i, j))
    i, j = NQ, NS; ops = []
    while (i, j) != (0, 0):
        op, pi, pj = bk[i][j]; ops.append((op, pi, pj)); i, j = pi, pj
    ops.reverse()
    spec = [None] * NQ; group = {}
    for op, pi, pj in ops:
        if op == "m": spec[pi] = [pj]
        elif op == "mm":
            if re.match(r"\s*(?:Placer|Construire|Tracer|Faire une figure|Représenter|Dessiner)", qs[pi]["text"]):
                spec[pi] = []; spec[pi + 1] = [pj]  # consigne de tracé : la réponse va à la question de calcul
            else: spec[pi] = [pj]; spec[pi + 1] = "^"
        elif op == "s": group[pj] = None
        elif op == "q": spec[pi] = []
    # segments non appariés : un chapeau passe à la réponse suivante, les autres à la précédente
    def matched(j): return next((k for k, sp in enumerate(spec) if isinstance(sp, list) and j in sp), None)
    for j in sorted(group):
        prev = [matched(x) for x in range(j - 1, -1, -1) if matched(x) is not None]
        nxt = [matched(x) for x in range(j + 1, NS) if matched(x) is not None]
        if segs[j][4] and nxt: tgt = nxt[0]
        elif prev: tgt = prev[0]
        elif nxt: tgt = nxt[0]
        else: continue
        spec[tgt] = (spec[tgt] if isinstance(spec[tgt], list) else [spec[tgt]]) + [j]
    # un texte d'introduction (« Données : ») seul en face d'une consigne sans réponse passe à la question suivante
    if segs and segs[0][0] == "":
        k = next((k for k, sp in enumerate(spec) if isinstance(sp, list) and 0 in sp), None)
        if k is not None and spec[k] == [0]:
            nxt = next((m for m in range(k + 1, NQ) if isinstance(spec[m], list) and spec[m]), None)
            if nxt is not None: spec[k] = []; spec[nxt] = [0] + spec[nxt]
    out = []
    for sp in spec:
        if sp == "^": out.append("^")
        elif not sp: out.append("-")
        else:
            sp = sorted(set(sp))
            out.append("+".join(str(x) for x in sp))
    return out


def parse_spec(spec, nseg):
    """'0' -> [0] ; '2+3' -> [2, 3] ; '-' -> [] ; '^' -> None (voir la réponse précédente)"""
    if spec == "^": return None
    if spec in ("-", ""): return []
    out = [int(p) for p in spec.split("+")]
    assert all(0 <= i < nseg for i in out), (spec, nseg)
    return out


def assign(cid, qs, segs, ov):
    spec = ov.get(cid, {}).get("map")
    if spec is None: return None
    if isinstance(spec, str): spec = spec.split(",")
    assert len(spec) == len(qs), f"{cid}: {len(spec)} entrées pour {len(qs)} questions"
    return [parse_spec(s.strip(), len(segs)) for s in spec]


def short(t, n=60):
    t = re.sub(r"\\(?:texte|question|reponse)\{", "", t)
    t = re.sub(r"\$[^$]*\$", "$…$", t)
    t = re.sub(r"\\[A-Za-z]+\*?|[{}\\]", " ", t)
    return re.sub(r"\s+", " ", t).strip()[:n]


def load():
    ov = json.loads(OVERRIDES.read_text(encoding="utf-8")) if OVERRIDES.exists() else {}
    return ov


def build(cid, ov, verbose=False):
    entry = ov[cid]
    uuid = entry["uuid"]
    if entry.get("skip"): return None, "ignoré : " + entry["skip"]
    tex = (DEST / f"{uuid}.tex").read_text(encoding="utf-8")
    qs = leaves(tex)
    segs = segments((COOP / f"{cid}_cor.tex").read_text(encoding="utf-8"))
    if verbose:
        print(f"## {cid} -> {uuid}  ({len(qs)} questions, {len(segs)} segments)")
        for k, q in enumerate(qs): print(f"  Q{k} {'.'.join(map(str, q['path']))}: {short(q['text'])}")
        for k, (lab, body, *_) in enumerate(segs): print(f"  S{k} [{lab}]: {short(body)}")
    groups = assign(cid, qs, segs, ov)
    if groups is None: return None, f"{len(qs)} questions / {len(segs)} segments : pas d'appariement (--propose)"
    used = [i for g in groups if g for i in g]
    out, pos = [], 0
    notes = []
    for q, g in zip(qs, groups):
        out.append(tex[pos:q["end"]]); pos = q["end"]
        if g is None:
            out.append("\n" + f"{q['indent']}\\reponse{{Voir la réponse à la question précédente.}}")
        elif g:
            body = "\n\n".join(segs[i][1] for i in g)
            out.append("\n" + reponse_block(body, q["indent"]))
    out.append(tex[pos:])
    orphan = [i for i in range(len(segs)) if i not in used]
    if orphan: notes.append("segments non rattachés : " + ", ".join(f"S{i}[{segs[i][0]}]" for i in orphan))
    if len(set(used)) != len(used): notes.append("segment utilisé deux fois")
    return "".join(out), "; ".join(notes) or "ok"


def propose_all(ov, force=False):
    """Écrit dans le JSON un appariement proposé pour chaque exercice qui n'en a pas encore."""
    for cid, e in ov.items():
        if e.get("skip") or ("map" in e and not force): continue
        tex = (DEST / f"{e['uuid']}.tex").read_text(encoding="utf-8")
        qs = leaves(tex); segs = segments((COOP / f"{cid}_cor.tex").read_text(encoding="utf-8"))
        e["map"] = ",".join(propose(qs, segs))
    OVERRIDES.write_text(json.dumps(ov, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def main():
    args = sys.argv[1:]
    ov = load()
    if "--propose" in args:
        propose_all(ov, "--force" in args); return
    if "--show" in args:
        for cid in args[args.index("--show") + 1:]:
            if cid.startswith("--"): break
            build(cid, ov, verbose=True)
            m = ov[cid].get("map")
            if m: print("  map:", m)
        return
    write = "--write" in args
    OUT.mkdir(exist_ok=True)
    todo, done = [], 0
    for cid in ov:
        res, note = build(cid, ov)
        if res is None:
            print(f"{cid:45s} {note}"); todo.append(cid); continue
        (OUT / f"{ov[cid]['uuid']}.tex").write_text(res, encoding="utf-8")
        done += 1
        if note != "ok": print(f"{cid:45s} {note}")
        if write: (DEST / f"{ov[cid]['uuid']}.tex").write_text(res, encoding="utf-8")
    print(f"{done} exercices construits, {len(todo)} à fixer")


if __name__ == "__main__":
    main()

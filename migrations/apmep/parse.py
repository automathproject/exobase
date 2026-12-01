"""Parse the term_a_relire .tex files into sujets (énoncé / corrigé) and analyse their block structure."""
import re, pathlib, json, sys
SRC = pathlib.Path("/home/maxime/Documents/coopmath/mathalea/src/exercicesStatiques/term_a_relire")
FILES = ["arithmetique.tex","arithmetique_2018.tex","arithmetique_2019.tex","complexes.tex","complexes_2017.tex",
         "complexes_2018.tex","complexes_2019.tex","matrices.tex","matrices_2019.tex",
         "arithmetique_2015.tex","complexes_2015.tex","matrices_2015.tex",
         "arithmetique_2016.tex","matrices_2016.tex","complexes_2016.tex"]
# Lot du 1er décembre 2026 (sujets 2015 et 2016), daté à part dans exobase.
LOT2 = {"arithmetique_2015.tex","complexes_2015.tex","matrices_2015.tex",
        "arithmetique_2016.tex","matrices_2016.tex","complexes_2016.tex"}

def strip_comments(s):
    out=[]
    for line in s.split("\n"):
        m = re.search(r"(?<!\\)%", line)
        if m:
            line = line[:m.start()]
            if not line.strip(): continue
        out.append(line)
    return "\n".join(out)

def sujets(name):
    t = (SRC/name).read_text(encoding="utf-8")
    body = t.split(r"\begin{document}",1)[1].split(r"\end{document}")[0]
    parts = re.split(r"\\section\*\{([^}]*)\}", body)
    res=[]
    for i in range(1,len(parts),2):
        title, chunk = parts[i].strip(), parts[i+1]
        m = re.match(r"\s*(.*?)\\par", chunk, re.S); exo = m.group(1).strip() if m else ""
        en = chunk.split(r"\subsection*{Énoncé}",1)[1].split(r"\subsection*{Corrigé}",1)[0]
        co = chunk.split(r"\subsection*{Corrigé}",1)[1]
        foot = re.search(r"\{\\small\\href\{([^}]*)\}\{([^}]*)\}\s*·\s*\\href\{([^}]*)\}\{Corrigé source\}\}", co)
        co = co[:foot.start()] if foot else co
        res.append(dict(file=name,title=title,exo=exo,enonce=en,corrige=co,
                        annales_url=foot.group(1) if foot else None, annales=foot.group(2) if foot else None,
                        corrige_url=foot.group(3) if foot else None))
    return res

ENV = re.compile(r"\\(begin|end)\{([^}]*)\}")
def top_blocks(s):
    """Split s into top-level blocks: ('text', str) and ('enum', [items])."""
    s = strip_comments(s)
    s = re.sub(r"\\(begingroup|endgroup)\b","",s)
    blocks=[]; pos=0; i=0
    while True:
        m = re.search(r"\\begin\{enumerate\}(\[[^\]]*\])?", s[pos:])
        if not m: blocks.append(("text", s[pos:])); break
        start = pos+m.start(); blocks.append(("text", s[pos:start]))
        depth=0; j=start; 
        for mm in ENV.finditer(s, start):
            if mm.group(2)=="enumerate":
                depth += 1 if mm.group(1)=="begin" else -1
                if depth==0: end=mm.end(); break
        inner = s[start+m.end()-m.start():end-len(r"\end{enumerate}")]
        blocks.append(("enum", split_items(inner), m.group(1) or ""))
        pos=end
    return [b for b in blocks if not (b[0]=="text" and not b[1].strip())]

def split_items(inner):
    items=[]; depth=0; cur=None; k=0
    toks = list(re.finditer(r"\\(begin|end)\{(enumerate|itemize|list|description)\}|\\item\b", inner))
    starts=[]
    for t in toks:
        if t.group(0).startswith("\\item"):
            if depth==0: starts.append(t)
        elif t.group(1)=="begin": depth+=1
        else: depth-=1
    for a,b in zip(starts, starts[1:]+[None]):
        items.append(inner[a.end(): b.start() if b else len(inner)])
    return items

if __name__=="__main__":
    for f in FILES:
        for s in sujets(f):
            e = top_blocks(s["enonce"]); c = top_blocks(s["corrige"])
            sig = lambda bl: " ".join("T" if b[0]=="text" else f"E{len(b[1])}" for b in bl)
            ok = [b for b in e if b[0]=="enum"] and [len(b[1]) for b in e if b[0]=="enum"]==[len(b[1]) for b in c if b[0]=="enum"]
            print(f"{'OK ' if ok else '-- '}{f:22s} {s['title'][:38]:38s} | É: {sig(e):24s} | C: {sig(c)}")

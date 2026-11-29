"""Locate PSTricks figure regions inside sujet texts."""
import re
PS_CMD = re.compile(r"\\(ps[a-zA-Z]+|pstree|rput|uput|ncput|naput|nbput|taput|tbput|TR|Tcircle|Tp|newrgbcolor|multido|cnodeput|ncline|ncarc|degrees)\b")

def balanced(s, i, open_="{", close="}"):
    """s[i]==open_; return index after matching close."""
    depth=0
    for j in range(i, len(s)):
        c=s[j]
        if c=="\\": continue
        if s[j-1:j]=="\\" and j>0 and s[j-2:j-1]!="\\": continue
        if c==open_: depth+=1
        elif c==close:
            depth-=1
            if depth==0: return j+1
    raise ValueError("unbalanced")

def skip_args(s, i):
    """skip optional [..] and {..} args starting at i (whitespace allowed)."""
    while True:
        k=i
        while k<len(s) and s[k] in " \t\n": k+=1
        if k<len(s) and s[k]=="[": i=balanced(s,k,"[","]")
        elif k<len(s) and s[k]=="{": i=balanced(s,k)
        else: return i

def pstree_end(s, i):
    # \pstree[opts]{root}{children}
    j=i+len("\\pstree")
    return skip_args(s, j)

def find_regions(s):
    regions=[]
    for m in re.finditer(r"\\begin\{(pspicture\*?)\}", s):
        end = s.find("\\end{%s}" % m.group(1), m.end()); assert end>0
        regions.append([m.start(), end+len("\\end{%s}" % m.group(1))])
    for m in re.finditer(r"\\pstree\b", s):
        if any(a<=m.start()<b for a,b in regions): continue
        regions.append([m.start(), pstree_end(s, m.start())])
    regions.sort()
    # extend backwards over preceding \psset{...} lines / {\psset ...} groups and figure-only lines
    out=[]
    for a,b in regions:
        while True:
            pre = s[:a]
            mm = re.search(r"\\psset\{[^{}]*(\{[^{}]*\}[^{}]*)*\}\s*$", pre)
            if mm: a = mm.start(); continue
            break
        if out and s[out[-1][1]:a].strip()=="" : out[-1][1]=b
        else: out.append([a,b])
    return out

def residual_ps(s, regions):
    masked = list(s)
    for a,b in regions:
        for k in range(a,b): masked[k]=" "
    t="".join(masked)
    return [(m.group(0), t[max(0,m.start()-60):m.start()+60].replace("\n"," ")) for m in PS_CMD.finditer(t)]

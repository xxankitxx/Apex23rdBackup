# every text written in the original index.html, with the closest element round it that a row of the panel list names
import csv, html.parser, pathlib, re, sys
VOID = {"meta","link","br","img","input","hr","source","path","circle","line","rect"}
rows = list(csv.DictReader(open("panels_all.csv", encoding="utf-8-sig")))
named = {}
for r in rows:
    for i in re.findall(r"[#.][A-Za-z][\w-]*", r["selector"]): named.setdefault(i, []).append(int(r["no"]))
class P(html.parser.HTMLParser):
    def __init__(s): super().__init__(); s.st=[]; s.out=[]
    def handle_starttag(s,t,a):
        a=dict(a); k=[t]
        if a.get("id"): k.append("#"+a["id"])
        k += ["."+c for c in (a.get("class") or "").split()]
        if t not in VOID: s.st.append((t,k))
        if a.get("title"): s.out.append(("TIP", a["title"][:90], [x for _,x in s.st]))
    def handle_endtag(s,t):
        if t in VOID: return
        while s.st and s.st[-1][0]!=t: s.st.pop()
        if s.st: s.st.pop()
    def handle_data(s,d):
        d=" ".join(d.split())
        if d and s.st and s.st[-1][0] not in ("script","style","title"): s.out.append((s.st[-1][0], d[:110], [x for _,x in s.st]))
p=P(); p.feed(pathlib.Path(sys.argv[1]).read_text(encoding="utf-8"))
for tag, d, chain in p.out:
    near=None
    for k in reversed(chain):
        hit=[n for n in k[1:] if n in named]
        if hit: near=(hit[0], named[hit[0]][:5]); break
    ids=[n for k in chain for n in k[1:] if n[0]=="#"][-2:]
    print(tag,"|",d,"|",">".join(ids),"|",near)

# for every row: do its ids and classes exist on the present page, in which fold do they stand, and whose files draw them
import csv, pathlib, re, sys
sys.path.insert(0, "panels_work"); import page_ids
root = pathlib.Path("D:/ApexOptions/apex/static")
new = page_ids.read(root/"index.html")
own = {"insight-flows.js":"B1","insight-levels.js":"B1","insight-model.js":"B1","insight-research.js":"B1","insight-stocks.js":"B1","insights.js":"B1","insights.css":"B1","dashboard-health.js":"B1","session-panel.js":"B1","panel-state.js":"B1","panel-state.css":"B1",
       "app.js":"B3","live-card.js":"B4","live-card.css":"B4","score-trail.js":"B4","score-trail.css":"B4","panels.js":"B5","voice.js":"B5","commentary.js":"B5","held.js":"B5","session-panel.css":"B5","twins.css":"B5","index.html":"B6","style.css":"B6","folds.js":"B6","book-names.js":"B2"}
txt = {p.name: p.read_text(encoding="utf-8") for p in root.iterdir() if p.suffix in (".js", ".html", ".css")}
words = {f: set(re.findall(r"[A-Za-z][\w-]*", s)) for f, s in txt.items()}
print("files without an owner here:", [f for f in txt if f not in own])
fold = {}
for i, v in new.ids.items():
    f = [a for a in v["chain"] if a.startswith("fold-")]
    fold[i] = f[-1] if f else (v["chain"][1] if len(v["chain"]) > 1 else "top")
places = {"F1":"fold-trade","F2":"fold-evidence","F3":"fold-before","F4":"fold-remarks","F5":"fold-chart","F6":"fold-forecast","F7":"fold-ind","F8":"fold-money","F9":"fold-straddle","F10":"fold-books","F11":"fold-ideas","F12":"fold-prices","F13":"fold-system"}
for r in csv.DictReader(open("panels_all.csv", encoding="utf-8-sig")):
    toks = re.findall(r"([#.])([A-Za-z][\w-]*)", re.sub(r"\(was [^)]*\)|\bwas [#.][\w-]+", "", r["selector"]))
    bad = []
    who = set()
    for k, t in toks:
        fs = [f for f in txt if t in words[f]]
        if not fs: bad.append("gone:" + k + t)
        who |= {own.get(f, "?") for f in fs if f.endswith(".js") or f.endswith(".html")}
        if k == "#" and t in new.ids:
            want = places.get(r["place"])
            if want and fold[t] != want and t != want: bad.append(f"place:{t} is in {fold[t]}")
            if not want and fold[t].startswith("fold-"): bad.append(f"place:{t} is in {fold[t]}")
    b = set(r["builder"].split("+"))
    if b - who - {"B2"}: bad.append("builder " + "+".join(sorted(b)) + " files " + "+".join(sorted(who)))
    if bad: print(r["no"], r["place"], r["selector"][:60], "=>", "; ".join(bad))

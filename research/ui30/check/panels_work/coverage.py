"""Which ids of the old page (and of the new one) no row of panels_all.csv names, directly or through a block around it. Reads only."""
import csv, pathlib, re, sys
here = pathlib.Path(__file__).parent; sys.path.insert(0, str(here))
import page_ids
root = pathlib.Path("D:/ApexOptions")
old = page_ids.read(root / "research/ui30/build/static_before/index.html"); new = page_ids.read(root / "apex/static/index.html")
rows = list(csv.DictReader(open(here.parent / "panels_all.csv", encoding="utf-8-sig")))
named = {}
for r in rows:
    for i in re.findall(r"#([A-Za-z][\w-]*)", r["selector"]): named.setdefault(i, []).append(int(r["no"]))
def cover(page, i):
    if i in named: return "itself", i
    for a in reversed(page.ids[i]["chain"]):
        if a in named: return "around it", a
    # an id that wraps named blocks is covered by its parts
    kids = [k for k, v in page.ids.items() if i in v["chain"] and k in named]
    return ("its parts", ",".join(kids[:4])) if kids else ("NOT COVERED", "")
for label, page in (("OLD PAGE", old), ("NEW PAGE", new)):
    res = {i: cover(page, i) for i in page.ids}
    n = {}
    for w, _ in res.values(): n[w] = n.get(w, 0) + 1
    print("==", label, len(page.ids), "ids", n)
    for i, (w, a) in res.items():
        if w == "NOT COVERED" or (w == "around it" and label == "OLD PAGE"):
            print("  ", w, "|", i, "|", a, "|", page.ids[i]["tag"], "|", page.text.get(i, "").strip()[:70])

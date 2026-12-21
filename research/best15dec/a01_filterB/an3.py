import json, sys
rows = [json.loads(l) for l in open(sys.argv[1], encoding="utf-8")]
def short(r): return "%-36s L%3d/%3d Rs %6.1f cr fall %5.1f live %5.2f L f18 %5.1f l18 %6.1f nobig %6.1f L costs %5.2f cr days +%d-%d f %s" % (r["name"][:36], r["lost"], r["trades"], r["end"]/1e7, r["fall"], r["live"]/1e5, r["first18"]/1e5, r["last18"]/1e5, r["nobig"]/1e5, r["costs"]/1e7, r["days"][0], r["days"][1], r["f_refused"])
for p in sys.argv[2:]:
    for r in rows:
        if p in r["name"]: print(short(r))

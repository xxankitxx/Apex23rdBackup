import json, akit as A, collections
rows = [json.loads(l) for l in open("r2.jsonl", encoding="utf-8")]
BG = 3869237074
def short(r): return "%-44s L%3d/%3d Rs %6.1f cr live %4.2f L f18 %5.1f l18 %5.1f nobig %5.1f costs %5.2f cr days +%d-%d f %s" % (r["name"][:44], r["lost"], r["trades"], r["end"]/1e7, r["live"]/1e5, r["first18"]/1e5, r["last18"]/1e5, r["nobig"]/1e5, r["costs"]/1e7, r["days"][0], r["days"][1], r["f_refused"])
for mode in ("alone", "B or", "B and"):
    sel = [r for r in rows if (mode in r["name"])]
    print("==", mode, len(sel), "| beat B+G money:", sum(r["end"] > BG for r in sel), "| no 20%+ refused:", sum(r["f_refused"][2] == 0 for r in sel))
    ok = [r for r in sel if r["f_refused"][2] == 0]
    print(" -- most losers refused with no 20%+ win refused")
    for r in sorted(ok, key=lambda r: (-r["f_refused"][0], -r["end"]))[:12]: print("  ", short(r))
    print(" -- most money")
    for r in sorted(sel, key=lambda r: -r["end"])[:12]: print("  ", short(r))

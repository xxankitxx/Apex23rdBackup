"""Builds ../panels_all.csv from merge0.csv (the judges' rows) and rows_*.txt (place, owner, check, notes; rows of my own).
Reads the page files, writes only panels_all.csv. Run: py -3.13 -X utf8 build_panels_all.py"""
import collections, csv, pathlib, re, sys
here = pathlib.Path(__file__).parent; sys.path.insert(0, str(here))
import page_ids
root = pathlib.Path("D:/ApexOptions"); static = root / "apex/static"
PLACE = {"S0": "first screen: header", "S1": "first screen: strip under the header", "S2": "first screen: live card", "S3": "first screen: nine tiles",
    "S4": "first screen: three small cards", "S5": "below it: today's trades", "S6": "below it: row of lights", "S7": "below it: one remark", "S8": "below it: accounts",
    "F1": "closed fold: About this trade", "F2": "closed fold: Market evidence", "F3": "closed fold: Before a trade", "F4": "closed fold: Remarks",
    "F5": "closed fold: Futures chart, what the books wait for", "F6": "closed fold: Forecast", "F7": "closed fold: Indicators",
    "F8": "closed fold: Option money and walls", "F9": "closed fold: Straddle watch (opens on expiry day)", "F10": "closed fold: Other books",
    "F11": "closed fold: Ideas board", "F12": "closed fold: Market prices", "F13": "closed fold: System and events"}
HOME = {"strip": "S1", "liveCard": "S2", "liveTiles": "S3", "liveSmall": "S4", "sessionTrades": "S5", "lights": "S6", "oneRemark": "S7", "liveAccounts": "S8",
    "fold-trade": "F1", "fold-evidence": "F2", "fold-before": "F3", "fold-remarks": "F4", "fold-chart": "F5", "fold-forecast": "F6", "fold-ind": "F7",
    "fold-money": "F8", "fold-straddle": "F9", "fold-books": "F10", "fold-ideas": "F11", "fold-prices": "F12", "fold-system": "F13"}
OUT = ["KEPT", "SHRUNK", "MERGED", "FOLDED", "OUT OF SIGHT", "ADDED"]
new = page_ids.read(static / "index.html"); old = page_ids.read(root / "research/ui30/build/static_before/index.html")
src = {p.name: p.read_text(encoding="utf-8", errors="replace") for p in sorted(static.glob("*.js")) + [static / "index.html"]}

def place_of(i):
    """where an id stands in the page file: a place code, or None when a script makes it"""
    if i in HOME: return HOME[i]
    v = new.ids.get(i)
    if v is None: return None
    for a in reversed(v["chain"]):
        if a in HOME: return HOME[a]
    return "S0" if any(a == ".bar" for a in v["chain"]) else "?"
def static_check(sel, places):
    bad, seen = [], []
    for i in re.findall(r"#([A-Za-z][\w-]*)", re.sub(r'"[^"]*"|\([^)]*\)', "", sel)):
        p = place_of(i)
        if p is None:
            made = [n for n, t in src.items() if re.search(r"""id\s*=\s*\\?["'`]?%s\b""" % re.escape(i), t)]
            if made: seen.append(f"#{i} made by {made[0]}")
            else: bad.append(f"#{i} NOT FOUND")
        elif p == "?" : seen.append(f"#{i} hidden drawing" if "sr-only" in new.ids[i]["cls"] or "oldring" in new.ids[i]["chain"] or i == "oldring" else f"#{i} outside every part")
        elif p not in places: bad.append(f"#{i} stands in {p}")
        else: seen.append(f"#{i} in {p}")
    for c in re.findall(r"\.([a-z][\w-]*)", re.sub(r'"[^"]*"|\([^)]*\)', "", sel)):
        if not any(re.search(r"(?<![\w-])%s(?![\w-])" % re.escape(c), t) for t in src.values()): bad.append(f".{c} NOT FOUND")
    return ("WRONG: " + ", ".join(bad)) if bad else "ok"

def versus(verdict, outcome):
    """the judge's verdict against what was built, in one plain phrase; '' when they agree"""
    v = verdict.upper()
    if outcome == "FOLDED":
        if v.startswith("KEEP") and not any(x in v for x in ("SHUT", "IN THE FOLD")): return "judge: in sight; page: closed fold"
        if v.startswith("REMOVE"): return "judge: out of sight; page: still drawn, closed fold"
        if v.startswith(("MERGE", "MOVE")): return "judge: part of another block; page: own place in a closed fold"
    if outcome in ("KEPT", "SHRUNK") and v.startswith(("FOLD", "REMOVE")): return "judge: not in sight; page: in sight"
    if outcome == "OUT OF SIGHT" and not v.startswith("REMOVE"): return "judge: did not ask to remove it; page: out of sight"
    return ""

judge = {r["k"]: r for r in csv.DictReader(open(here / "merge0.csv", encoding="utf-8-sig"))}
rows, seen, faults = [], collections.Counter(), []
for f in sorted(here.glob("rows_*.txt")):
    for n, ln in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
        if not ln.strip() or ln.startswith("#"): continue
        c = [x.strip() for x in ln.split(" | ")] if " | " in ln else []
        k, mine = c[0], c[0][0] in "UN"
        if len(c) != (15 if mine else 9): faults.append(f"{f.name}:{n} {k}: {len(c)} fields"); continue
        sel, bld, places, outc, owner, bmd, chk, note = c[1:9]
        if mine: name, q, when, marks, verdict, words = c[9:15]; by = "me: no judge covered it" if k[0] == "U" else "me: new on the page"
        else:
            r = judge[k]; seen[k] += 1; name, q, when, verdict, words = r["panel"], r["question"], r["when"], r["verdict"], r["new_words"]
            marks = "".join(r[x] or " " for x in ("useful", "clear", "true", "alive")); by = f"judge {k.split('.')[0]}, row {k.split('.')[1]}"
        if bmd in ("closed fold", "closed folds"): bmd = "not named; only 'closed folds' in general"
        codes = places.split(" + ")
        for p in codes:
            if p not in PLACE: faults.append(f"{k}: place {p}")
        if outc not in OUT: faults.append(f"{k}: outcome {outc}")
        if chk in ("", "-"): faults.append(f"{k}: no check")
        if owner not in ("-", "") and not owner.startswith("council") and outc == "OUT OF SIGHT": faults.append(f"{k}: the owner asked for it and it is out of sight")
        rows.append({"no": len(rows) + 1, "place": codes[0], "where_afterwards": " + ".join(PLACE[p] for p in codes), "selector": sel, "name": name, "question": q, "when_useful": when,
            "useful": marks[0:1], "clear": marks[1:2], "true": marks[2:3], "alive": marks[3:4], "judged_by": by, "judge_verdict": verdict,
            "words_proposed": "" if words == "-" else words, "build_md": bmd, "builder": bld, "outcome": outc, "judge_vs_page": versus(verdict, outc), "owner_asked": "" if owner == "-" else owner,
            "check_on_finished_page": chk, "conflict_or_note": "" if note == "-" else note, "static_check": static_check(sel, codes)})
look = dict(x.split("|", 1) for x in (here / "seen.txt").read_text(encoding="utf-8").splitlines() if x and not x.startswith("#"))
for r in rows:
    r["seen_on_a_picture"] = look.pop(str(r["no"]), "")
    if not r["seen_on_a_picture"]: faults.append(f"{r['no']}: nothing in seen.txt")
if look: faults.append(f"seen.txt has rows too many: {list(look)}")
faults += [f"judge row {k} is missing" for k in judge if not seen[k]] + [f"judge row {k} stands {n} times" for k, n in seen.items() if n > 1]
order = {p: i for i, p in enumerate(PLACE)}
last = -1
for r in rows:
    i = order[r["place"]]
    if i < last and "+ closed fold" not in r["where_afterwards"] and r["outcome"] != "OUT OF SIGHT": faults.append(f"{r['no']} {r['selector']}: out of page order")
    last = max(last, i) if r["outcome"] != "OUT OF SIGHT" else last
with open(here.parent / "panels_all.csv", "w", newline="", encoding="utf-8-sig") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
print(len(rows), "rows written; faults:", len(faults)); print("\n".join(faults))
print("static:", collections.Counter(r["static_check"][:5] for r in rows)); print("\n".join(f'{r["no"]} {r["selector"]} -> {r["static_check"]}' for r in rows if r["static_check"] != "ok"))

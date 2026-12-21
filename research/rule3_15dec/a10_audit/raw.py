"""a10 audit, part 4: in the raw paper trades of all 120 books (each book alone), is a book's next same-side trade within
60 minutes of its own loss worse than after a win, or than any other trade? Family version too (any book of the family)."""
import random
from common10 import *
raw = R.L.C.load()


def classify(day, book):
    """each trade of the book: 'L' = a same-side trade of this book lost and closed in the 60 min before the trigger;
    'W' = no such loss, but a same-side trade won and closed in those 60 min; 'O' = neither. Also the other-side classes."""
    tr = sorted(raw[day]["books"].get(book) or [], key=lambda t: float(t.get("trigger_t") or t["t_in"])); rows = []
    for i, t in enumerate(tr):
        if t.get("entry") is None or t.get("exit") is None:
            continue
        trig = float(t.get("trigger_t") or t["t_in"]); e, x = float(t["entry"]), float(t["exit"])
        if e <= 0: continue
        prior = [p for p in tr[:i] if p.get("exit") is not None and float(p["t_out"]) <= trig and trig < float(p["t_out"]) + 3600.0]
        sl = any(float(p["exit"]) <= float(p["entry"]) and p["rr"] == t["rr"] for p in prior)
        sw = any(float(p["exit"]) > float(p["entry"]) and p["rr"] == t["rr"] for p in prior)
        ol = any(float(p["exit"]) <= float(p["entry"]) and p["rr"] != t["rr"] for p in prior)
        al = any(float(p["exit"]) <= float(p["entry"]) for p in prior); aw = any(float(p["exit"]) > float(p["entry"]) for p in prior)
        rows.append({"day": day, "book": book, "win": x > e, "ret": 100.0 * (x / e - 1.0), "side": "L" if sl else ("W" if sw else "O"), "either": "L" if al else ("W" if aw else "O"), "otherL": bool(ol and not sl)})
    return rows


def summ(rows):
    n = len(rows)
    return {"n": n, "win_pct": round(100.0 * sum(r["win"] for r in rows) / n, 1) if n else None, "avg_ret_pct": round(sum(r["ret"] for r in rows) / n, 2) if n else None}


allrows = [r for d in K.DAYS for b in K.BOOKS for r in classify(d, b)]
print("paper trades:", len(allrows))
out = {"n": len(allrows)}


def table(rows, key, label):
    res = {c: summ([r for r in rows if r[key] == c]) for c in "LWO"}
    print(f"  {label:38s} after a LOSS {res['L']}  after a WIN {res['W']}  OTHER {res['O']}")
    return res


def boot(rows, key, n=400):
    """day-clustered bootstrap of (win % after a loss) - (win % of the rest), and of the average return gap."""
    byd = {}
    for r in rows: byd.setdefault(r["day"], []).append(r)
    ds = sorted(byd); rng = random.Random(1); dw, dr = [], []
    for _ in range(n):
        s = [x for d in (rng.choice(ds) for _ in ds) for x in byd[d]]
        a = [x for x in s if x[key] == "L"]; b = [x for x in s if x[key] != "L"]
        if a and b:
            dw.append(100.0 * (sum(x["win"] for x in a) / len(a) - sum(x["win"] for x in b) / len(b))); dr.append(sum(x["ret"] for x in a) / len(a) - sum(x["ret"] for x in b) / len(b))
    dw.sort(); dr.sort()
    f = lambda v: [round(v[int(0.05 * len(v))], 2), round(v[len(v) // 2], 2), round(v[int(0.95 * len(v))], 2)] if v else None
    return {"win_gap_points_5_50_95": f(dw), "ret_gap_points_5_50_95": f(dr), "share_of_resamples_loss_group_worse_on_wins": round(100.0 * sum(x < 0 for x in dw) / max(1, len(dw)), 1),
            "share_of_resamples_loss_group_worse_on_return": round(100.0 * sum(x < 0 for x in dr) / max(1, len(dr)), 1)}


FOUR = K.FOUR
sets = {"all 120 books, 36 days": allrows, "all 120 books, 10 live days": [r for r in allrows if r["day"] in K.LIVE], "all 120 books, 26 replay days": [r for r in allrows if r["day"] not in K.LIVE],
        "all 120 books, first 18": [r for r in allrows if r["day"] in K.H1], "all 120 books, last 18": [r for r in allrows if r["day"] in K.H2],
        "all 120, without the 2 big days": [r for r in allrows if r["day"] not in K.BIG],
        "today's four, 36 days": [r for r in allrows if r["book"] in FOUR], "today's four, 10 live days": [r for r in allrows if r["book"] in FOUR and r["day"] in K.LIVE]}
for b in FOUR: sets[f"{b} alone, 36 days"] = [r for r in allrows if r["book"] == b]
for f in ("Leader", "Pullback", "Opening range", "Fade", "Forecast", "t28"): sets[f"family {f}, 36 days"] = [r for r in allrows if R.fam(r["book"]) == f]
for key, title in (("side", "SAME SIDE (rule 3, side that lost)"), ("either", "EITHER SIDE (rule 3, either side)")):
    print("\n" + title); out[key] = {}
    for label, rows in sets.items():
        out[key][label] = table(rows, key, label)
        if label.startswith(("all 120 books, 36", "all 120 books, 10 live", "today's four")):
            out[key][label]["bootstrap_by_day"] = boot(rows, key); print("      ", out[key][label]["bootstrap_by_day"])
# book by book: in how many books is the after-loss group worse?
for key in ("side", "either"):
    worse_w = better_w = worse_r = better_r = 0
    for b in K.BOOKS:
        rows = [r for r in allrows if r["book"] == b]; a = [r for r in rows if r[key] == "L"]; o = [r for r in rows if r[key] != "L"]
        if len(a) >= 10 and len(o) >= 10:
            wa, wo = sum(r["win"] for r in a) / len(a), sum(r["win"] for r in o) / len(o); ra, ro = sum(r["ret"] for r in a) / len(a), sum(r["ret"] for r in o) / len(o)
            worse_w += wa < wo; better_w += wa > wo; worse_r += ra < ro; better_r += ra > ro
    out[key]["books_with_10plus_each"] = {"after_loss_wins_less_often": worse_w, "after_loss_wins_more_often": better_w, "after_loss_lower_avg_return": worse_r, "after_loss_higher_avg_return": better_r}
    print(key, "book by book (10+ trades in each group):", out[key]["books_with_10plus_each"])
# day by day: on how many days is the after-loss group worse (all books pooled)?
for key in ("side", "either"):
    w = b_ = 0; per = []
    for d in K.DAYS:
        rows = [r for r in allrows if r["day"] == d]; a = [r for r in rows if r[key] == "L"]; o = [r for r in rows if r[key] != "L"]
        if len(a) >= 10 and len(o) >= 10:
            ra, ro = sum(r["ret"] for r in a) / len(a), sum(r["ret"] for r in o) / len(o); w += ra < ro; b_ += ra > ro
            per.append({"day": d, "after_loss": summ(a), "rest": summ(o)})
    out[key]["days"] = {"after_loss_lower_avg_return_days": w, "higher_days": b_, "per_day": per}
    print(key, "day by day: after-loss trades had the lower average return on", w, "days, the higher on", b_)
dump("raw.json", out)

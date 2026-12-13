"""a10 audit, step 1 and 5: rebuild the trade table from the raw paper files without build.py, compare with
research/books12dec/out/trades.pkl, and list broken data. Read-only on the repository.
    py -3.13 research/conductors13dec/a10_audit/rebuild.py"""
import glob
import json
import os
import pickle
from collections import Counter

ROOT = r"D:\ApexOptions"
HERE = os.path.dirname(os.path.abspath(__file__))
NOT_A_VOICE = ("futures_only", "random_entry", "premium_momentum", "RAW")   # copied from apex/engine/agree.py


def voice(n):
    return not (n.startswith("conductor") or n in NOT_A_VOICE or n.endswith("#cf"))


def files():
    out = []
    for p in sorted(glob.glob(os.path.join(ROOT, "data", "replay", "batch", "today28_2026-*"))):
        if p.endswith(".driver.out") or not os.path.isdir(p):
            continue
        d = os.path.basename(p)[len("today28_"):]
        if d == "2026-10-19":          # quarantined (doc 119)
            continue
        out.append((d, "replay", os.path.join(p, "paper", f"{d}.json")))
    last = max(d for d, _s, _p in out)
    for p in sorted(glob.glob(os.path.join(ROOT, "data", "paper", "2026-??-??.json"))):
        d = os.path.basename(p)[:10]
        if d > last:
            out.append((d, "live", p))
    return out


def main():
    old = pickle.load(open(os.path.join(ROOT, "research", "books12dec", "out", "trades.pkl"), "rb"))
    pkl_mtime = os.path.getmtime(os.path.join(ROOT, "research", "books12dec", "out", "trades.pkl"))
    res = {"days_mine": [], "days_pkl": sorted(old), "differences": [], "broken": [], "newer_than_pkl": []}
    mine = {}
    for d, src, p in files():
        res["days_mine"].append(d)
        if os.path.getmtime(p) > pkl_mtime:
            res["newer_than_pkl"].append(p)
        J = json.load(open(p, encoding="utf-8"))
        books, dropped = {}, Counter()
        for b, x in J.items():
            if not isinstance(x, dict) or "trades" not in x or not voice(b):
                continue
            keep = []
            for t in x["trades"]:
                if t.get("exit") is None: dropped["open (no exit)"] += 1; continue
                if t.get("rr") not in ("CE", "PE"): dropped["not CE/PE"] += 1; continue
                if t.get("ret_pct") is None: dropped["no ret_pct"] += 1; continue
                if not t.get("t_in"): dropped["no t_in"] += 1; continue
                keep.append(t)
            books[b] = sorted(keep, key=lambda t: t["t_in"])
        mine[d] = {"src": src, "books": books}
        # step 5: broken data
        for b, tr in books.items():
            seen = Counter()
            for t in tr:
                e, xx = float(t["entry"] or 0), float(t["exit"] or 0)
                if e <= 0 or xx < 0:
                    res["broken"].append({"day": d, "book": b, "what": f"price entry={e} exit={xx}", "t_in": t["t_in"]})
                if t.get("t_out") is not None and t["t_out"] < t["t_in"]:
                    res["broken"].append({"day": d, "book": b, "what": "exit before entry", "t_in": t["t_in"]})
                if e > 0 and abs(100 * (xx / e - 1) - float(t["ret_pct"])) > 0.05:
                    res["broken"].append({"day": d, "book": b, "what": f"ret_pct {t['ret_pct']} != exit/entry {100*(xx/e-1):.3f}", "t_in": t["t_in"]})
                seen[(t["t_in"], t.get("key"), e, xx)] += 1
            for k, c in seen.items():
                if c > 1:
                    res["broken"].append({"day": d, "book": b, "what": f"duplicate trade x{c}", "t_in": k[0]})
        if dropped:
            res["broken"].append({"day": d, "book": "*", "what": "trades left out by the build rules: " + dict(dropped).__repr__()})
    # compare
    for d in sorted(set(mine) | set(old)):
        if d not in old or d not in mine:
            res["differences"].append({"day": d, "what": "day only in " + ("mine" if d in mine else "pkl")}); continue
        if mine[d]["src"] != old[d]["src"]:
            res["differences"].append({"day": d, "what": f"src {mine[d]['src']} vs {old[d]['src']}"})
        A, B = mine[d]["books"], old[d]["books"]
        for b in sorted(set(A) | set(B)):
            if b not in A:
                res["differences"].append({"day": d, "book": b, "what": f"book only in pkl ({len(B[b])} trades)"}); continue
            if b not in B:
                res["differences"].append({"day": d, "book": b, "what": f"book only in raw ({len(A[b])} trades)"}); continue
            a, o = A[b], B[b]
            if len(a) != len(o):
                res["differences"].append({"day": d, "book": b, "what": f"trades raw {len(a)} vs pkl {len(o)}"}); continue
            for i, (x, y) in enumerate(zip(a, o)):
                for k in ("t_in", "t_out", "entry", "exit", "ret_pct", "rr", "strike"):
                    if x.get(k) != y.get(k):
                        res["differences"].append({"day": d, "book": b, "what": f"trade {i} {k}: raw {x.get(k)} vs pkl {y.get(k)}"})
    # zero-trade books per day and day-level counts
    allb = sorted({b for d in old for b in old[d]["books"]})
    zero = {}
    for d in sorted(old):
        z = [b for b in allb if not old[d]["books"].get(b)]
        zero[d] = len(z)
    res["books_total_pkl"] = len(allb)
    res["books_with_no_trades_per_day"] = zero
    res["books_missing_per_day"] = {d: [b for b in allb if b not in old[d]["books"]] for d in sorted(old)}
    res["trades_per_day_pkl"] = {d: sum(len(v) for v in old[d]["books"].values()) for d in sorted(old)}
    res["dead_books"] = [b for b in allb if all(not old[d]["books"].get(b) for d in old)]
    json.dump(res, open(os.path.join(HERE, "rebuild_out.json"), "w"), indent=1, default=str)
    print("days mine", len(res["days_mine"]), "pkl", len(old))
    print("newer than pkl:", res["newer_than_pkl"])
    print("differences:", len(res["differences"]))
    for x in res["differences"][:80]:
        print(" ", x)
    print("broken:", len(res["broken"]))
    for x in res["broken"][:80]:
        print(" ", x)
    print("books", len(allb), "dead books", res["dead_books"])
    print("zero-trade books per day", zero)
    print("missing books", {d: v for d, v in res["books_missing_per_day"].items() if v})


if __name__ == "__main__":
    main()

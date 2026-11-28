"""s08: four diagnostics of the primary selector (cells expiry x time of day, test T1, the book's own record).

 1. The scorecard: for every candidate book, what its OWN paper trades did on day d in the cells where the selector
    passed it (PASS), failed it (FAIL) or could not judge it (THIN). No account, so no displacement.
 2. Displacement in the plain account: which c20 trades of the baseline the selector's account lost, and what the
    non-c20 trades brought.
 3. The hindsight ceiling: the same selector with the verdicts taken from ALL 13 sessions (the day itself and later
    days included). NOT a rule: it shows how large the illusion is when cells are chosen in-sample.
 4. What the c20 veto ('addveto') refused, and one more test: T5 = T1 with a mean of at least +1 % a trade.

    py -3.13 -B s08_diag.py            (about a minute and a half)
"""
import json
import os
import sys
import time

sys.path.insert(0, r"D:\ApexOptions\data\research\16nov\agents\a19_selector")
import sel
from sel import lab

HERE = os.path.dirname(os.path.abspath(__file__))
S1 = ("exp", "tod")
CAND = sel.C20 + sel.REPS

if __name__ == "__main__":
    t0 = time.time()
    base = sel.account2(sel.C20)
    out = {}

    # 1. the scorecard
    print("1. scorecard: the book's own trades on day d, by the selector's verdict for (book, cell) from the days before d")
    V = {day: sel.verdicts(day, S1, sel.T1, "book") for day in sel.DAYS}
    card = {}
    for day, book, g, c, r, _o in sel.records(S1):
        if book not in CAND:
            continue
        v = V[day].get((book, c))
        k = "PASS" if v is True else ("FAIL" if v is False else "THIN")
        e = card.setdefault(book, {"PASS": [], "FAIL": [], "THIN": []})
        e[k].append((day, r))
    print(f"{'book':18s} {'PASS n':>7s} {'days':>5s} {'mean':>7s} {'wr':>5s} {'sum':>8s} {'d+':>3s} | {'FAIL n':>7s} {'mean':>7s} {'sum':>8s} | {'THIN n':>7s} {'mean':>7s} {'sum':>8s}")
    tot = {"PASS": [], "FAIL": [], "THIN": []}
    for book in CAND:
        e = card.get(book)
        if not e:
            continue
        row = f"{book:18s}"
        for k in ("PASS", "FAIL", "THIN"):
            v = [r for _d, r in e[k]]
            if book not in sel.C20:
                tot[k] += e[k]
            if k == "PASS":
                by = {}
                for d, r in e[k]:
                    by[d] = by.get(d, 0.0) + r
                row += (f" {len(v):7d} {len(by):5d} {sum(v) / len(v):+7.2f} {sum(x > 0 for x in v) / len(v):5.2f} {sum(v):+8.1f} {sum(x > 0 for x in by.values()):3d} |" if v
                        else f" {0:7d} {0:5d} {'':>7s} {'':>5s} {'':>8s} {'':>3s} |")
            else:
                row += (f" {len(v):7d} {sum(v) / len(v):+7.2f} {sum(v):+8.1f} |" if v else f" {0:7d} {'':>7s} {'':>8s} |")
        print(row)
    for k in ("PASS", "FAIL", "THIN"):
        v = [r for _d, r in tot[k]]
        out[f"reps_{k}"] = {"n": len(v), "mean": round(sum(v) / len(v), 3), "wr": round(sum(x > 0 for x in v) / len(v), 3), "sum": round(sum(v), 1)}
    print("the 25 non-c20 candidates together:", {k: out[f"reps_{k}"] for k in ("PASS", "FAIL", "THIN")})

    # 2. displacement in the plain account
    print("\n2. displacement, primary selector, plain account (no take-over)")
    prim = sel.run(CAND, S1, sel.T1, "add", "book")
    lost_n = lost_sum = add_n = add_sum = 0
    for day in sel.DAYS:
        b = {(t["key"], t["trigger_t"]): t for t in base[day]["trades"]}
        n = {(t["key"], t["trigger_t"]): t for t in prim[day]["trades"] if t["src"] in sel.C20}
        lost = [t for k, t in b.items() if k not in n]
        new = [t for t in prim[day]["trades"] if t["src"] not in sel.C20]
        if lost or new:
            print(f"  {day}: baseline c20 trades lost {len(lost):2d} (sum of their ret {sum(t['ret_pct'] for t in lost):+7.1f} %, winners {sum(t['pnl_rs'] > 0 for t in lost)})"
                  f"   non-c20 trades taken {len(new):3d} (sum {sum(t['ret_pct'] for t in new):+7.1f} %, winners {sum(t['pnl_rs'] > 0 for t in new)})"
                  f"   day: {prim[day]['ret_day_pct']:+.1f} vs {base[day]['ret_day_pct']:+.1f}")
        lost_n += len(lost); lost_sum += sum(t["ret_pct"] for t in lost); add_n += len(new); add_sum += sum(t["ret_pct"] for t in new)
    out["displacement"] = {"c20_lost": lost_n, "c20_lost_sum_ret": round(lost_sum, 1), "non_c20_taken": add_n, "non_c20_sum_ret": round(add_sum, 1)}
    print("  total:", out["displacement"])

    # 3. the hindsight ceiling
    print("\n3. hindsight ceiling (verdicts from all 13 sessions: NOT a rule)")

    def hind(cells, takeover=False):
        Vall = sel.verdicts("9999-12-31", cells, sel.T1, "book")

        def adm(day):
            def admit(trig, m, t, taken, books):
                if m["book"] in sel.C20:
                    return None
                return None if Vall.get((m["book"], sel.cell(cells, day, t))) is True else "no"
            return admit
        return sel.account2(sel.tiered(CAND) if takeover else CAND, adm, takeover=takeover)
    for tag, cells in (("S1 exp,tod", S1), ("S4 exp,tod,er", ("exp", "tod", "er"))):
        h = hind(cells)
        print(sel.line(f"hindsight {tag}, plain", h, base))
        out[f"hindsight {tag}"] = {"sum": lab.summary(h)["sum_pct"], "diff": lab.compare(h, base, show=False)["sum_diff"]}
    print(sel.line("walk-forward S1 (the primary), plain", prim, base))

    # 4. the c20 veto, and the hurdle test T5
    print("\n4a. what mode 'addveto' refused of the c20 books (cells S1, test T1)")
    log = []
    sel.run(sel.C20, S1, sel.T1, "veto", "book", log=log)
    ref = sorted({(d, b, c) for d, b, c, v, ok in log if not ok})
    for d, b, c in ref:
        st = sel.record(b, c, d, S1)
        print(f"  {d} {b} {c}: record before that day n {st['n']} on {st['days']} days, mean {st['mean']:+.2f}, median day {st['med_day_sum']:+.1f}")
    out["c20_veto_refusals"] = [list(map(str, r)) for r in ref]
    print("\n4b. T5 = T1 with a mean of at least +1 % a trade")
    T5 = sel.T(5, 3, min_mean=1.0)
    for tag, kw in (("T5 plain", {}), ("T5 fillers + take-over", {"takeover": True})):
        r = sel.run(CAND, S1, T5, "add", "book", **kw)
        print(sel.line(f"V test {tag} [{T5['name']}]", r, base))
        c = lab.compare(r, base, show=False)
        out[tag] = {"sum": lab.summary(r)["sum_pct"], "diff": c["sum_diff"], "better": c["better"], "worse": c["worse"], "p": c["p_signflip"], "by_day": c["by_day"],
                    "owners": lab.summary(r)["owners"]}
        print("    by day:", c["by_day"]); print("    owners:", lab.summary(r)["owners"])
    json.dump(out, open(os.path.join(HERE, "s08_results.json"), "w"), indent=1)
    print(f"\n{time.time() - t0:.0f} s")

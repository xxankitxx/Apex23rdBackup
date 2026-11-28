"""s06: the same selector, with the admitted books as tier-2 FILLERS and the engine's take-over (docs/65): a c20
trigger sells the filler's trade at its bid one second later and takes the account. This removes most of the
displacement of the c20 trades, so it asks the owner's question directly: do the books a selector admits earn money in
the time the c20 family leaves idle?  Same variants as s03, one choice changed at a time.

    py -3.13 -B s06_takeover.py            (about two minutes)
"""
import json
import os
import sys
import time

sys.path.insert(0, r"D:\ApexOptions\data\research\16nov\agents\a19_selector")
import sel
from sel import lab

HERE = os.path.dirname(os.path.abspath(__file__))
S = {"S0": (), "S1": ("exp", "tod"), "S2": ("exp", "er"), "S3": ("tod", "rw"), "S4": ("exp", "tod", "er"), "S5": ("exp", "tod", "er", "rw")}
TT = {"T1": sel.T1, "T2": sel.T(8, 4), "T3": sel.T(3, 2, median_day_pos=False), "T4": sel.T(5, 3, min_wr=0.5)}
CAND = sel.C20 + sel.REPS


def all_books():
    bt = lab.books_table().set_index("book")
    return sel.C20 + [b for b in bt.index if b not in sel.C20 and bt.loc[b, "family"] not in ("account", "control", "raw") and b not in sel.CONTROLS]


if __name__ == "__main__":
    t0 = time.time()
    base = sel.account2(sel.C20)
    assert abs(lab.summary(base)["sum_pct"] - 935.5) < 0.05, lab.summary(base)["sum_pct"]
    out = {}

    def rec(tag, res):
        s = lab.summary(res)
        c = lab.compare(res, base, show=False)
        nc = [t for d in res for t in res[d]["trades"] if t["src"] not in sel.C20]
        c12 = sum(res[d]["ret_day_pct"] - base[d]["ret_day_pct"] for d in sel.DAYS[:-1])
        out[tag] = {"sum": s["sum_pct"], "ex_best": s["sum_without_best_day"], "days_up": s["days_up"], "worst": s["worst_day"], "trades": s["trades"],
                    "winners": s["winners"], "losers": s["losers"], "diff": c["sum_diff"], "better": c["better"], "worse": c["worse"],
                    "same": c["same"], "p": c["p_signflip"], "by_day": s["by_day"], "diff_by_day": c["by_day"], "non_c20_trades": len(nc),
                    "non_c20_days": len({d for d in res for t in res[d]["trades"] if t["src"] not in sel.C20}),
                    "non_c20_winners": sum(t["pnl_rs"] > 0 for t in nc), "non_c20_sum_ret": round(sum(t["ret_pct"] for t in nc), 1),
                    "takeovers": sum(res[d]["counts"].get("takeover", 0) for d in res), "diff_without_16nov": round(c12, 1),
                    "last5": round(sum(res[d]["ret_day_pct"] for d in sel.DAYS[-5:]), 1), "owners": s["owners"]}
        print(sel.line(tag, res, base), f" last5 {out[tag]['last5']:+6.1f}  diff w/o 16 Nov {c12:+7.1f}", flush=True)
        return res

    ALL = all_books()
    print("--- rivals (fillers at tier 2, take-over on) ---")
    rec("R0 baseline: the c20 pool only", base)
    rec("R1 every candidate a filler, always (25)", sel.account2(sel.tiered(CAND), takeover=True))
    rec(f"R2 every book a filler, always ({len(ALL) - 5})", sel.account2(sel.tiered(ALL), takeover=True))
    print("--- the primary definition ---")
    prim = rec("V01 PRIMARY S1/T1/book/add", sel.run(CAND, S["S1"], sel.T1, "add", "book", takeover=True))
    print("--- the cells ---")
    for k in ("S0", "S2", "S3", "S4", "S5"):
        rec(f"V cells {k}{S[k]}/T1/book/add", sel.run(CAND, S[k], sel.T1, "add", "book", takeover=True))
    print("--- the test ---")
    for k in ("T2", "T3", "T4"):
        rec(f"V test {k} [{TT[k]['name']}]", sel.run(CAND, S["S1"], TT[k], "add", "book", takeover=True))
    print("--- the evidence ---")
    rec("V evidence = signal group", sel.run(CAND, S["S1"], sel.T1, "add", "group", takeover=True))
    rec("V evidence = book, last 5 sessions only", sel.run(CAND, S["S1"], sel.T1, "add", "book", lookback=5, takeover=True))
    print("--- the mode ---")
    rec("V mode addveto (c20 refused where it FAILS)", sel.run(CAND, S["S1"], sel.T1, "addveto", "book", takeover=True))
    print("--- the candidate list ---")
    rec(f"V every book as candidate ({len(ALL) - 5})", sel.run(ALL, S["S1"], sel.T1, "add", "book", takeover=True))
    rec("V placebo: the 10 control books as fillers", sel.run(sel.C20 + sel.CONTROLS, S["S1"], sel.T1, "add", "book", takeover=True))
    rec("  (rival) the 10 controls as fillers, always", sel.account2(sel.tiered(sel.C20 + sel.CONTROLS), takeover=True))

    json.dump(out, open(os.path.join(HERE, "s06_results.json"), "w"), indent=1)
    print(f"\n{len(out)} account runs, {time.time() - t0:.0f} s")
    print("\nprimary with take-over, day by day (selector - baseline):")
    lab.compare(prim, base)
    add = [k for k in out if k.startswith("V") and "placebo" not in k]
    import statistics
    d = [out[k]["diff"] for k in add]
    print(f"{len(add)} selector variants: diff vs baseline min {min(d):+.0f}, median {statistics.median(d):+.0f}, max {max(d):+.0f}; above zero {sum(x > 0 for x in d)}; "
          f"more days better than worse {sum(out[k]['better'] > out[k]['worse'] for k in add)}")

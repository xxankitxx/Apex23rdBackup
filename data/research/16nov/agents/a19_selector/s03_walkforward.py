"""s03: the selector in the account, walk-forward over the 13 discovery sessions (lab.account, one day at a time,
the verdicts for day d built from the days before d only).

The primary definition was fixed BEFORE this script was run (see REPORT.md): candidates = the five c20 books then one
base book per signal (sel.REPS); cells = expiry-or-not x morning/midday/afternoon; test T1 = at least 5 trades on at
least 3 earlier days, positive mean, positive median day; evidence = the book's own record; mode 'add' = the c20 books
trade as today and every other book needs a PASS. Every other line varies ONE of those choices.

    py -3.13 -B s03_walkforward.py            (about two minutes)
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
    bt = lab.books_table()
    out = [b for b in bt["book"] if b not in sel.C20 and bt.set_index("book").loc[b, "family"] not in ("account", "control", "raw")
           and b not in sel.CONTROLS]
    return sel.C20 + out


if __name__ == "__main__":
    t0 = time.time()
    base = lab.account()
    out = {}

    def rec(tag, res):
        s = lab.summary(res)
        c = lab.compare(res, base, show=False)
        nc = [t for d in res for t in res[d]["trades"] if t["src"] not in sel.C20]
        out[tag] = {"sum": s["sum_pct"], "ex_best": s["sum_without_best_day"], "days_up": s["days_up"], "worst": s["worst_day"], "trades": s["trades"],
                    "winners": s["winners"], "losers": s["losers"], "diff": c["sum_diff"], "better": c["better"], "worse": c["worse"],
                    "same": c["same"], "p": c["p_signflip"], "by_day": s["by_day"], "diff_by_day": c["by_day"], "non_c20_trades": len(nc),
                    "non_c20_days": len({d for d in res for t in res[d]["trades"] if t["src"] not in sel.C20}),
                    "non_c20_winners": sum(t["pnl_rs"] > 0 for t in nc), "non_c20_sum_ret": round(sum(t["ret_pct"] for t in nc), 1),
                    "last5": round(sum(res[d]["ret_day_pct"] for d in sel.DAYS[-5:]), 1), "owners": s["owners"]}
        print(sel.line(tag, res, base), f" last5 {out[tag]['last5']:+6.1f}", flush=True)
        return res

    print("--- rivals ---")
    rec("R0 baseline: the c20 pool only", base)
    rec("R1 every candidate, always (30 books)", lab.account(members=CAND))
    ALL = all_books()
    rec(f"R2 every book, always ({len(ALL)} books)", lab.account(members=ALL))
    rec("R3 c20_9y alone", lab.account(members=["c20_9y"]))

    print("--- the primary definition ---")
    prim = rec("V01 PRIMARY S1/T1/book/add", sel.run(CAND, S["S1"], sel.T1, "add", "book"))
    print("--- one choice changed at a time: the cells ---")
    for k in ("S0", "S2", "S3", "S4", "S5"):
        rec(f"V cells {k}{S[k]}/T1/book/add", sel.run(CAND, S[k], sel.T1, "add", "book"))
    print("--- the test ---")
    for k in ("T2", "T3", "T4"):
        rec(f"V test {k} [{TT[k]['name']}]", sel.run(CAND, S["S1"], TT[k], "add", "book"))
    print("--- the evidence ---")
    rec("V evidence = signal group", sel.run(CAND, S["S1"], sel.T1, "add", "group"))
    rec("V evidence = book, last 5 sessions only", sel.run(CAND, S["S1"], sel.T1, "add", "book", lookback=5))
    print("--- the mode ---")
    rec("V mode addveto (c20 refused where it FAILS)", sel.run(CAND, S["S1"], sel.T1, "addveto", "book"))
    rec("V mode pure (c20 must PASS too)", sel.run(CAND, S["S1"], sel.T1, "pure", "book"))
    rec("V mode pure, S0 (whole-book record)", sel.run(CAND, S["S0"], sel.T1, "pure", "book"))
    rec("V mode addveto, evidence group", sel.run(CAND, S["S1"], sel.T1, "addveto", "group"))
    print("--- the candidate list ---")
    rec(f"V every book as candidate ({len(ALL)})", sel.run(ALL, S["S1"], sel.T1, "add", "book"))
    rec("V placebo: c20 + the 10 control books", sel.run(sel.C20 + sel.CONTROLS, S["S1"], sel.T1, "add", "book"))
    rec("  (rival) c20 + the 10 controls, always", lab.account(members=sel.C20 + sel.CONTROLS))
    print("--- the selector as a veto on the c20 pool only (members = the five c20 books) ---")
    for k in ("S1", "S2", "S3", "S4", "S5"):
        rec(f"V c20 veto {k}{S[k]}/T1/book", sel.run(sel.C20, S[k], sel.T1, "veto", "book"))
    rec("V c20 veto S1/T1/group", sel.run(sel.C20, S["S1"], sel.T1, "veto", "group"))
    rec("V c20 veto S1/T3/book", sel.run(sel.C20, S["S1"], TT["T3"], "veto", "book"))

    json.dump(out, open(os.path.join(HERE, "s03_results.json"), "w"), indent=1)
    print(f"\n{len(out)} account runs, {time.time() - t0:.0f} s")
    print("\nprimary, day by day (selector - baseline):")
    lab.compare(prim, base)
    print("primary: who owned the trades:", out["V01 PRIMARY S1/T1/book/add"]["owners"])

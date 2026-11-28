"""s09: a SECOND filler behind the first (the first filler trades only with vwap_side_with True, as s10 found). First filler F1 = a t28-type book (run for lvl_trail_re, the family base, and
for t28_fill, the family's busiest compliant book). Every other book outside the t28 / lvl / c20 families is tried
behind it: pool = LIVE_POOL + [F1, book]. The increment is measured against LIVE_POOL + [F1], in both treatments
(pool = the engine's rule today; pre = c20 preempts a filler; fillers never preempt each other).
The engine's delta floor is applied to every filler trade. Writes second_filler.csv.

    py -3.13 -B data/research/16nov/agents/a10_idle/s09_second_filler.py
"""
import os
import sys
import time

import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import idle_lib as IL  # noqa: E402
from idle_lib import lab  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
pd.set_option("display.width", 260)
pd.set_option("display.max_rows", 400)
IN_SAMPLE = {"p02_clock", "p02_top1", "p02_ctl_mom", "p05_adaptive"}       # forecast artefact fitted on these very sessions (config.py)


F1S = ("lvl_trail_re", "t28_fill")


def delta_ok(w, t, m, trig, taken):
    """the engine's delta floor on every filler; the FIRST filler (a t28-type book) also needs the futures on the
    trade's side of their VWAP (s10)."""
    d = w.get("delta")
    if d is None:
        d = t.get("delta_in")
    if not (d is None or abs(float(d)) >= 0.52 - 1e-9):
        return False
    if m["book"] in F1S:
        return w["vwap_side_with"] is True
    return True


def main():
    t0 = time.time()
    base = IL.base()
    dl = pd.read_csv(os.path.join(HERE, "delta_floor.csv"), index_col=0)
    fam = dl["family"].to_dict()
    bt = lab.books_table().set_index("book")
    adm = IL.filler_admit(delta_ok)
    cands = [b for b in dl.index if fam[b] not in ("t28", "lvl", "c20", "c20_twin", "account", "raw") and b not in lab.LIVE_POOL]
    rows = []
    for f1 in F1S:
        p1 = lab.account(members=lab.LIVE_POOL + [f1], admit=adm)
        q1 = IL.sim_preempt([f1], admit=adm)
        e1p, e1q = IL.effect(p1, base, [f1], n_perm=500), IL.effect(q1, base, [f1], n_perm=500)
        print(f"F1 {f1}: pool {e1p['diff']:+.1f} ({e1p['better']}/{e1p['worse']}), pre {e1q['diff']:+.1f} ({e1q['better']}/{e1q['worse']})", flush=True)
        for b in cands:
            p2 = lab.account(members=lab.LIVE_POOL + [f1, b], admit=adm)
            q2 = IL.sim_preempt([f1, b], admit=adm)
            ep, eq = IL.effect(p2, p1, [b], n_perm=300), IL.effect(q2, q1, [b], n_perm=300)
            rows.append({"f1": f1, "book": b, "family": fam[b], "control": bool(bt.loc[b, "control"]) or "_ctl_" in b or b in IN_SAMPLE,
                         "pool_inc": ep["diff"], "pool_bw": f"{ep['better']}/{ep['worse']}", "pool_wo_best": ep["diff_wo_best"],
                         "pre_inc": eq["diff"], "pre_bw": f"{eq['better']}/{eq['worse']}", "pre_wo_best": eq["diff_wo_best"], "pre_p": eq["p"],
                         "pre_last5": eq["last5_diff"], "fn": eq["f_n"], "fdays": eq["f_days"], "fdays_pos": eq["f_days_pos"],
                         "fsum": eq["f_sum_ret"], "fwin": eq["f_win"]})
        print(f1, "done", round(time.time() - t0, 1), flush=True)
    out = pd.DataFrame(rows)
    out.to_csv(os.path.join(HERE, "second_filler.csv"), index=False)
    for f1 in ("lvl_trail_re", "t28_fill"):
        x = out[out.f1 == f1].sort_values("pre_inc", ascending=False)
        print(f"\nSECOND FILLER behind {f1} (sorted by the preempt increment)")
        print(x.drop(columns=["f1"]).to_string(index=False))
        ok = x[(x.fn >= 10) & (x.fdays >= 5) & (x.pre_inc > 0) & (x.pre_wo_best > 0) & (x.pre_bw.map(lambda s: int(s.split('/')[0]) >= int(s.split('/')[1])))]
        print("  clear the README bar as a second filler (pre):", ", ".join(f"{r.book}{'(control/in-sample)' if r.control else ''}" for r in ok.itertuples()))
        okp = x[(x.fn >= 10) & (x.fdays >= 5) & (x.pool_inc > 0) & (x.pool_wo_best > 0) & (x.pool_bw.map(lambda s: int(s.split('/')[0]) >= int(s.split('/')[1])))]
        print("  clear it under the engine's rule today (pool):", ", ".join(f"{r.book}{'(control/in-sample)' if r.control else ''}" for r in okp.itertuples()))


if __name__ == "__main__":
    main()

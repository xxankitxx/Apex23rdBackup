"""a06 stage 5: the leading fillers on other conductors (each against its own plain B + G)."""
import json, os, time
import fkit as F
BK, K = F.BK, F.K; t0 = time.time(); out = {}
base_by, _ = BK.run(BK.CONDUCTORS["four"])
SETS = {"pb45_ab": {"spot_pb45": dict(mode="ab")}, "t28fwd_c30": {"t28_fwd": dict(mode="c", c_min=30)}, "fade3x_always": {"fade3x": dict(mode="always")}, "c9s_c15": {"c20_9s": dict(mode="c", c_min=15)}}
for cn in ("c9s", "cxe", "clock", "ts_three", "c9s_three"):
    b0, r0, _ = F.mrun({}, base=cn); e0 = F.mbrief(b0, r0, {}, base_by); out[cn] = {"plain_BG": e0}
    print(f"{cn:10s} plain B+G  L{e0['all36']['lost']}/{e0['all36']['trades']} {e0['all36']['end_rs']/1e7:9.2f}cr")
    for nm, fl in SETS.items():
        if cn in ("c9s", "c9s_three", "cxe", "clock") and "c20_9s" in fl:
            continue
        by, ref, _ = F.mrun(fl, base=cn); r = F.mbrief(by, ref, fl, base_by); r["days_better_worse_same_vs_own_BG"] = F.days_vs(by, b0)
        r["x_vs_own_BG"] = {k: round(r[k]["end_rs"] / e0[k]["end_rs"], 2) for k in ("all36", "live10", "first18", "last18", "no_big_days", "real_costs")}; out[cn][nm] = r
        f = list(r["fill_all36"].values())[0]
        print(f"   {nm:14s} L{r['all36']['lost']}/{r['all36']['trades']} {r['all36']['end_rs']/1e7:9.2f}cr x {r['x_vs_own_BG']} fill {f['lost']}/{f['trades']} big {f['big_wins_20pct']} days {r['days_better_worse_same_vs_own_BG']}", flush=True)
json.dump(out, open(os.path.join(F.HERE, "p5_other.json"), "w"), indent=1); print(round(time.time() - t0), "s")

"""a06 stage 4: placebo (same book, same days, same total length and sides, random times) and the book's own paper record in and out of the window."""
import json, os, sys, time
import numpy as np
import fkit as F
BK, K = F.BK, F.K; t0 = time.time(); P = sys.argv[1] if len(sys.argv) > 1 else "spot_pb45"; MODE = sys.argv[2] if len(sys.argv) > 2 else "ab"; N = int(sys.argv[3]) if len(sys.argv) > 3 else 40
cfg = {"ab": dict(mode="ab"), "a": dict(mode="a"), "c15": dict(mode="c", c_min=15), "c30": dict(mode="c", c_min=30)}[MODE]
base_by, _ = BK.run(BK.CONDUCTORS["four"]); bg_by, bg_ref, _ = F.mrun({}); bg = K.evaluate(bg_by)["all36"]["end_rs"]
by, ref, _ = F.mrun({P: cfg}); real = F.mbrief(by, ref, {P: cfg}, base_by)
W = F.windows_of(by, cfg["mode"], c_min=cfg.get("c_min", 30), filler=P)
mins = sum(e - s for ws in W.values() for s, e, _ in ws) / 60.0
out = {"book": P, "window": MODE, "real": {"x_vs_BG": round(real["all36"]["end_rs"] / bg, 2), "fill": real["fill_all36"][P]}, "window_days": len(W), "window_minutes_total": round(mins), "placebo": []}
# the book's own paper trades (no account in the way): inside the real windows (same side) vs the rest
D = BK.C.load(); ins, outs = [], []
for d in K.DAYS:
    for t in D[d]["books"].get(P, []):
        r = 100.0 * (float(t["exit"]) / float(t["entry"]) - 1.0); tr = float(t["t_in"])
        (ins if any(s <= tr < e and (sd is None or sd == t["rr"]) for s, e, sd in W.get(d, ())) else outs).append(r)
st = lambda v: {"trades": len(v), "lost": sum(x <= 0 for x in v), "big_wins_20pct": sum(x >= 20 for x in v), "avg_pct": round(float(np.mean(v)), 2) if v else None}
out["paper_inside_window"] = st(ins); out["paper_outside_window"] = st(outs)
print(P, MODE, "real x", out["real"]["x_vs_BG"], out["real"]["fill"], "| window days", len(W), "minutes", round(mins)); print("paper inside", out["paper_inside_window"], "outside", out["paper_outside_window"])
for seed in range(N):
    c2 = dict(cfg); c2["windows"] = F.shuffle_windows(W, seed); c2["exempt2"] = "b" in cfg["mode"]
    b2, r2, _ = F.mrun({P: c2}); f = F.fstats(b2, P); x = K.evaluate(b2)["all36"]["end_rs"] / bg
    out["placebo"].append({"seed": seed, "x_vs_BG": round(x, 3), "trades": f["trades"], "lost": f["lost"], "big_wins": f["big_wins_20pct"]})
    if time.time() - t0 > 85:
        print("stopped at seed", seed); break
xs = [p["x_vs_BG"] for p in out["placebo"]]
out["placebo_summary"] = {"runs": len(xs), "median_x": round(float(np.median(xs)), 2), "best_x": max(xs), "share_above_1": round(float(np.mean([x > 1 for x in xs])), 2), "runs_at_or_above_real": sum(x >= out["real"]["x_vs_BG"] for x in xs),
                          "trades_total": sum(p["trades"] for p in out["placebo"]), "lost_total": sum(p["lost"] for p in out["placebo"]), "big_wins_total": sum(p["big_wins"] for p in out["placebo"])}
print(out["placebo_summary"])
json.dump(out, open(os.path.join(F.HERE, f"p4_placebo_{P}_{MODE}.json"), "w"), indent=1); print(round(time.time() - t0), "s")

"""a01: the unseen checks for the best rules. Writes checks.json."""
import akit as A, numpy as np, json, hashlib, sys
P = lambda who, reading, thr, low=True: {"who": who, "reading": reading, "thr": float(thr), "low": low}
RULES = {
 "G only": [],
 "B + G (14.53)": [P("lead", "iv", A.BK.THR)],
 "A line 15.0": [P("lead", "iv", 15.0)],
 "A2 line 15.5": [P("lead", "iv", 15.5)],
 "C line 15.0 or hour-drop 1.0": [P("lead", "iv", 15.0), P("lead", "d_iv_3600", -1.0)],
 "C0 B or hour-drop 1.0": [P("lead", "iv", A.BK.THR), P("lead", "d_iv_3600", -1.0)],
}
out = {}
part = sys.argv[1]
if part == "cond":
    for c in ("four", "c9s", "cxe", "clock", "ts_three", "c9s_three"):
        b0 = A.base(c); s0 = A.BK.K.evaluate(b0)["all36"]; out[c] = {"no rule": [s0["lost"], s0["trades"], s0["end_rs"]]}
        for nm, parts in RULES.items():
            o, sc, by, ref = A.go({"name": nm, "parts": parts, "cond": c}); r = A.row({"name": nm}, o)
            out[c][nm] = {k: r[k] for k in ("lost", "trades", "end", "fall", "live", "first18", "last18", "nobig", "costs", "days", "refused", "f_refused")}
            print("%-10s %-30s L%3d/%3d Rs %8.1f cr live %5.2f L f18 %6.1f l18 %6.1f costs %5.2f cr days +%d-%d f %s" % (c, nm, r["lost"], r["trades"], r["end"] / 1e7, r["live"] / 1e5, r["first18"] / 1e5, r["last18"] / 1e5, r["costs"] / 1e7, r["days"][0], r["days"][1], r["f_refused"]))
if part == "placebo":
    # refuse Leader trades at random, G kept. (a) any Leader trade, (b) only Leader trades 3+ days from expiry (where every low-volatility trade sits)
    g = A.BK.g_rule()
    def plc(seed, p, far):
        def rule(day, trig, m, t, closed, ctx):
            if m["book"] != ctx["lead"]: return None
            if far and not (A.val(day, m["book"], t, "dte") >= 3): return None
            h = int(hashlib.md5(("%d %s %d" % (seed, day, round(float(t["t_in"])))).encode()).hexdigest()[:8], 16) / 0xffffffff
            return "F: placebo" if h < p else None
        return A.BK.both(g, rule)
    for nm, p, far in (("any Leader trade, 1 in 4", 0.25, False), ("Leader trade 3+ days from expiry, 6 in 10", 0.6, True)):
        res = []
        for s in range(40):
            by, ref = A.BK.run(A.BK.CONDUCTORS["four"], plc(s, p, far)); o, sc = A.BK.summary(by, ref, A.base())
            fr = [r for r in ref if r["rule"].startswith("F:")]
            res.append([o["all36"]["end_rs"], o["all36"]["lost"], o["all36"]["trades"], len(fr), sum(r["ret_pct"] <= 0 for r in fr), sum(r["ret_pct"] >= 20 for r in fr)])
        a = np.array(res, float); e = np.sort(a[:, 0])
        out[nm] = {"runs": 40, "median_end": float(np.median(e)), "p10_end": float(e[4]), "p90_end": float(e[35]), "max_end": float(e[-1]), "beat_B+G_3869237074": int((e > 3869237074).sum()), "beat_line15_5108502641": int((e > 5108502641).sum()),
                   "avg_refused": float(a[:, 3].mean()), "avg_losers_refused": float(a[:, 4].mean()), "avg_big_wins_refused": float(a[:, 5].mean()), "runs_refusing_no_big_win": int((a[:, 5] == 0).sum())}
        print(nm, json.dumps(out[nm]))
old = json.load(open("checks.json")) if __import__("os").path.exists("checks.json") else {}
old[part] = out; json.dump(old, open("checks.json", "w"), indent=1)

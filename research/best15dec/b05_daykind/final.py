"""b05: the rules put forward, every figure, saved with AK.save. Run: APEX_PORT=9015 py -3.13 final.py"""
from h import *
import math
NB = ["noise_brk"]
_at = dk.at
def at2(day, when):
    s = _at(day, when); s["day"] = day; return s
dk.at = at2
def ck(m, f): return lambda s, t: s["sec"] >= m * 60 and f(dk.clock(s["day"], m), t)
quiet = ck(30, lambda c, t: c["rngrel"] < 0.5)
RULES = {
 "b05_quiet_start": ("Breakout (noise_brk) takes no trade after 09:45 on a day whose first 30 minutes' range of the future is under half the average full-day range of the previous five taped days",
                     mk(NB, None, quiet)),
 "b05_quiet_start_no_puts": ("Breakout: no puts at all, and no calls after 09:45 on a quiet-start day (first 30 minutes' range under half the five-day average day range)",
                     mk(NB, None, lambda s, t: quiet(s, t) or t["rr"] == "PE")),
 "b05_quiet_start_with_m45": ("Breakout: nothing after a quiet start (as above), and from 10:00 only on the side the future moved in its first 45 minutes (by 0.15 % or more)",
                     mk(NB, None, lambda s, t: quiet(s, t) or al(s, t, "m45") < 0.15)),
 "b05_breakout_no_puts": ("Breakout takes no puts", mk(NB, "PE", lambda s, t: True)),
 "b05_flat30_no_puts": ("No book buys a put after 09:45 on a day whose first 30 minutes ended within 0.15 % of the open", mk(None, "PE", lambda s, t: abs(s["m30"]) < 0.15)),
 "b05_breakout_not_against_yesterday": ("Breakout takes no trade against yesterday's open-to-close direction of the future", mk(NB, None, lambda s, t: al(s, t, "ydir") < 0)),
}
if __name__ == "__main__":
    A = AK.alpha(); pa = {r["day"]: r["day_pct"] for r in A["sc"]["day_by_day"]}; out = {}
    qd = [d for d in AK.K.DAYS if dk.clock(d, 30)["rngrel"] < 0.5]; print("quiet-start days", len(qd), qd)
    fd = [d for d in AK.K.DAYS if abs(dk.clock(d, 30)["now"]) < 0.15]; print("flat-30 days", len(fd), fd)
    for name, (how, rule) in RULES.items():
        by, ref = AK.run(extra=rule); o = AK.score(by, ref); t2 = AK.two(extra=rule); print(AK.line(name, o, t2)); sc = AK.save(HERE, name, by, how, ref)
        pn = {r["day"]: r["day_pct"] for r in sc["day_by_day"]}; key = lambda x: (x.get("src") or x.get("book"), round(float(x["t_in"])))
        ch = [d for d in AK.K.DAYS if {key(x) for x in by[d]} != {key(x) for x in A["by"][d]}]
        ratio = sorted(((1 + pn[d] / 100) / (1 + pa[d] / 100), d) for d in ch); lg = sum(math.log(r) for r, _ in ratio)
        new = [r for r in ref if (r["day"], r["time"], r["book"]) not in A["keys"]]
        best = ratio[-1] if ratio else (1, None)
        rec = {"how": how, "lost": o["all36"]["lost"], "trades": o["all36"]["trades"], "lost_change": o["lost_change"], "end_rs": o["all36"]["end_rs"], "x": o["x"], "x_first18": o["x_first18"], "x_last18": o["x_last18"],
               "x_live": o["x_live"], "x_nobig": o["x_nobig"], "x_costs": o["x_costs"], "deepest_fall_pct": o["all36"]["deepest_fall_pct"], "refused_losers_small_big": o["extra_refused"], "big_wins": [o["big_wins"], o["alpha_big_wins"]],
               "days_better_worse_same": o["days"], "passes": o["passes"], "passes_strict": o["passes_strict"], "refusal_days": sorted({r["day"] for r in new}), "n_refusal_days": len({r["day"] for r in new}),
               "day_ratios": [[d, round(r, 3)] for r, d in ratio], "x_without_best_day": round(o["x"] / best[0], 3), "best_day": best[1],
               "dec14_15": {"lost": t2["lost"], "trades": t2["trades"], "end_rs": t2["end_rs"], "refused": [(r["day"], r["time"], r["book"], r["side"], r["ret_pct"]) for r in t2["refused"] if "daykind" in r["rule"]]}}
        out[name] = rec; print("   refusal days", rec["n_refusal_days"], "| x without best day", rec["x_without_best_day"], best, "| 14-15 refused", rec["dec14_15"]["refused"])
    json.dump(out, open(os.path.join(HERE, "final_figures.json"), "w"), indent=1, default=str)

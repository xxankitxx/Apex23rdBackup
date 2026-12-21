import akit as A, numpy as np, sys
READ = ["atm", "iv_vs_open", "atm_vs_open", "d_iv_900", "d_iv_3600", "d_atm_900", "d_atm_3600", "atm_day_pos", "iv_vs_daymed", "skew_iv", "iv_vs_atm",
        "iv_vs_prevclose", "atm_vs_prevclose", "iv_vs_prevmid", "iv_vs_prevopen", "dte", "theta_pct_min"]
P = lambda who, reading, thr, low=True: {"who": who, "reading": reading, "thr": float(thr), "low": low}
B = P("lead", "iv", A.BK.THR)
vals = {r: [] for r in READ}
for d in A.DAYS:
    for t in A.BK.C.load()[d]["books"].get("ts_c20_9y", []):
        for r in READ:
            v = A.val(d, "ts_c20_9y", t, r)
            if v is not None and np.isfinite(v): vals[r].append(float(v))
V = []
for r in READ:
    for low, qs in ((True, (10, 20, 30, 40, 50, 60, 75)), (False, (90, 80, 70, 60, 50, 40, 25))):
        for q in qs:
            thr = float(np.percentile(vals[r], q)); s = "<" if low else ">"
            V.append({"name": "lead %s%s%.4g (q%d) alone" % (r, s, thr, q), "parts": [P("lead", r, thr, low)]})
            V.append({"name": "B or lead %s%s%.4g (q%d)" % (r, s, thr, q), "parts": [B, P("lead", r, thr, low)]})
            V.append({"name": "B and lead %s%s%.4g (q%d)" % (r, s, thr, q), "parts": [B, P("lead", r, thr, low)], "mode": "and"})
if __name__ == "__main__":
    print(len(V)); A.sweep(V, "r2.jsonl")

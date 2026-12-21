import akit as A, numpy as np
P = lambda who, reading, thr, low=True: {"who": who, "reading": reading, "thr": float(thr), "low": low}
V = []
for x in (2.5, 3, 3.5, 4, 4.5, 5, 5.5, 6): V.append({"name": "lead dte>%.1f alone" % x, "parts": [P("lead", "dte", x, False)]})
for x in (-0.035, -0.03, -0.028, -0.026, -0.024, -0.022, -0.02, -0.019): V.append({"name": "lead theta>%.3f alone" % x, "parts": [P("lead", "theta_pct_min", x, False)]})
for x in np.arange(13, 16.01, 0.25): V.append({"name": "lead atm<%.2f alone" % x, "parts": [P("lead", "atm", x)]})
for L in (A.BK.THR, 15.0, 15.5):
    B = P("lead", "iv", L)
    for x in np.arange(-1.6, -0.39, 0.15):
        V.append({"name": "iv<%.2f or d_iv_3600<%.2f" % (L, x), "parts": [B, P("lead", "d_iv_3600", x)]})
        V.append({"name": "iv<%.2f or d_atm_3600<%.2f" % (L, x), "parts": [B, P("lead", "d_atm_3600", x)]})
    for x in (0, 0.02, 0.05, 0.063, 0.08, 0.1, 0.15, 0.2, 0.3): V.append({"name": "iv<%.2f and atm_day_pos>%.3f" % (L, x), "parts": [B, P("lead", "atm_day_pos", x, False)], "mode": "and"})
    for x in (-0.5, -0.4, -0.3, -0.2, -0.12, 0, 0.1): V.append({"name": "iv<%.2f and d_atm_900>%.2f" % (L, x), "parts": [B, P("lead", "d_atm_900", x, False)], "mode": "and"})
    for x in (3.5, 4.5, 5.5): V.append({"name": "iv<%.2f and dte>%.1f" % (L, x), "parts": [B, P("lead", "dte", x, False)], "mode": "and"})
    for x in (4.5, 5.5): V.append({"name": "iv<%.2f and dte<%.1f" % (L, x), "parts": [B, P("lead", "dte", x, True)], "mode": "and"})
if __name__ == "__main__":
    print(len(V)); A.sweep(V, "r3.jsonl")

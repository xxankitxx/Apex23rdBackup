import akit as A, numpy as np, sys
V = []
P = lambda who, reading, thr, low=True: {"who": who, "reading": reading, "thr": float(thr), "low": low}
V.append({"name": "G only", "parts": []})
V.append({"name": "B only (no G) 14.53", "parts": [P("lead", "iv", A.BK.THR)], "g": False})
for thr in np.arange(11.5, 19.01, 0.25): V.append({"name": "lead iv<%.2f" % thr, "parts": [P("lead", "iv", thr)]})
for thr in np.arange(14.0, 15.21, 0.05): V.append({"name": "lead iv<%.2f fine" % thr, "parts": [P("lead", "iv", thr)]})
V.append({"name": "lead iv<14.5308 (B+G)", "parts": [P("lead", "iv", A.BK.THR)]})
for who in ("spot_orb45", "apex_edge", "noise_brk", "rest", "all"):
    for thr in np.arange(12.0, 18.01, 0.5):
        V.append({"name": "%s iv<%.1f alone" % (who, thr), "parts": [P(who, "iv", thr)]})
        if who != "all": V.append({"name": "B + %s iv<%.1f" % (who, thr), "parts": [P("lead", "iv", A.BK.THR), P(who, "iv", thr)]})
if __name__ == "__main__":
    A.sweep(V, "r1.jsonl")

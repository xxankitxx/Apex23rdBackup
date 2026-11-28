"""the corrected arithmetic (theta as drag; pullback book C 0.82, S 0.24; opening-range book none) on the REAL fills."""
import json, math, sys, numpy as np
import fplab as L
from an9 import fp
FL = L.FL
A = json.load(open(r"D:\ApexOptions\research\audits\doc115_results\audit.json"))
E, O = [], []
for t in A["source_trades"]:
    D = FL.load_day(t["day"])
    if D is None or not t.get("iv_in"): continue
    i = int(round(t["tin"] - D["t_open"])); io = int(round(t["tout"] - D["t_open"]))
    fw = FL._ffill0(np.asarray(D["fwd"], float)); call = t["side"] == "CE"; K = float(t["key"].split("|")[3]); d = 1 if call else -1
    if not np.isfinite(fw[i]): continue
    dl, gm, th = (float(x) for x in FL.greeks(fw[i], K, D["T"][i], float(t["iv_in"]) / 100, call))
    v = L.var_min(fw, i)
    if not v: continue
    k = int(np.argmin(np.abs(D["K"] - K))); c = 0 if call else 1
    q = D["opt"][:, k, c].astype(float); bid = q[:, 0]; e = t["entry"]; b0 = bid[i] if np.isfinite(bid[i]) else e
    if t["book"] == "apex_edge":
        P = {X: fp(e, b0, dl, gm, th, math.sqrt(v), 30.0, X, 10.0, 0.82, 0.24) for X in (10, 20, 30)}
        r = 100 * (bid[i + 1: io + 1] / e - 1); pk = np.nanmax(r) if np.isfinite(r).any() else np.nan
        E.append(dict(day=t["day"], P=P, tgt=t["reason"].startswith("TARGET"), stp=t["reason"].startswith("STOP"), h10=pk >= 10, ret=t["ret"]))
    else:
        sp = D["sis"][:, 2].astype(float)
        if np.isfinite(sp).mean() < 0.8: sp = np.asarray(D["fwd"], float)
        sp = FL._ffill0(sp); hi, lo = np.nanmax(sp[:2701]), np.nanmin(sp[:2701]); edge = lo if d > 0 else hi
        mins = (L.R_FLAT - i) / 60.0
        if mins <= 1: continue
        P = {X: fp(e, b0, dl, gm, th, math.sqrt(v), mins, X, 20.0, 1.0, 0.0, abs(sp[i] - edge)) for X in (10, 20, 30)}
        r = 100 * (bid[i + 1: L.R_FLAT + 1] / e - 1); s2 = sp[i + 1: L.R_FLAT + 1]
        with np.errstate(invalid="ignore"): st = (r <= -20) | ((s2 - edge) * d <= 0)
        ks = int(np.argmax(st)) if st.any() else len(r); seg = r[:ks + 1]; pk = np.nanmax(seg) if np.isfinite(seg).any() else np.nan
        rr = 100 * (bid[i + 1: io + 1] / e - 1); pk_held = np.nanmax(rr) if np.isfinite(rr).any() else np.nan
        O.append(dict(day=t["day"], P=P, pk=pk, pk_held=pk_held, stopped=bool(st.any()), ret=t["ret"], reason=t["reason"][:12]))
n = len(E); print("REAL pullback-book fills:", n)
for X, key in ((10, "h10"), (20, "tgt")):
    print("  +%d %%: predicted %.1f happened %.1f" % (X, 100 * np.mean([r["P"][X][0] for r in E]), 100 * np.mean([r[key] for r in E])))
print("  stop first: predicted %.1f happened %.1f ; clock: predicted %.1f happened %.1f" % (100 * np.mean([r["P"][20][1] for r in E]), 100 * np.mean([r["stp"] for r in E]), 100 * np.mean([r["P"][20][2] for r in E]), 100 * np.mean([not r["tgt"] and not r["stp"] for r in E])))
E.sort(key=lambda r: r["P"][20][0]); h = n // 2
for nm, x in (("lower half", E[:h]), ("upper half", E[h:])):
    print("  %s by predicted +20 %%: predicted %.1f happened %.1f ; stop predicted %.1f happened %.1f" % (nm, 100 * np.mean([r["P"][20][0] for r in x]), 100 * np.mean([r["tgt"] for r in x]), 100 * np.mean([r["P"][20][1] for r in x]), 100 * np.mean([r["stp"] for r in x])))
E.sort(key=lambda r: r["P"][20][1])
for nm, x in (("lower half", E[:h]), ("upper half", E[h:])):
    print("  %s by predicted stop: predicted %.1f happened %.1f" % (nm, 100 * np.mean([r["P"][20][1] for r in x]), 100 * np.mean([r["stp"] for r in x])))
n = len(O); print("REAL opening-range fills:", n, " days", len({r['day'] for r in O}))
for X in (10, 20, 30):
    print("  +%d %% shown before the stop by 15:00 (path followed past the book's own exit): predicted %.1f happened %.1f ; shown while the book held it: %.1f" % (X, 100 * np.mean([r["P"][X][0] for r in O]), 100 * np.mean([r["pk"] >= X for r in O]), 100 * np.mean([r["pk_held"] >= X for r in O])))
print("  stop before +20: predicted %.1f happened %.1f" % (100 * np.mean([r["P"][20][1] for r in O]), 100 * np.mean([r["stopped"] and r["pk"] < 20 for r in O])))

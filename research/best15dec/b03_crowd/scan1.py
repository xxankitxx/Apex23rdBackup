import json, numpy as np
rows = json.load(open("rows.json"))
keys = [k for k in rows[0] if k not in ("day", "book", "side", "ret", "t_in", "fam", "trig")]
def scan(sub, name, minref=3, top=14):
    L = np.array([r["ret"] <= 0 for r in sub]); B = np.array([r["ret"] >= 20 for r in sub]); out = []
    for k in keys:
        v = np.array([r.get(k, np.nan) if r.get(k) is not None else np.nan for r in sub], float)
        ok = np.isfinite(v)
        for thr in sorted(set(np.round(v[ok], 3))):
            for d in (">=", "<="):
                m = ok & ((v >= thr) if d == ">=" else (v <= thr)); n = int(m.sum())
                if n < minref or n > len(sub) * 0.5: continue
                l = int((m & L).sum()); b = int((m & B).sum()); w = n - l - b
                out.append((l - w - 3 * b, l, w, b, k, d, thr))
    out.sort(reverse=True); seen = set(); print(f"== {name}: {len(sub)} trades, {int(L.sum())} lost, {int(B.sum())} big; candidates {len(out)}")
    c = 0
    for s, l, w, b, k, d, thr in out:
        if k in seen: continue
        seen.add(k); print(f"   {k:18s} {d} {thr:8.3f}  refuses L{l} w{w} B{b}"); c += 1
        if c >= top: break
    return len(out)
# plain table first: means of main readings
main = ["in_all_s", "in_all_o", "net_all", "in_sis_s", "in_sis_o", "in_fade_s", "in_fade_o", "in_fc_s", "in_fc_o", "in_t28_s", "in_t28_o", "in_spot_s", "in_spot_o",
        "op1_all_s", "op5_all_s", "op15_all_s", "op1_all_o", "op5_all_o", "op15_all_o", "n15_all_s", "wr15_all_s", "wr30_all_s", "wr60_all_s", "avg30_all_s", "avg60_all_s", "wr30_all_o", "wr60_all_o", "avg60_all_o"]
print("%-14s %8s %8s %8s" % ("reading", "losers", "winners", "big20+"))
for k in main:
    g = lambda f: np.nanmean([r[k] for r in rows if f(r) and r.get(k) is not None] or [np.nan])
    print("%-14s %8.2f %8.2f %8.2f" % (k, g(lambda r: r["ret"] <= 0), g(lambda r: r["ret"] > 0), g(lambda r: r["ret"] >= 20)))
tot = scan(rows, "ALL")
for f in ("Leader", "Pullback", "noise_brk", "Opening range", "spot_pb45"):
    tot += scan([r for r in rows if r["fam"] == f], f)
print("static splits looked at:", tot)

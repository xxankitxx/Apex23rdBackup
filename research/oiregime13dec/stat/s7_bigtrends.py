"""Appendix C: the large retrospective trends (|points| >= 200), when the causal direction label caught each, and what
the open-interest money did around the pivot.   py -3.13 research/oiregime13dec/stat/s7_bigtrends.py
"""
from lib import *
L = pd.read_parquet(os.path.join(HERE, "labels.parquet")); S = pd.read_parquet(os.path.join(HERE, "oi_state.parquet"))
m = load_minute()
seg = pd.read_csv(os.path.join(HERE, "price_segments.csv")); big = seg[(seg.kind != "range") & (seg.points.abs() >= 200)]
rows = []
for q in big.itertuples():
    g = L[L.day == q.day].reset_index(drop=True); s = S[S.day == q.day].reset_index(drop=True); mm = m[m.day == q.day].reset_index(drop=True)
    d = 1 if q.kind == "up" else -1
    ent = [t for t in range(q.start + 1, q.end + 1) if g.dir_onset[t] == d]
    pcr = np.log(mm.oi_put / mm.oi_call).values
    def dp(a, b):
        a, b = max(a, 5), min(b, 375)
        return pcr[b] - pcr[a] if b > a else np.nan
    r = dict(day=q.day + (" E" if q.exp else "") + ("" if q.disc else " (held-back)"), trend=f"{q.kind} {q.start_t}-{q.end_t}", points=f"{q.points:+.0f}", eff=f"{q.eff:.2f}")
    if ent:
        t = ent[0]; r.update(alarm=hhmm(t), delay=t - q.start, given_up=f"{d * (g.F[t] - g.F[q.start]):.0f}", left=f"{d * (g.F[q.end] - g.F[t]):.0f}",
                             mp_gap=f"{s.mp_gap[t]:+.2f}" if np.isfinite(s.mp_gap[t]) else "-")
    else:
        r.update(alarm="label already on this side" if g.regime_dir[min(q.start + 5, q.end)] == d else "none", delay="-", given_up="-", left="-", mp_gap="-")
    r["pcr_before"] = f"{d * dp(q.start - 30, q.start):+.3f}"; r["pcr_after"] = f"{d * dp(q.start, q.start + 30):+.3f}"; r["pcr_later"] = f"{d * dp(q.start + 30, min(q.start + 60, q.end)):+.3f}"
    rows.append(r)
R = pd.DataFrame(rows)
with open(os.path.join(HERE, "appendix_bigtrends.md"), "w") as f:
    f.write("| day | retrospective trend | points | eff | causal alarm | delay min | points given up | points left | (F-maxpain)/rem at alarm | signed change of ln(put OI/call OI): 30 min before pivot | first 30 min after | next 30 |\n|---|---|---|---|---|---|---|---|---|---|---|---|\n")
    for r in R.itertuples():
        f.write(f"| {r.day} | {r.trend} | {r.points} | {r.eff} | {r.alarm} | {r.delay} | {r.given_up} | {r.left} | {r.mp_gap} | {r.pcr_before} | {r.pcr_after} | {r.pcr_later} |\n")
x = R.copy()
for c in ("pcr_before", "pcr_after", "pcr_later"): x[c] = x[c].astype(float)
print(len(R), "large trends; caught", (~R.alarm.isin(["none", "label already on this side"])).sum(), "already on side", (R.alarm == "label already on this side").sum(), "; median delay", pd.to_numeric(R.delay, errors="coerce").median(), "; median left", pd.to_numeric(R.left, errors="coerce").median())
print("signed pcr change: before", x.pcr_before.mean().round(4), (x.pcr_before > 0).mean().round(2), " after", x.pcr_after.mean().round(4), (x.pcr_after > 0).mean().round(2), " later", x.pcr_later.mean().round(4), (x.pcr_later > 0).mean().round(2), "n", x.pcr_later.notna().sum())

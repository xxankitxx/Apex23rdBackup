"""s04: version 2 of SQ, L2, NH (the first-cross fix, nothing else changed) and a re-run of the v1 classes on the
changed base class to show they are unchanged. Saves out_s04_v2.pkl."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov\agents\a15_new_trend")
import runlib as R
import ideas
import ideas2

res = R.run(ideas2.V2 + [ideas.VR, ideas.H1])
old = R.load("out_s02_v1.pkl")
for k in ("vr", "h1"):
    same = all([(t["i_in"], t["i_out"], round(t["ret"], 6)) for t in res[k][d]] == [(t["i_in"], t["i_out"], round(t["ret"], 6)) for t in old[k][d]] for d in old[k])
    print(f"v1 {k} unchanged by the base-class additions: {same}")
res = {k: v for k, v in res.items() if k not in ("vr", "h1")}
R.save(res, "out_s04_v2.pkl")
T = R.table(res, show=False)
for name in res:
    print(R.line(name, T[name]))
    print("    by day: " + "  ".join(f"{d[5:]} {v:+.0f}" for d, v in sorted(T[name]["by_day"].items())))
    R.pooled(res[name], "a15_" + name)
    R.show_trades(res[name])
    print()

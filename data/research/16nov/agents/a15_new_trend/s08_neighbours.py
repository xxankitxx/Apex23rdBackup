"""s08: one-step neighbours of NH2, L22, VR, H1 (ideas3.py).  py -3.13 -B s08_neighbours.py A|B
Each: own numbers, the account pooled behind the live pool and as a tier-2 filler, and the random-minute control."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov\agents\a15_new_trend")
import runlib as R
import ctl
import ideas3

which = sys.argv[1] if len(sys.argv) > 1 else "A"
classes = ideas3.SET_A if which == "A" else ideas3.SET_B
res = R.run(classes)
R.save(res, f"out_s08_{which}.pkl")
T = R.table(res, show=False)
for c in classes:
    name = c.NAME
    print(R.line(name, T[name]))
    print("    by day: " + "  ".join(f"{d[5:]} {v:+.0f}" for d, v in sorted(T[name]["by_day"].items())))
    R.pooled(res[name], "a15_" + name)
    R.pooled_tier2(res[name], "a15_" + name)
    ctl.show(name, res[name], c.T0, c.T1, c.T1X, modes=("dir", "blind"))
    print()

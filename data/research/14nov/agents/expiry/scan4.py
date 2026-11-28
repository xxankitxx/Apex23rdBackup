"""scan 4 (found, expiry, table-sim): afternoon day-trend continuation, IV-led momentum, option OI flow, OR fade
and its combination with the momentum rule."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\expiry")
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd
from tsim import Lab, edges, OUT
import arena

L = Lab("found")
F = L.F
m = F.m.to_numpy()
res = []


def run(fam, params, up, dn, mode="edge", gap=0, exits=("E", "W", "L"), up2=None, dn2=None):
    up = np.nan_to_num(np.asarray(up, float)) > 0; dn = np.nan_to_num(np.asarray(dn, float)) > 0
    if mode == "edge":
        up = edges(F, up, gap); dn = edges(F, dn, gap)
    if up2 is not None:
        up = up | up2; dn = dn | dn2
    side = np.where(up, "CE", np.where(dn, "PE", None))
    for ex in exits:
        tr = L.sim(up | dn, side, ex)
        res.append(dict(fam=fam, params=params, mode=mode, ex=ex, **L.score(tr)))


fo = F.fromopen_z.to_numpy()
for m0 in (195, 225, 255):
    for x in (0.3, 0.5, 0.8):
        t = m >= m0
        run("aft_trend", f"m>={m0} |open|>={x}", t & (fo >= x), t & (fo <= -x), "edge", gap=30)
ivc = F.o_iv15.to_numpy(); z15 = F.z15.to_numpy()
for y in (0.5, 1.0, 2.0):
    run("iv_mom", f"iv15>={y} |z15|>=.15", (ivc >= y) & (z15 >= 0.15), (ivc >= y) & (z15 <= -0.15), "edge", gap=15)
    run("iv_fall_mom", f"iv15<=-{y} |z15|>=.15", (ivc <= -y) & (z15 >= 0.15), (ivc <= -y) & (z15 <= -0.15), "edge", gap=15)
flow = (F.o_oi_put15 - F.o_oi_call15).to_numpy()
q = np.nanquantile(flow, [0.1, 0.2, 0.8, 0.9])
for lo, hi, nm in ((q[1], q[2], "q20/80"), (q[0], q[3], "q10/90")):
    run("oi_flow", nm, flow >= hi, flow <= lo, "edge", gap=15)
    run("oi_flow_mom", nm + " +z15", (flow >= hi) & (z15 >= 0.1), (flow <= lo) & (z15 <= -0.1), "edge", gap=15)
    run("oi_flow_rev", nm, flow <= lo, flow >= hi, "edge", gap=15)
# momentum rule (z10>=0.3, rv>=1) alone and with the opening-range fade added (one account)
z10 = F.z10.to_numpy(); rv = F.rv15_rel.to_numpy()
mu = edges(F, (np.nan_to_num(z10) >= 0.3) & (np.nan_to_num(rv) >= 1), 10)
md = edges(F, (np.nan_to_num(z10) <= -0.3) & (np.nan_to_num(rv) >= 1), 10)
ou, od = F.or_up.to_numpy(), F.or_dn.to_numpy()
fu = edges(F, np.nan_to_num(ou) > 0, 10 ** 6); fd = edges(F, np.nan_to_num(od) > 0, 10 ** 6)
run("mom", "z10>=.3 rv>=1", mu, md, "state")
run("mom+orfade", "z10>=.3 rv>=1 + orfade", mu, md, "state", up2=fd, dn2=fu)
for mx in (60, 90, 120):
    t = m < mx
    run("orfade", f"first touch, m<{mx}", fd & t, fu & t, "state")
    run("mom+orfade", f"z10>=.3 rv>=1 + orfade m<{mx}", mu, md, "state", up2=fd & t, dn2=fu & t)
R = pd.DataFrame(res)
R.to_csv(OUT + r"\scan4_found.csv", index=False)
for r in res:
    arena.record("expiry", f"tsim4:{r['fam']}:{r['params']}:{r['mode']}:{r['ex']}", pd.DataFrame([r]), "table-sim scan4, found split, expiry days")
pd.set_option("display.width", 250); pd.set_option("display.max_rows", 1000)
print(R.to_string(index=False))

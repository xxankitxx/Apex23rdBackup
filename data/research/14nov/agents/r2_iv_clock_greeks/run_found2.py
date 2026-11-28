import sys; sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\r2_iv_clock_greeks")
import famwrap, wrap, ev
V = {"ch_cpd_noclock": wrap.with_dt(famwrap.CH, H=30, rule="cpd", days=("normal",), drift_mult=0.0),
     "ch_cpd_d75": wrap.with_dt(famwrap.CH, H=30, rule="cpd", days=("normal",), dmax=0.75),
     "xf_cpd_noclock": wrap.with_dt(famwrap.XF, H=15, rule="cpd", drift_mult=0.0)}
notes = {"ch_cpd_noclock": "ablation: champion cpd without the IV clock drift term (theta + gamma only), normal days",
         "ch_cpd_d75": "plateau: champion cpd with depth cap |delta| <= 0.75 instead of 0.85, normal days",
         "xf_cpd_noclock": "ablation: xfade cpd without the IV clock drift term"}
out = ev.run(V, splits=("found",), day_types=("normal",), notes=notes, tag="f2_")
R = ev.show(out)
R.to_csv(r"D:\ApexOptions\data\research\14nov\agents\r2_iv_clock_greeks\found2.csv", index=False)

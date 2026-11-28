import sys; sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\r2_iv_clock_greeks")
import famwrap, ev, pandas as pd
notes = {"orb_base": "orb_late as is (baseline)", "orb_cpd": "orb_late, strike by greeks cost per delta (H30, dmax .85)",
         "orb_veto": "orb_late, drop entries with clock drift30 < -0.03", "orb_cdt": "orb_late, dt .80 when drift30 < -0.03",
         "xf_base": "xfade as is (baseline)", "xf_cpd": "xfade, strike by greeks cpd H15", "xf_veto": "xfade, veto drift15 < -0.03",
         "xf_cdt": "xfade, dt .80 when drift15 < -0.03", "ch_base": "champion as is (baseline)", "ch_cpd": "champion, cpd H30 / expiry H10",
         "ch_veto": "champion, veto drift30 < -0.03 normal days", "ch_cdt": "champion, dt .80 when drift30 < -0.03 normal days"}
out = ev.run(famwrap.variants(), splits=("found",), notes=notes, tag="f1_")
R = ev.show(out)
R.to_csv(r"D:\ApexOptions\data\research\14nov\agents\r2_iv_clock_greeks\found1.csv", index=False)

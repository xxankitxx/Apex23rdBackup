"""finalists ONCE on judged and window (normal days: the rule changes normal-day strikes only), with their round-1
generators as paired controls (the champion's control is the cached champion trades)."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\r2_iv_clock_greeks")
import arena, ev, famwrap
H = r"D:\ApexOptions\data\research\14nov\agents\r2_iv_clock_greeks"
V = {"F1_ch_gk": arena.load_gen(H + r"\gen_ch_gk.py"), "F2_xf_gk": arena.load_gen(H + r"\gen_xf_gk.py"),
     "F3_orb_gk": arena.load_gen(H + r"\gen_orb_gk.py"), "ctl_xf_base": famwrap.XF, "ctl_orb_base": famwrap.ORB}
notes = {"F1_ch_gk": "FINAL judged+window", "F2_xf_gk": "FINAL judged+window", "F3_orb_gk": "FINAL judged+window",
         "ctl_xf_base": "control for F2 (round-1 xfade unchanged)", "ctl_orb_base": "control for F3 (round-1 orb_late unchanged)"}
out = ev.run(V, splits=("judged", "window"), day_types=("normal",), notes=notes, tag="fin_")
R = ev.show(out)
R.to_csv(H + r"\final_judged_window.csv", index=False)

"""r2_iv_clock_greeks finalist F3: orb_late (agents/opening/gen_orb_late.py: fade late breaks of the 30- and 60-minute
opening ranges, normal days, champion's ladder) with the strike chosen by greeks and the IV clock (wrap.with_dt, rule
'cpd', H = 30 minutes, |delta| in [0.52, 0.85]); see gen_ch_gk.py for the rule. Rows <= i only."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work"); sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\r2_iv_clock_greeks")
import arena, wrap
_ORB = arena.load_gen(r"D:\ApexOptions\data\research\14nov\agents\opening\gen_orb_late.py")
signals = wrap.with_dt(_ORB, H=30, rule="cpd")

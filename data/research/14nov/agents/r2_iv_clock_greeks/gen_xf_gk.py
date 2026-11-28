"""r2_iv_clock_greeks finalist F2: xfade (agents/squeeze/gen_xfade.py: the day-extreme break fade, normal days, its own
exits sl 10 %, trail 25, hold 20 min) with the strike chosen by greeks and the IV clock (wrap.with_dt, rule 'cpd',
H = 15 minutes, |delta| in [0.52, 0.85]); see gen_ch_gk.py for the rule. Rows <= i only."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work"); sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\r2_iv_clock_greeks")
import arena, wrap
_XF = arena.load_gen(r"D:\ApexOptions\data\research\14nov\agents\squeeze\gen_xfade.py")
signals = wrap.with_dt(_XF, H=15, rule="cpd")

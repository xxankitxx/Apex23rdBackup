"""the round-1 families and the champion, wrapped by the IV clock / greeks rules (wrap.py)."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work"); sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\r2_iv_clock_greeks")
import arena, wrap
ORB = arena.load_gen(r"D:\ApexOptions\data\research\14nov\agents\opening\gen_orb_late.py")
XF = arena.load_gen(r"D:\ApexOptions\data\research\14nov\agents\squeeze\gen_xfade.py")
CH = arena.load_gen(r"D:\ApexOptions\data\research\14nov\work\gen_champion.py")


def variants():
    return {
        "orb_base": ORB, "orb_cpd": wrap.with_dt(ORB, H=30, rule="cpd"), "orb_veto": wrap.with_veto(ORB, -0.03, 30),
        "orb_cdt": wrap.with_clock_dt(ORB, -0.03, 30),
        "xf_base": XF, "xf_cpd": wrap.with_dt(XF, H=15, rule="cpd"), "xf_veto": wrap.with_veto(XF, -0.03, 15),
        "xf_cdt": wrap.with_clock_dt(XF, -0.03, 15),
        "ch_base": CH, "ch_cpd": wrap.with_dt(CH, H=30, Hexp=10, rule="cpd"), "ch_veto": wrap.with_veto(CH, -0.03, 30),
        "ch_cdt": wrap.with_clock_dt(CH, -0.03, 30),
    }

"""hold plateau for gen_cwab and the nf15 confirmation (found, expiry days), each recorded."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import arena, gen_cwab, gen_cwab_nf


def with_hold(fn, h):
    def g(ctx):
        return [(s[0], s[1], s[2], {"hold": h}) for s in fn(ctx)]
    return g


for name, g in (("cwab x0.008 hold1200", with_hold(gen_cwab.signals, 1200)), ("cwab x0.008 hold2700", with_hold(gen_cwab.signals, 2700)),
                ("cwab_nf x0.008", gen_cwab_nf.signals), ("cwab_nf x0.008 hold1800", with_hold(gen_cwab_nf.signals, 1800))):
    R = arena.evaluate(g, name=name, splits=("found",), day_types=("expiry",))
    arena.record("oi_flow", name, R, "found sweep")
    arena.report(R)

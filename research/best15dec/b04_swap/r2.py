"""Round 2: swaps. In a named weak condition the alpha book is not taken and a named other book's signal is taken instead."""
from lib import *
out = []
def go(nm, **kw):
    by, ref, o, t2 = show(nm, two=False, **kw); out.append(brief(nm, o)); return by, ref, o
part = int(os.environ.get("PART", "0"))
if part == 0:
    for Z in ("c20_9s", "c20_9v", "c20_9t", "fx_c20_9y"):
        for N in (15, 30, 45):
            go(f"brk13>{Z}_opp{N}", extra=swap("brk_pre13", Z, "opp", N), spec=AK.spec_with(Z))
    for Z in ("fade_switch", "fade_switch_r002", "adv_expand"):
        for N in (15, 30):
            go(f"edge1113>{Z}_opp{N}", extra=swap("edge_1113", Z, "opp", N), spec=AK.spec_with(Z))
if part == 1:
    for Z in ("n06_ctl_breadth", "n01_ctl_price", "n01_ctl_flow"):
        for N in (15, 30):
            go(f"lead14>{Z}_opp{N}", extra=swap("lead_14", Z, "opp", N), spec=AK.spec_with(Z))
    for Z in ("fade_switch", "fade_switch_r002"):
        for N in (15, 30):
            go(f"lead14>{Z}_same{N}", extra=swap("lead_14", Z, "same", N), spec=AK.spec_with(Z))
    for Z, mode in (("fade_switch", "same"), ("fade_switch_r002", "same"), ("adv_expand", "opp"), ("t28_all", "same"), ("ch_break", "opp")):
        for N in (15, 30):
            go(f"refused>{Z}_{mode}{N}", base=after_refusal(Z, mode, N), spec=AK.spec_with(Z))
json.dump(out, open(os.path.join(HERE, f"r2_{part}.json"), "w"), indent=1)

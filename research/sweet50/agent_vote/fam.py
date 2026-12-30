import re
def fam(b):
    b = re.sub(r"_r00\d$", "", b)
    if "c20" in b: return "c20"
    if b.startswith("t28"): return "t28"
    if b.startswith(("lvl", "spot_dual")): return "level"
    if "dc12" in b: return "dc12"
    if b.startswith(("n01_ctl_price", "n02", "n06_ctl")): return "minute"
    if b.startswith(("n01", "n06_lead")): return "flow"
    if b.startswith("p0"): return "chooser"
    if b.startswith("s01"): return "lead"
    if b.startswith("fade_switch"): return "fswitch"
    if b.startswith(("fade", "orbfade", "rev_")): return "fade"
    if b.startswith(("edge_b",)): return "break"
    if b.startswith(("edge_gate", "apex_edge", "spot_pb45")): return "pull"
    if b.startswith(("spot_orb45", "noise", "ch_break", "adv", "sq")): return "break"
    if re.match(r"(m\d|gap\d)", b): return "mom"
    if b.startswith("thr"): return "thrust"
    return b

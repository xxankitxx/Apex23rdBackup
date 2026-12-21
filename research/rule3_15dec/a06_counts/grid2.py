import a6
E = a6.EOD
def lab(v): return "EOD" if v == E else str(v)
FAMS = ["Leader", "Opening range", "Pullback", "noise_brk"]
def specs():
    S = []
    # G. rest only after the FIRST loss (or first two) of the family-side today, then no more rests
    for sch in ((30, 0), (45, 0), (60, 0), (75, 0), (90, 0), (120, 0), (60, 60, 0, 0), (60, 30, 0), (60, 15), (60, 45), (60, 30), (50, 0), (55, 0), (65, 0), (70, 0), (50,), (55,), (65,), (70,), (75,), (80,)):
        for mode in ("total", "row"):
            S.append((f"G_{mode}_side_{'-'.join(lab(v) for v in sch)}", {"mode": mode, "side": True, "sched": list(sch)}))
    # H. rule 3 for one family only / for all but one
    for f in FAMS:
        S.append((f"H_only_{f.replace(' ', '')}_side_60", {"side": True, "sched": [60], "fams": [f]}))
        S.append((f"H_allbut_{f.replace(' ', '')}_side_60", {"side": True, "sched": [60], "fams": [x for x in FAMS if x != f]}))
        S.append((f"H_only_{f.replace(' ', '')}_side_60-0", {"side": True, "sched": [60, 0], "fams": [f]}))
        S.append((f"H_only_{f.replace(' ', '')}_side_from2_60", {"side": True, "sched": [0, 60], "fams": [f]}))
        S.append((f"H_only_{f.replace(' ', '')}_side_cap2", {"side": True, "sched": [0, E], "fams": [f]}))
    # I. count the book's PAPER losses (whether or not the account took them)
    for side in (True, False):
        for mode in ("total", "row"):
            for sch in ((60,), (30,), (0, 60), (0, 0, 60), (30, 60, E), (0, E), (0, 0, E), (0, 0, 0, E), (60, 0)):
                S.append((f"I_paper_{mode}_{'side' if side else 'either'}_{'-'.join(lab(v) for v in sch)}", {"paper": True, "mode": mode, "side": side, "sched": list(sch)}))
    # J. other shapes of the account pause, alone and with rule 3
    for how in ("diff_fam", "one_fam", "losers_only", "others_only"):
        for mins in (30, 45, 60):
            S.append((f"J_pause2_{mins}_{how}", {"x2": [2, mins, how]}))
            S.append((f"J_side_60+pause2_{mins}_{how}", {"side": True, "sched": [60], "x2": [2, mins, how]}))
    for mins in (45,):
        for k in (2,):
            S.append((f"J_side_60-0+pause{k}_{mins}_any", {"side": True, "sched": [60, 0], "x2": [k, mins, "any"]}))
    for k in (3,):
        for mins in (15, 30, 60, E):
            S.append((f"J_side_60-0+pause{k}_{lab(mins)}_any", {"side": True, "sched": [60, 0], "x2": [k, mins, "any"]}))
    return S
if __name__ == "__main__":
    S = specs(); left = a6.batch(S); d = a6.done()
    print("specs", len(S), "done", sum(n in d for n, _ in S), "left", left)

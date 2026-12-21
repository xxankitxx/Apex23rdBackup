import a6
E = a6.EOD
def lab(v): return "EOD" if v == E else str(v)
def specs():
    S = [("base_no_rule", None)]
    # A. flat rest, starting at the k-th loss
    for mode in ("total", "row"):
        for side in (True, False):
            for k in (1, 2, 3):
                for mins in (15, 30, 45, 60, 90, 120, 180, E):
                    S.append((f"A_{mode}_{'side' if side else 'either'}_from{k}_{lab(mins)}", {"mode": mode, "side": side, "sched": [0] * (k - 1) + [mins]}))
    # B. escalating (and two shrinking, as a contrast) schedules
    for sch in ((30, 60, E), (15, 30, 60), (30, 60, 120), (60, 120, E), (60, E), (30, E), (60, 60, E), (60, 90, 120), (0, 60, E), (15, 60, E), (45, 90, E),
                (60, 60, 60, E), (30, 60, 90, E), (60, 120, 180), (90, 120, E), (120, E), (60, 30, 15), (120, 60, 30), (60, 60, 0), (60, 0, 0), (20, 40, E), (40, 80, E)):
        for mode in ("total", "row"):
            for side in (True, False):
                S.append((f"B_{mode}_{'side' if side else 'either'}_{'-'.join(lab(v) for v in sch)}", {"mode": mode, "side": side, "sched": list(sch)}))
    # C. whose win clears the count (mode row)
    for clear in ("fam", "acct"):
        for side in (True,):
            for sch in ((60,), (30, 60, E), (60, E), (60, 60, E), (0, 60), (60, 120, E), (E,), (120,)):
                S.append((f"C_clear{clear}_side_{'-'.join(lab(v) for v in sch)}", {"mode": "row", "clear": clear, "side": side, "sched": list(sch)}))
    # D. scope: the book alone, or the whole account
    for scope in ("book", "acct"):
        for side in (True, False):
            for mode in ("total", "row"):
                for sch in ((60,), (30, 60, E), (0, 60), (60, E), (0, 0, E)):
                    S.append((f"D_{scope}_{mode}_{'side' if side else 'either'}_{'-'.join(lab(v) for v in sch)}", {"scope": scope, "mode": mode, "side": side, "sched": list(sch)}))
    # E. the account pause alone
    for k in (2, 3):
        for mins in (10, 15, 20, 30, 45, 60, 90, E):
            for how in ("any", "same", "sameside_run"):
                S.append((f"E_pause{k}_{lab(mins)}_{how}", {"x2": [k, mins, how]}))
    # F. rule 3 (side) + the account pause
    for sch in ((60,), (30, 60, E), (60, E), (45,), (90,)):
        for k in (2, 3):
            for mins in (15, 30, 60, E):
                for how in ("any", "same", "sameside_run"):
                    S.append((f"F_side_{'-'.join(lab(v) for v in sch)}+pause{k}_{lab(mins)}_{how}", {"mode": "total", "side": True, "sched": list(sch), "x2": [k, mins, how]}))
    return S
if __name__ == "__main__":
    S = specs(); left = a6.batch(S); d = a6.done()
    print("specs", len(S), "done", sum(n in d for n, _ in S), "left", left)

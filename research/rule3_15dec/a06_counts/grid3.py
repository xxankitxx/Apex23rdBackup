import a6
E = a6.EOD
def lab(v): return "EOD" if v == E else str(v)
def specs():
    S = []
    for k in (2, 3):
        for mins in (10, 15, 20, 25, 30, 35, 40, 45, 60, 90, 120, E):
            S.append((f"K_fam{k}_{lab(mins)}_all", {"fp": {"k": k, "mins": mins}}))
    for block in ("fam", "others", "side", "fam_side", "other_side"):
        for mins in (30, 45, 60):
            S.append((f"K_fam2_{mins}_{block}", {"fp": {"k": 2, "mins": mins, "block": block}}))
    for mins in (15, 30, 45, 60):
        S.append((f"K_fam2side_{mins}_all", {"fp": {"k": 2, "mins": mins, "same_side": True}}))
        S.append((f"K_fam2side_{mins}_side", {"fp": {"k": 2, "mins": mins, "same_side": True, "block": "side"}}))
    for f in ("Leader", "noise_brk", "Opening range", "Pullback"):
        S.append((f"K_fam2_30_all_only{f.replace(' ', '')}", {"fp": {"k": 2, "mins": 30, "fams": [f]}}))
    # with rule 3 (side) shapes
    for nm, base in (("side_60", {"side": True, "sched": [60]}), ("side_60-0", {"side": True, "sched": [60, 0]}), ("Leader_side_60", {"side": True, "sched": [60], "fams": ["Leader"]}),
                     ("side_30", {"side": True, "sched": [30]}), ("side_75-0", {"side": True, "sched": [75, 0]})):
        for mins in (15, 30, 45):
            S.append((f"L_{nm}+fam2_{mins}_all", dict(base, fp={"k": 2, "mins": mins})))
    return S
if __name__ == "__main__":
    S = specs(); left = a6.batch(S); d = a6.done()
    print("specs", len(S), "done", sum(n in d for n, _ in S), "left", left)

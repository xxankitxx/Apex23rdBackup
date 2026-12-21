"""Round 3: fade_switch on the opposite side after a momentum book's signal: as an add-on and as a swap."""
from lib import *
out = []; Z = os.environ.get("Z", "fade_switch")
CNT = [0]; LO = int(os.environ.get("LO", "0")); HI = int(os.environ.get("HI", "999"))
def go(nm, rule):
    CNT[0] += 1
    if not (LO < CNT[0] <= HI): return
    by, ref, o, t2 = show(nm, two=False, base=based(rule), spec=AK.spec_with(Z)); out.append(brief(nm, o)); return by, ref, o
part = int(os.environ.get("PART", "0"))
if part == 0:   # add-on only, no refusal
    for ycs in (["edge_any"], ["orb_any"], ["brk_any"], ["edge_any", "orb_any", "brk_any"], ["lead_any"], ["edge_1113"], ["orb_pe"], ["brk_dte1"]):
        for N in (10, 15, 30):
            go(f"add {Z} opp{N} after {'+'.join(ycs)}", multi(ycs, Z, "opp", N))
if part == 1:   # swaps
    for yc in ("edge_1113", "orb_pe", "brk_dte1", "edge_1112", "edge_1114", "edge_10h13", "edge_11p"):
        for N in (10, 15, 20):
            go(f"swap {yc} > {Z} opp{N}", multi([yc], Z, "opp", N, refuse=[yc]))
if part == 2:
    for N in (5, 10, 12, 15, 18, 20, 25):
        go(f"swap edge_1113 > {Z} opp{N}", multi(["edge_1113"], Z, "opp", N, refuse=["edge_1113"]))
    for N in (10, 15, 20):
        go(f"swap edge_1113 > {Z} any{N}", multi(["edge_1113"], Z, "any", N, refuse=["edge_1113"]))
        go(f"swap edge_1113 > {Z} same{N}", multi(["edge_1113"], Z, "same", N, refuse=["edge_1113"]))
        go(f"swap edge_1113+orb_pe > {Z} opp{N}", multi(["edge_1113", "orb_pe"], Z, "opp", N, refuse=["edge_1113", "orb_pe"]))
        go(f"edge_1113 swap, orb_pe add > {Z} opp{N}", multi(["edge_1113", "orb_pe"], Z, "opp", N, refuse=["edge_1113"]))
json.dump(out, open(os.path.join(HERE, f"r3_{Z}_{part}_{LO}.json"), "w"), indent=1)

"""What document 195 did not count: the same price breaking again LATER under another name, several levels crossed by one print,
levels written again after a restart, and how large a jump the 'OR' records before 09:30 are."""
import os; os.environ.update(OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)
import glob, json
from collections import Counter, defaultdict
rs = json.load(open("s4_restarts.json"))
later = later_restart = 0; laterpairs = Counter(); n = 0
one_print = Counter(); spread = []; first_min = Counter(); sec = Counter(); both = Counter(); prior_wrong = 0
ever = set(); or_steps = Counter()
early_only = 0; early_with_other = 0
for p in sorted(glob.glob("D:/ApexOptions/data/paper/strikes_20??-??-??.jsonl")):
    day = os.path.basename(p)[8:18]; seen = {}; grp = defaultdict(list); steps = Counter()
    cuts = [x[0] for x in rs.get(day) or []]
    for line in open(p, encoding="utf-8"):
        e = json.loads(line); n += 1
        a = (e["key"], e["dir"], e["level"])
        if a in seen and seen[a][0] != e["t"]:
            later += 1; laterpairs[seen[a][1] + " then " + e["label"]] += 1
            later_restart += any(seen[a][2] < c <= e["time"] for c in cuts)
        seen.setdefault(a, (e["t"], e["label"], e["time"]))
        grp[(e["t"], e["key"], e["dir"])].append(e)
        if e["label"].startswith("OR") and e["time"] < "09:30:00":
            steps[(e["key"], e["label"])] += 1; first_min[e["time"][:5]] += 1
    for g in grp.values():
        lv = {x["level"] for x in g}
        if len(lv) > 1: one_print["records in groups with several prices"] += len(g); one_print["groups"] += 1; spread.append(100 * (max(lv) / min(lv) - 1))
        lab = [x["label"] for x in g if x["time"] < "09:30:00" and x["label"].startswith("OR")]
        for x in g:
            if x["time"] < "09:30:00" and x["label"].startswith("OR"):
                same = [y["label"] for y in g if y["level"] == x["level"] and not y["label"].startswith("OR")]
                if same: early_with_other += 1
                else: early_only += 1
    or_steps.update(steps.values())
print("events", n)
print("same contract, side and price written again at a LATER time:", later, "of which across a restart:", later_restart, laterpairs.most_common(6))
spread.sort()
print("one print crossing several different prices:", dict(one_print), "| distance between those prices in percent: median %.2f, 90th %.2f" % (spread[len(spread) // 2], spread[int(.9 * len(spread))]))
print("OR records before 09:30 with no other name on that price:", early_only, "| sharing the price with a level 5+ minutes old:", early_with_other)
print("OR records before 09:30 by minute", sorted(first_min.items()))
print("times ONE contract's forming range 'broke' on one side in a day:", sorted(or_steps.items()))

"""Every restart of the futures chart that the saved files of 23 and 24 Dec really show, and its cause, found by joining it with the
futures packets of the tape. The file alone gives only 'everything erased' (its gap count fell or stayed at zero) or 'tests kept'.
   py -3.13 -B causes.py FOLDER_OF_PACKET_EXTRACTS"""
import os
os.environ.update(OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1")
import ctypes
ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)
import bisect, csv, gzip, json, sys
from collections import Counter
HERE = os.path.dirname(os.path.abspath(__file__))
F = lambda x: None if x in ("", None) else float(x)
both = Counter(); control = Counter()
for dd in ("23", "24"):
    P = []                                           # (received, exchange second now held, was it earlier than the one before)
    h = None
    for line in open(os.path.join(sys.argv[1], f"fut_2026-12-{dd}.jsonl"), encoding="utf-8"):
        if line[:4] != '["p"': continue
        r = json.loads(line); t, ltt = r[1], float(r[6])
        if ltt % 86400 < 3.5 * 3600 or (h is not None and ltt < h - 2): P.append((t, h, False)); continue     # refused: only the quote is new
        P.append((t, ltt, h is not None and ltt < h)); h = ltt
    T = [p[0] for p in P]
    def why(a, b):
        """What happened to the futures price between two saved readings (publications come about every half second)."""
        i, j = bisect.bisect_right(T, a - .6), bisect.bisect_right(T, b)
        out = set()
        if any(p[2] for p in P[i:j]): out.add("late print")
        x = a - .6
        while x <= b + .01:
            k = bisect.bisect_right(T, x) - 1
            if k >= 0 and P[k][1]:
                if x - P[k][1] > 5: out.add("no trade for over 5 s")
                if P[k][1] > x: out.add("stamp ahead of the laptop")
                if x - T[k] > 5: out.add("quote silent")
            x += .05
        return out
    n, prev, tally, lost = Counter(), None, Counter(), Counter()
    for r in csv.DictReader(gzip.open(os.path.join(HERE, f"ex_{dd}.csv.gz"), "rt")):
        if r["halted"] == "1": prev = None; continue
        if r["votes"] != "1" or r["fut"] == "": continue
        at, w, g, soft = float(r["at"]), float(r["watch_s"]), int(float(r["gaps"])), (r["rec_hard"], r["rec_soft"])
        held = "held" if r["held"] == "1" else "flat"
        if prev and at - prev[0] < 8 and prev[1] + at - prev[0] - w > 2.5:
            kind = "tests kept" if g > prev[2] else "erased"
            c = why(prev[0], at)
            if soft != prev[3]: name = "whole feed broke (already recorded)"
            elif kind == "erased": name = "late print" if "late print" in c else "not explained"
            else: name = next((x for x in ("quote silent", "stamp ahead of the laptop", "no trade for over 5 s") if x in c), "not explained")
            tally[held, kind, name] += 1; both[name] += 1
            if prev[4]: lost[held, kind] += 1
        elif prev and at - prev[0] < 8:                 # control: neighbours WITHOUT a restart, is the same cause there by chance?
            c = why(prev[0], at); span = "1 s apart" if at - prev[0] < 2 else "about 5 s apart"
            control[dd, span, "n"] += 1; control[dd, span, "late print"] += "late print" in c; control[dd, span, "no trade for over 5 s"] += "no trade for over 5 s" in c
        prev = (at, w, g, soft, r["sup_level"] != "" or r["res_level"] != "")
    print(dd, "Dec: restarts the file shows", sum(tally.values()))
    for k, v in sorted(tally.items(), key=lambda x: -x[1]): print("   ", *k, v)
    print("    a tested level stood in the reading just before", dict(lost))
print("both days", dict(both), "| the file itself names the cause of", both["whole feed broke (already recorded)"], "of", sum(both.values()))
for dd in ("23", "24"):
    for span in ("1 s apart", "about 5 s apart"):
        n = control[dd, span, "n"]
        if n: print("control,", dd, "Dec, neighbours", span, "without a restart:", n, "| a late print between them", f'{control[dd, span, "late print"] / n:.1%}', "| no trade for over 5 s", f'{control[dd, span, "no trade for over 5 s"] / n:.1%}')

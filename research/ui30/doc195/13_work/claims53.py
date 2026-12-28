"""Section 5.3 of document 195, counted again from the saved record, and what the saved record can and cannot say about a restart.
   Reads ex_23.csv.gz and ex_24.csv.gz (extract.py). py -3.13 claims53.py"""
import os
os.environ.update(OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1")
import ctypes
ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)
import csv, gzip, statistics as st
from collections import Counter
from datetime import datetime, timezone, timedelta

IST = timezone(timedelta(hours=5, minutes=30))
hms = lambda t: datetime.fromtimestamp(t, IST).strftime("%H:%M:%S")
F = lambda x: None if x in ("", None) else float(x)
HERE = os.path.dirname(os.path.abspath(__file__))
tot = Counter()
series, pairs = 0, 0
for dd in ("23", "24"):
    c = {"held": Counter(), "flat": Counter()}
    pts = []
    last_stamp = 0
    restarts = Counter()
    prev = None
    longest = Counter()
    back, drop, perr = [], [], []
    first_last = [None, None]
    for r in csv.DictReader(gzip.open(os.path.join(HERE, f"ex_{dd}.csv.gz"), "rt")):
        g = "held" if r["held"] == "1" else "flat"
        k = c[g]
        k["rows"] += 1
        at = F(r["at"])
        first_last[0] = first_last[0] or at
        first_last[1] = at
        back.append(int(r["backlog"] or 0)); drop.append(int(r["dropped"] or 0)); perr.append(int(r["perr"] or 0))
        if r["halted"] == "1":
            k["paused"] += 1
            prev = None if r["votes"] == "1" else prev
            continue
        k["usable"] += 1
        p = F(r["points"])
        if F(r["q"]) > 0:
            k["present"] += 1
            k["ge1"] += abs(p) >= 1
            k["ge3"] += abs(p) >= 3
            if g == "held":
                pts.append(abs(p))
        s = F(r["s_t"])
        if s and s > last_stamp:
            last_stamp = s
            series += 1
            pairs += r["s_sup"] != "" and r["s_res"] != ""
        if r["votes"] != "1":
            continue
        k["breakdown"] += 1
        if r["fut"] == "":
            k["no future price"] += 1
            continue
        k["future"] += 1
        w = F(r["watch_s"])
        k["watch<30"] += w < 30
        k["watch<90"] += w < 90
        longest[g] = max(longest[g], w)
        k["sup"] += r["sup_level"] != ""
        k["res"] += r["res_level"] != ""
        k["both"] += r["balance"] != ""
        k["30s"] += r["balance_30s"] != ""
        k["5m"] += r["balance_5m"] != ""
        k["candidate"] += r["room_status"] == "candidate"
        # What a reader of the saved file alone can tell between two neighbouring breakdowns.
        gp = int(F(r["gaps"]))
        if prev:
            dt = at - prev[0]
            if dt < 8:
                back_by = prev[1] + dt - w
                if back_by > 2.5 or gp < prev[2]:
                    kind = ("tests kept (its gap count rose)" if gp > prev[2] else "everything erased (its gap count fell)" if gp < prev[2]
                            else "everything erased (count still zero)" if gp == 0 else "cannot be told")
                    restarts[g, kind] += 1
        prev = (at, w, gp)
    print(f"--- {dd} Dec, first row {hms(first_last[0])}, last {hms(first_last[1])}")
    for g in ("held", "flat"):
        print(g, dict(c[g]), "longest watch", longest[g])
    print("median points held", round(st.median(pts), 4), "max", max(pts))
    print("restarts between neighbouring breakdowns", dict(restarts))
    print("recorder backlog: max", max(back), "rows over 0", sum(b > 0 for b in back), "over 1000", sum(b > 1000 for b in back), "over 10000", sum(b > 10000 for b in back), "| dropped max", max(drop), "| packet errors max", max(perr))
    for g in c:
        for k, v in c[g].items():
            tot[g, k] += v
print("both days", {f"{a} {b}": v for (a, b), v in tot.items()})
print("five-second series: distinct stamps", series, "with both sides", pairs)

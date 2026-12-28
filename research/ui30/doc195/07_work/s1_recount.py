"""Agent 07, document 195 section 5.1: recount the recorded option level breaks. Reads only data/paper/strikes_*.jsonl."""
import os; os.environ.update(OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)
import glob, json
from collections import Counter, defaultdict

ROOT = "D:/ApexOptions/data/paper/"
files = sorted(glob.glob(ROOT + "strikes_20??-??-??.jsonl"))
n = bad = 0
lab, orl, orl_early, sess = Counter(), 0, 0, Counter()
same_doc = 0                      # doc: "sharing time, contract, direction and price with an earlier record"
same_level = same_print = 0       # the two meanings of "price"
same_level_nodir = 0
clusters = Counter()              # how many names one (t, key, dir, level) carries
pairs = Counter()                 # which names share one price
near = 0                          # one contract, one second, one side, several levels crossed at once (any price)
moment = defaultdict(int)
per_day = {}
hm_hist = Counter()
fields = Counter()
for p in files:
    day = os.path.basename(p)[8:18]
    s_l, s_p, s_ld = set(), set(), set()
    grp = defaultdict(list)
    d = Counter()
    for line in open(p, encoding="utf-8"):
        line = line.strip()
        if not line:
            continue
        try:
            e = json.loads(line)
        except ValueError:
            bad += 1
            continue
        n += 1
        d["n"] += 1
        fields.update([tuple(sorted(e))])
        lab[e["label"]] += 1
        hh, mm, ss = e["time"].split(":")
        mins = int(hh) * 60 + int(mm)
        if e["label"].startswith("OR"):
            orl += 1
            d["or"] += 1
            if mins < 9 * 60 + 30:
                orl_early += 1
                d["or_early"] += 1
        a = (e["t"], e["key"], e["dir"], e["level"])
        b = (e["t"], e["key"], e["dir"], e["px"])
        same_level += a in s_l
        d["dup"] += a in s_l
        s_l.add(a)
        same_print += b in s_p
        s_p.add(b)
        grp[a].append(e["label"])
        moment[(day,) + b] += 1
    for a, v in grp.items():
        clusters[len(v)] += 1
        if len(v) > 1:
            pairs[" + ".join(sorted(v))] += 1
    per_day[day] = dict(d)

print("files", len(files), files[0][-16:-6], files[-1][-16:-6], "| lines that would not parse", bad)
print("events", n)
print("labels", lab.most_common())
print("record fields", fields.most_common(4))
print("opening-range events", orl, "before 09:30", orl_early, "after", orl - orl_early, "share early %.1f %%" % (100 * orl_early / orl))
print("same time, contract, direction and LEVEL price as an earlier record:", same_level)
print("same time, contract, direction and PRINT price as an earlier record:", same_print)
print("names per one level price", sorted(clusters.items()))
print("which names share", pairs.most_common(14))
print("records written at one moment for one contract and side:", sorted(Counter(moment.values()).items()))
json.dump(per_day, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "s1_per_day.json"), "w"), indent=0)
print("first days", list(per_day.items())[:2], "last", list(per_day.items())[-1])

"""a03 batch 2: neighbours and combinations of the cuts that looked best in batch 1."""
import sys, json, time, lk
R = lk.R
V = []
def add(name, pred, **kw): V.append((name, pred, kw))
up = lambda p: (lambda f: f["peak"] is not None and f["peak"] >= p)
for m in (20, 30, 40, 45, 50, 55, 60, 65, 70, 75, 90, 105, 120, 150, 180):
    add(f"any loss rest {m}", lambda f: True, minutes=m)
    add(f"was up 1%+ then lost rest {m}", up(1), minutes=m)
    add(f"was up 3%+ then lost rest {m}", up(3), minutes=m)
    add(f"held under 30 min rest {m}", lambda f: f["mins"] < 30, minutes=m)
    add(f"not ended by stop rest {m}", lambda f: f["kind"] != "stop", minutes=m)
    add(f"was up 1%+ and held under 30 min rest {m}", lambda f: f["peak"] is not None and f["peak"] >= 1 and f["mins"] < 30, minutes=m)
for d in (20, 25, 35, 40, 45, 50, 60, 75):
    add(f"held under {d} min rest 60", (lambda d: lambda f: f["mins"] < d)(d), minutes=60)
    add(f"was up 1%+ and held under {d} min rest 60", (lambda d: lambda f: f["peak"] is not None and f["peak"] >= 1 and f["mins"] < d)(d), minutes=60)
for p in (0.25, 0.5, 0.75, 1.5, 2, 2.5, 4):
    add(f"was up {p}%+ then lost rest 60 (fine step)", up(p), minutes=60)
# gave back: was up p and ended as a loss of at least x
for p in (1, 3, 5):
    for x in (2, 5):
        add(f"was up {p}%+ then lost {x}%+ rest 60", (lambda p, x: lambda f: f["peak"] is not None and f["peak"] >= p and f["ret"] <= -x)(p, x), minutes=60)
add("was up 1%+ OR lost under 5% rest 60", lambda f: (f["peak"] is not None and f["peak"] >= 1) or f["ret"] > -5, minutes=60)
add("NOT (never up 1% and lost 10%+) rest 60", lambda f: not ((f["peak"] is None or f["peak"] < 1) and f["ret"] <= -10), minutes=60)
add("NOT (quick under 3 min and never up 1%) rest 60", lambda f: not ((f["peak"] is None or f["peak"] < 1) and f["mins"] < 3), minutes=60)
# rest by kind of loss: long after a give-back, short/none after a dead loss
for a, b in ((60, 15), (60, 30), (90, 30), (90, 0), (75, 0), (120, 0), (90, 60), (120, 60), (45, 0)):
    add(f"rest {a} after a loss that was up 1%+, {b} after one that never was", lambda f: True, minutes=(lambda a, b: lambda f: a if (f["peak"] is not None and f["peak"] >= 1) else b)(a, b))
# either side versions
for m in (30, 45, 60, 90):
    add(f"was up 1%+ then lost, either side, rest {m}", up(1), minutes=m, same_side=False)
    add(f"was up 5%+ then lost, either side, rest {m}", up(5), minutes=m, same_side=False)
    add(f"held under 30 min, either side, rest {m}", lambda f: f["mins"] < 30, minutes=m, same_side=False)
    add(f"trail, either side, rest {m}", lambda f: f["kind"] == "trail", minutes=m, same_side=False)
# tiny wins with the give-back idea: a win under w that had been up 10%+ (gave nearly all back)
for w in (1, 2, 3):
    add(f"losses + wins under +{w}% that had been up 10%+ rest 60", lambda f: f["ret"] <= 0 or (f["peak"] is not None and f["peak"] >= 10), minutes=60, win_under=w)
if __name__ == "__main__":
    lo = int(sys.argv[1]); hi = int(sys.argv[2]); t0 = time.time(); out = open(lk.HERE + "/tried.jsonl", "a")
    print(len(V))
    for name, pred, kw in V[lo:hi]:
        row, by, ref, sc = lk.score(name, lk.loss_rule(pred, **kw)); row["batch"] = "batch2"
        out.write(json.dumps(row) + "\n"); out.flush(); print(lk.show(row), flush=True)
    lk.save_peaks(); print("secs", round(time.time() - t0))

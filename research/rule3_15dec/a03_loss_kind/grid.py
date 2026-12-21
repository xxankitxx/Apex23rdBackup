"""a03 grid. usage: py -3.13 grid.py <batch>. Appends rows to tried.jsonl (one row per variant)."""
import sys, json, time, lk
R = lk.R
V = {}  # batch -> list of (name, kwargs)
def add(b, name, pred, **kw): V.setdefault(b, []).append((name, pred, kw))
ANY = lambda f: True
# --- A size of the loss (percent)
for m in (30, 60, 120):
    for x in (0, 1, 2, 3, 5, 7.5, 10, 12.5, 15, 20):
        add("size", f"loss worse than -{x}% rest {m}", (lambda x: lambda f: f["ret"] <= -x)(x), minutes=m)
    for x in (1, 2, 3, 5, 7.5, 10):
        add("size", f"loss smaller than -{x}% rest {m}", (lambda x: lambda f: f["ret"] > -x)(x), minutes=m)
for lo, hi in ((3, 10), (5, 10), (5, 15), (3, 15), (2, 8), (5, 12.5), (7.5, 15)):
    add("size", f"loss between -{lo} and -{hi}% rest 60", (lambda lo, hi: lambda f: -hi < f["ret"] <= -lo)(lo, hi), minutes=60)
# --- B how it ended
KINDS = ("trail", "stop", "stall", "time", "be_lock", "stall_lock", "ramp_lock", "target")
for m in (30, 60, 120):
    for k in KINDS:
        add("kind", f"only losses ended by {k} rest {m}", (lambda k: lambda f: f["kind"] == k)(k), minutes=m)
        add("kind", f"all losses except {k} rest {m}", (lambda k: lambda f: f["kind"] != k)(k), minutes=m)
    add("kind", f"trail or stop rest {m}", lambda f: f["kind"] in ("trail", "stop"), minutes=m)
    add("kind", f"locks only (be/stall/ramp lock) rest {m}", lambda f: f["kind"].endswith("lock"), minutes=m)
    add("kind", f"all but locks rest {m}", lambda f: not f["kind"].endswith("lock"), minutes=m)
# --- C how long the losing trade lasted
for m in (30, 60, 120):
    for d in (1, 2, 3, 5, 10, 15, 30):
        add("dur", f"quick loss, held under {d} min, rest {m}", (lambda d: lambda f: f["mins"] < d)(d), minutes=m)
        add("dur", f"slow loss, held {d} min or more, rest {m}", (lambda d: lambda f: f["mins"] >= d)(d), minutes=m)
# --- D was it ever in profit before losing (peak of the bid over the entry while held; no tape path -> counts as given by `nop`)
for m in (30, 60, 120):
    for p in (0.5, 1, 2, 3, 5, 7, 10, 15):
        add("peak", f"never up {p}% before losing, rest {m}", (lambda p: lambda f: f["peak"] is None or f["peak"] < p)(p), minutes=m)
        add("peak", f"was up {p}%+ then lost, rest {m}", (lambda p: lambda f: f["peak"] is not None and f["peak"] >= p)(p), minutes=m)
# --- E rupees
for m in (60,):
    for x in (1000, 3000, 10000, 30000, 100000, 1000000, 10000000):
        add("rs", f"loss worse than Rs {x:,} rest {m}", (lambda x: lambda f: f["rs"] <= -x)(x), minutes=m)
        add("rs", f"loss smaller than Rs {x:,} rest {m}", (lambda x: lambda f: f["rs"] > -x)(x), minutes=m)
# --- F tiny wins count too
for m in (30, 60, 120):
    for w in (0.5, 1, 2, 3, 5, 10):
        add("tiny", f"losses and wins under +{w}% rest {m}", ANY, minutes=m, win_under=w)
for w in (1, 2, 3, 5):
    add("tiny", f"ONLY wins under +{w}% (not losses) rest 60", lambda f: f["ret"] > 0, minutes=60, win_under=w)
# --- G rest length scaled to the loss
for k in (2, 3, 4, 6, 8, 10, 15, 20):
    add("scale", f"rest = {k} min per 1% lost", ANY, minutes=(lambda k: lambda f: k * abs(f["ret"]))(k))
    add("scale", f"rest = {k} min per 1% lost, at least 15, at most 120", ANY, minutes=(lambda k: lambda f: min(120, max(15, k * abs(f["ret"]))))(k))
    add("scale", f"rest = {k} min per 1% lost, at least 30", ANY, minutes=(lambda k: lambda f: max(30, k * abs(f["ret"])))(k))
for a, b, c in ((30, 60, 120), (15, 60, 120), (60, 60, 120), (30, 60, 90), (60, 90, 120), (120, 60, 30), (90, 60, 30), (120, 60, 60), (60, 30, 30), (120, 120, 60), (60, 120, 180), (45, 90, 180)):
    add("scale", f"rest {a} if loss under 5%, {b} if 5-10%, {c} if worse", ANY, minutes=(lambda a, b, c: lambda f: a if f["ret"] > -5 else (b if f["ret"] > -10 else c))(a, b, c))
for k in (100, 200, 300, 500):
    add("scale", f"INVERSE rest = {k} / loss% (small loss, long rest), max 180", ANY, minutes=(lambda k: lambda f: min(180, k / max(0.5, abs(f["ret"]))))(k))
# --- H either side / no family versions of the main cuts
for nm, p in (("any loss", ANY), ("loss worse than -5%", lambda f: f["ret"] <= -5), ("loss worse than -10%", lambda f: f["ret"] <= -10), ("never up 2%", lambda f: f["peak"] is None or f["peak"] < 2),
              ("was up 5%+", lambda f: f["peak"] is not None and f["peak"] >= 5), ("quick under 5 min", lambda f: f["mins"] < 5), ("slow 10 min+", lambda f: f["mins"] >= 10), ("trail", lambda f: f["kind"] == "trail")):
    add("scope", f"{nm}, either side, family, rest 60", p, minutes=60, same_side=False)
    add("scope", f"{nm}, same side, ANY book, rest 60", p, minutes=60, family=False)
    add("scope", f"{nm}, either side, ANY book, rest 60", p, minutes=60, family=False, same_side=False)
    add("scope", f"{nm}, same side, ANY book, rest 30", p, minutes=30, family=False)

if __name__ == "__main__":
    b = sys.argv[1]; lo = int(sys.argv[2]) if len(sys.argv) > 2 else 0; hi = int(sys.argv[3]) if len(sys.argv) > 3 else 10**9
    t0 = time.time(); out = open(lk.HERE + "/tried.jsonl", "a")
    print(b, len(V[b]))
    for name, pred, kw in V[b][lo:hi]:
        row, by, ref, sc = lk.score(name, lk.loss_rule(pred, **kw)); row["batch"] = b
        out.write(json.dumps(row) + "\n"); print(lk.show(row))
    print("secs", round(time.time() - t0))

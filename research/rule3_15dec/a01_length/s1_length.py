import json, os, time, lib as B
t0 = time.time(); out = []
o, _, _ = B.row("no rule", None); print(B.show(o)); out.append(o)
LENS = [5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 55, 60, 65, 70, 75, 80, 90, 105, 120, 150, 180, 240, 300, B.INF]
for ss in (True, False):
    for L in LENS:
        nm = f"{'side' if ss else 'either'} {('day' if L == B.INF else L)}"
        o, _, _ = B.row(nm, B.timed(L, ss), f"rest {L} min after a family loss, {'side that lost' if ss else 'either side'}")
        o["minutes"] = "rest of day" if L == B.INF else L; o["same_side"] = ss
        print(B.show(o)); out.append(o)
json.dump(out, open(os.path.join(B.HERE, "s1_length.json"), "w"), indent=1)
print(len(out), "rows", round(time.time() - t0), "s")

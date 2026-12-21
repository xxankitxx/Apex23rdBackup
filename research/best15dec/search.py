"""15 Dec: fixed combinations of books as the conductor, all under the engine's live rules, one footing.
Stage 1: every Leader-family book in the Leader's place x every subset of the other three (and no Leader at all).
Stage 2: the best five of stage 1, each with one extra outside book (all others).   Writes search.json."""
import itertools, json, os, time
import bkit as BK
K = BK.K; HERE = os.path.dirname(os.path.abspath(__file__))
LEADS = [b for b in K.BOOKS if "c20_9" in b]; OUT = [b for b in K.BOOKS if "c20_9" not in b and b not in BK.REST]
rows = []; t0 = time.time()


def one(lead, others, extra):
    by, _ = BK.run({"lead": lead, "others": list(others), "extra": list(extra)}); sc = K.evaluate(by)
    r = {"lead": lead, "others": list(others), "extra": list(extra), **{k: {"end_rs": sc[k]["end_rs"], "trades": sc[k]["trades"], "lost": sc[k]["lost"], "fall": sc[k]["deepest_fall_pct"]} for k in ("all36", "live10", "first18", "last18", "no_big_days", "real_costs")}}
    rows.append(r); return r


subs = [c for n in range(4) for c in itertools.combinations(BK.REST, n)]
for lead in LEADS + [None]:
    for s in subs:
        if lead is None and not s:
            continue
        one(lead, s, ())
json.dump(rows, open(os.path.join(HERE, "search.json"), "w")); print("stage 1", len(rows), round(time.time() - t0), "s", flush=True)
top = sorted(rows, key=lambda r: -r["all36"]["end_rs"])[:5]
for t in top:
    for x in OUT:
        one(t["lead"], t["others"], (x,))
    json.dump(rows, open(os.path.join(HERE, "search.json"), "w")); print("stage 2", t["lead"], t["others"], len(rows), round(time.time() - t0), "s", flush=True)

"""a10 audit, part 2: placebos. py -3.13 placebo.py <kind> <side|either> [draws]
kind  any   : every signal that reaches the rule is refused with a fixed chance (count matched to the real rule's refusals)
      fam   : only a signal whose family already had an account trade today is refused with a fixed chance (same-family signals)
      near  : only a signal within 60 min of an account trade of its family (same side for 'side'), won or lost, refused with a fixed chance
      rest  : a 60-minute rest exactly like rule 3, but started by a coin toss after an account trade, not by its loss
The chance is tuned so the average number of refusals equals the real rule's (19 / 53)."""
import random, statistics as st
from common10 import *
kind, ver = sys.argv[1], sys.argv[2]; N = int(sys.argv[3]) if len(sys.argv) > 3 else 1000
same = ver == "side"; real_rule = SIDE if same else EITHER
NOBIG = K.NOBIG; H1, H2, LIVE = K.H1, K.H2, K.LIVE


def make(p, rng):
    coin = {}
    def rule(day, trig, m, t, closed, ctx):
        f = R.fam(m["book"])
        if kind == "any":
            return "placebo" if rng.random() < p else None
        if kind == "fam":
            if any(R.fam(x["src"]) == f for x in closed):
                return "placebo" if rng.random() < p else None
            return None
        if kind == "near":
            for x in reversed(closed):
                if trig >= float(x["t_out"]) + 3600.0:
                    break
                if R.fam(x["src"]) == f and (not same or x["rr"] == t["rr"]):
                    return "placebo" if rng.random() < p else None
            return None
        if kind == "rest":
            for x in reversed(closed):
                if trig >= float(x["t_out"]) + 3600.0:
                    break
                k = (day, x["src"], x["t_in"])
                if k not in coin:
                    coin[k] = rng.random() < p
                if coin[k] and R.fam(x["src"]) == f and (not same or x["rr"] == t["rr"]):
                    return "placebo rest"
            return None
    return rule


def score(by, ref):
    a, _ = mywalk(by, K.DAYS)
    return {"end": a["end_rs"], "trades": a["trades"], "lost": a["lost"], "fall": a["fall_pct"], "nobig": mywalk(by, NOBIG)[0]["end_rs"], "live": mywalk(by, LIVE)[0]["end_rs"],
            "h1": mywalk(by, H1)[0]["end_rs"], "h2": mywalk(by, H2)[0]["end_rs"], "costs": mywalk(by, K.DAYS, 0.005, 25e5)[0]["end_rs"],
            "ref": len(ref), "ref_w": sum(r["ret_pct"] > 0 for r in ref)}


base = score(*R.run(None)); real = score(*R.run(real_rule)); target = real["ref"]
# tune the chance (kept in the result file; a second call adds more draws with new seeds)
FN = os.path.join(HERE, f"placebo_{kind}_{ver}.json"); t0 = time.time()
old = json.load(open(FN, encoding="utf-8")) if os.path.exists(FN) else None
if old:
    p = old["chance"]; rows = old["rows"]
else:
    rows = []; lo, hi = 0.0, 1.0; p = 0.1
    for step in range(6):
        cnt = st.mean(len(R.run(make(p, random.Random(9000 + step * 100 + i)))[1]) for i in range(30))
        if cnt > target: hi = p
        else: lo = p
        p = (lo + hi) / 2
    print(kind, ver, "chance tuned to", round(p, 4), "last mean count", round(cnt, 1), "target", target, flush=True)
first = len(rows)
for i in range(first, first + N):
    rows.append(score(*R.run(make(p, random.Random(i)))))
    if time.time() - t0 > 70:
        break
n = len(rows)


def pct(key, val, src=None, higher_is_better=True):
    src = rows if src is None else src
    return round(100.0 * sum((r[key] < val) if higher_is_better else (r[key] > val) for r in src) / max(1, len(src)), 1)


def q(key, src=None):
    v = sorted(r[key] for r in (rows if src is None else src))
    return [v[int(f * (len(v) - 1))] for f in (0.05, 0.25, 0.5, 0.75, 0.95)] if v else []


close = [r for r in rows if abs(r["ref"] - target) <= max(2, target // 8)]
for r in rows:
    r["lshare"] = r["lost"] / r["trades"]; r["ref_l"] = r["ref"] - r["ref_w"]; r["ref_lshare"] = (r["ref_l"] / r["ref"]) if r["ref"] else 0.5
real["lshare"] = real["lost"] / real["trades"]; real["ref_l"] = real["ref"] - real["ref_w"]; real["ref_lshare"] = real["ref_l"] / real["ref"]
res = {"kind": kind, "version": ver, "draws": n, "chance": p, "base": base, "real": real, "mean_refusals": st.mean(r["ref"] for r in rows), "draws_with_close_count": len(close),
       "placebo_5_25_50_75_95": {k: q(k) for k in ("end", "nobig", "live", "h1", "h2", "costs", "lost", "lshare", "ref", "ref_l", "ref_lshare")},
       "real_beats_pct_of_draws": {k: pct(k, real[k]) for k in ("end", "nobig", "live", "h1", "h2", "costs")},
       "real_beats_pct_of_draws_close_count": {k: pct(k, real[k], close) for k in ("end", "nobig", "live", "h1", "h2", "costs")},
       "real_fewer_losers_than_pct": pct("lost", real["lost"], None, False), "real_lower_loser_share_than_pct": pct("lshare", real["lshare"], None, False),
       "real_fewer_losers_than_pct_close": pct("lost", real["lost"], close, False), "real_lower_loser_share_than_pct_close": pct("lshare", real["lshare"], close, False),
       "real_refused_loser_share_higher_than_pct": pct("ref_lshare", real["ref_lshare"]),
       "draws_beating_base_pct": round(100 * sum(r["end"] > base["end"] for r in rows) / n, 1), "rows": rows}
dump(f"placebo_{kind}_{ver}.json", res)
print(json.dumps({k: v for k, v in res.items() if k not in ("rows", "base", "real")}))

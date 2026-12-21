"""stage 2: every combination of the 11 'who rests after whose loss' cells that do anything (side that lost, 60 min). 2,048 ways.
usage: s2_cells.py 0..7  (eighth), then s2_cells.py join"""
import sys, json, os, time, who as W
FA = W.FAMS; S = W.SHORT
DEAD = {("Opening range", "Opening range"), ("Pullback", "Pullback"), ("Opening range", "Breakout"), ("Pullback", "Opening range"), ("Breakout", "Opening range")}
CELLS = [(a, b) for a in FA for b in FA if (a, b) not in DEAD]
assert len(CELLS) == 11
def nm(mask): return " ".join(S[a] + ">" + S[b] for i, (a, b) in enumerate(CELLS) if mask >> i & 1) or "(none)"
if sys.argv[1] != "join":
    h = int(sys.argv[1]); rows = []; t0 = time.time()
    for mask in range(h << 8, (h + 1) << 8):
        on = {c for i, c in enumerate(CELLS) if mask >> i & 1}
        row, by, ref, sc = W.score(nm(mask), W.make(lambda lf, cf, lb, cb, on=on: (lf, cf) in on))
        row["mask"] = mask; row.pop("per_family"); rows.append(row)
    W.dump(f"s2_cells_{h}.json", rows); print(len(rows), round(time.time() - t0, 1), "s")
else:
    rows = [r for h in range(8) for r in json.load(open(os.path.join(W.HERE, f"s2_cells_{h}.json")))]
    W.dump("s2_cells.json", rows); [os.remove(os.path.join(W.HERE, f"s2_cells_{h}.json")) for h in range(8)]
    base = rows[0]; print(len(rows), "combinations"); print(W.show(base))
    for key in ("all36", "first18", "last18", "no_big_days", "real_costs", "live10"):
        print("-- top 6 by", key)
        for r in sorted(rows, key=lambda r: -r[key])[:6]: print(W.show(r))
    print("-- fewest losers with no winner refused")
    for r in sorted([r for r in rows if r["ref_winners"] == 0], key=lambda r: (r["lost"], -r["all36"]))[:6]: print(W.show(r))
    # each cell: average effect of switching it on, over all 1,024 settings of the others (money ratio, losers, both halves)
    import math
    by = {r["mask"]: r for r in rows}
    print("-- each cell switched on vs off, over the 1,024 settings of the other ten: share of settings where ON has more money (all / first18 / last18 / no big days / live), median money ratio, average change in losers and trades")
    out = {}
    for i, (a, b) in enumerate(CELLS):
        pairs = [(by[m | 1 << i], by[m]) for m in by if not m >> i & 1]
        sh = {k: sum(x[k] > y[k] for x, y in pairs) / len(pairs) for k in ("all36", "first18", "last18", "no_big_days", "live10", "real_costs")}
        eq = sum(x["all36"] == y["all36"] for x, y in pairs) / len(pairs)
        med = sorted(x["all36"] / y["all36"] for x, y in pairs)[len(pairs) // 2]
        dl = sum(x["lost"] - y["lost"] for x, y in pairs) / len(pairs); dt = sum(x["trades"] - y["trades"] for x, y in pairs) / len(pairs)
        out[S[a] + ">" + S[b]] = dict(sh, median_money_ratio=round(med, 3), d_lost=round(dl, 2), d_trades=round(dt, 2))
        print(f"loss of {S[a]} rests {S[b]}: all {sh['all36']:.2f} f18 {sh['first18']:.2f} l18 {sh['last18']:.2f} nobig {sh['no_big_days']:.2f} live {sh['live10']:.2f} cost {sh['real_costs']:.2f} | ratio x{med:.2f} | losers {dl:+.2f} trades {dt:+.2f} (winners {dt-dl:+.2f})")
    W.dump("s2_cell_effects.json", out)
    # choose on one half, read the other
    for a, b in (("first18", "last18"), ("last18", "first18"), ("no_big_days", "all36"), ("live10", "first18")):
        top = sorted(rows, key=lambda r: -r[a])[:20]
        rk = sorted(rows, key=lambda r: -r[b]); pos = {r["mask"]: i for i, r in enumerate(rk)}
        print(f"-- chosen on {a}: best = {top[0]['name']}; its rank on {b}: {pos[top[0]['mask']]+1} of 2048; top-20 median rank on {b}: {sorted(pos[r['mask']]+1 for r in top)[10]}; base rank on {b}: {pos[0]+1}; rule3-side rank: {pos[[r['mask'] for r in rows if r['name']=='L>L B>B'][0]]+1}")
        print("   ", W.show(top[0]))

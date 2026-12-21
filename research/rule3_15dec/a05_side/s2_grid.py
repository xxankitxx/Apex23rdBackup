"""Step 2: the grid. Every variant is listed in s2_grid.json."""
import json, itertools, time
import side as S
rows = []
def go(group, name, **kw):
    by, ref, sc = S.score(S.make(**kw)); r = S.row(name, sc, ref); r["group"] = group; r["kw"] = {k: (list(v) if isinstance(v, tuple) else v) for k, v in kw.items()}
    rows.append(r); return r
MIN = [15, 30, 45, 60, 90, 120, 180, None]
M5 = [30, 60, 90, 120, None]
t0 = time.time()
_, _, sc0 = S.score(None); base = S.row("today's four", sc0, []); base["group"] = "base"; base["kw"] = None; rows.append(base)
for ls, mn, scp, blk in itertools.product([None, "CE", "PE"], MIN, ["family", "account"], ["same", "either"]):
    go("G1 side", f"after {ls or 'any'} loss, rest {blk} side, {scp}, {mn or 'day'}m", lost_side=ls, minutes=mn, scope=scp, block=blk)
for how, wa, when, mn, scp in itertools.product(["open", "prev", "t30"], ["with", "against"], ["in", "out"], M5, ["family", "account"]):
    go("G2 loser direction", f"loser {wa} {how}@{when}, same side, {scp}, {mn or 'day'}m", loser_dir=(how, wa), loser_when=when, minutes=mn, scope=scp)
for wa, mn, scp in itertools.product(["with", "against"], M5, ["family", "account"]):
    go("G2s engine trend30", f"loser {wa} engine trend30, same side, {scp}, {mn or 'day'}m", sig=("t30", wa), minutes=mn, scope=scp)
for rg, mn in itertools.product(["DIRECTIONAL", "EXHAUSTION", "WARMING", "CHOP", "QUIET"], [60, None]):
    go("G2r engine regime", f"loser regime {rg}, same side, family, {mn or 'day'}m", sig=("regime", rg), minutes=mn)
for how, wa, mn, scp in itertools.product(["open", "prev", "t30"], ["with", "against"], M5, ["family", "account"]):
    go("G3 candidate direction", f"refuse only cand {wa} {how} now, same side, {scp}, {mn or 'day'}m", cand_dir=(how, wa), minutes=mn, scope=scp)
for bf, mn, scp in itertools.product([-20, -10, 0, 10, 20], [30, 60, 90, 120, 180, None], ["family", "account"]):
    go("G4 level", f"while index wrong side of loser entry (slack {bf}), {scp}, {mn or 'day'}m", level="wrong", buf=bf, minutes=mn, scope=scp)
for ls, how, wa, mn in itertools.product(["CE", "PE"], ["open", "t30"], ["with", "against"], [60, 120, None]):
    go("G5 side x direction", f"after {ls} loss {wa} {how}, same side, family, {mn or 'day'}m", lost_side=ls, loser_dir=(how, wa), minutes=mn)
for mn, scp in itertools.product(MIN, ["family", "account"]):
    go("P1 placebo after a WIN", f"PLACEBO after a win rest same side, {scp}, {mn or 'day'}m", after="win", minutes=mn, scope=scp)
    go("P2 placebo opposite side", f"PLACEBO after a loss rest the OTHER side, {scp}, {mn or 'day'}m", block="opposite", minutes=mn, scope=scp)
print(len(rows) - 1, "variants", round(time.time() - t0, 1), "s")
json.dump(rows, open(S.HERE + "/s2_grid.json", "w"), indent=1, default=str)
print(S.show(base))
for g in sorted(set(r["group"] for r in rows) - {"base"}):
    rs = [r for r in rows if r["group"] == g]
    print(f"\n== {g}: {len(rs)} variants; beat today's four on all36: {sum(r['all36'] > base['all36'] for r in rs)}; "
          f"beat it on all of all36/live/f18/l18/nobig/cost: {sum(all(r[k] > base[k] for k in ('all36','live10','first18','last18','no_big_days','real_costs')) for r in rs)}")
    for r in sorted(rs, key=lambda r: -r["all36"])[:6]: print(S.show(r))

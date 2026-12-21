"""Step 4: neighbours (fine minutes), two-speed rule, shadow account c9s."""
import json, itertools, time
import side as S
rows = []
def go(group, name, rule, kw):
    by, ref, sc = S.score(rule); r = S.row(name, sc, ref); r["group"] = group; r["kw"] = kw; rows.append(r); return r
def either(*rules):
    def rule(*a):
        for q in rules:
            m = q(*a)
            if m: return m
        return None
    return rule
t0 = time.time()
FM = [20, 30, 40, 45, 50, 55, 60, 65, 70, 75, 80, 90, 105]
for mn in FM:
    go("F rule3", f"rule 3 side that lost, family, {mn}m", S.make(minutes=mn), {"minutes": mn})
    for how in ("open", "t30", "prev"):
        go(f"F against {how}", f"loser against {how}, family, {mn}m", S.make(minutes=mn, loser_dir=(how, "against")), {"minutes": mn, "loser_dir": [how, "against"]})
        go(f"F with {how}", f"loser with {how}, family, {mn}m", S.make(minutes=mn, loser_dir=(how, "with")), {"minutes": mn, "loser_dir": [how, "with"]})
    go("F level-10", f"index wrong side of loser entry by 10+, family, {mn}m", S.make(minutes=mn, level="wrong", buf=-10), {"minutes": mn, "level": "wrong", "buf": -10})
    go("F CE", f"after CE loss, family, {mn}m", S.make(minutes=mn, lost_side="CE"), {"minutes": mn, "lost_side": "CE"})
    go("F PE", f"after PE loss, family, {mn}m", S.make(minutes=mn, lost_side="PE"), {"minutes": mn, "lost_side": "PE"})
# two-speed: against the day's direction -> long rest; with it -> short rest
for how, n1, n2 in itertools.product(["open", "t30"], [45, 60, 75, 90], [10, 15, 20, 30, 45]):
    go("T two-speed", f"two-speed {how}: against {n1}m, with {n2}m", either(S.make(minutes=n1, loser_dir=(how, "against")), S.make(minutes=n2, loser_dir=(how, "with"))),
       {"two_speed": how, "against_min": n1, "with_min": n2})
# against direction OR index still well on the wrong side
for n1, bf in itertools.product([45, 60, 75], [-20, -10, 0]):
    go("U union", f"against open OR index wrong side by {-bf}+, {n1}m", either(S.make(minutes=n1, loser_dir=("open", "against")), S.make(minutes=n1, level="wrong", buf=bf)),
       {"union": True, "minutes": n1, "buf": bf})
print(len(rows), "variants", round(time.time() - t0, 1), "s")
json.dump(rows, open(S.HERE + "/s4_fine.json", "w"), indent=1, default=str)
for g in sorted(set(r["group"] for r in rows)):
    print("\n==", g)
    for r in [r for r in rows if r["group"] == g]: print(S.show(r).replace("  ", " ").replace("  ", " "))

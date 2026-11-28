"""s09: the arbitration rules that already run in shadow, tested on the proposed pool.
 a) the family vote (R-019, frozen 9 Nov: c20_9y only if agree_same >= 7; R-020: c20_9s only if agree_same >= 6)
 b) the two account policies of 13 Nov: side lock and whipsaw pause (apex.engine.conductor.offline_admit)
 c) 'unanimity': take the leader's trigger only if c20_9s fired the same second (the intersection of both books' vetoes)"""
import pandas as pd
from common import *
from apex.engine import conductor as cond

NORM = [d for d in DAYS if d not in EXP]; EXPD = [d for d in DAYS if d in EXP]


def typed(norm_members, exp_members, admit=None):
    a = acct(norm_members, admit=admit, days=NORM); a.update(acct(exp_members, admit=admit, days=EXPD)); return a


base = acct(LIVE)
prop = typed([TS, "c20_9t"], [TS])
print("baseline :", short(base)); print("proposal :", short(prop))

print("\n(a) the family vote on the leader's own trades (photograph item agree_same)")
df = lab.trades()
y = df[df.book == "c20_9y"]
print("   agree_same available on", int(y.w_agree_same.notna().sum()), "of", len(y), "c20_9y trades; distribution:", y.w_agree_same.value_counts().sort_index().to_dict())
for line in (5, 6, 7, 8):
    print(f"   block c20_9y when agree_same < {line}:")
    r = lab.veto_test(lambda row, line=line: row["w_agree_same"] < line, books=["c20_9y"])
r = lab.veto_test(lambda row: row["w_agree_same"] < 7 and row["day"] >= "2026-11-09", books=["c20_9y"])
print("   ^ R-019 on its forward days only (from 9 Nov)")
for line in (6, 7):
    adm = lab.photo_admit(lambda w, t, m, line=line: (m["book"] != TS and not m["book"].endswith("9y")) or w["agree_same"] >= line)
    r_ = typed([TS, "c20_9t"], [TS], admit=adm)
    print(f"   proposal + leader needs agree_same >= {line}: {short(r_)}")
    lab.compare(r_, prop)

print("\n(b) the account policies of 13 Nov on the proposed pool")
for pol in ("sidelock", "whipsaw"):
    adm = cond.offline_admit(pol)
    r_ = typed([TS, "c20_9t"], [TS], admit=adm)
    print(f"   proposal + {pol}: {short(r_)}")
    lab.compare(r_, prop)
    r_ = acct(LIVE, admit=adm)
    print(f"   baseline + {pol}: {short(r_)}")
    lab.compare(r_, base)

print("\n(c) unanimity: the leader's trigger is taken only if c20_9s fired the same second on the same contract")
B = books_with_ts()
def unanimous(trig, m, t, taken, books):
    if m["book"] != TS:
        return None
    for x in (books.get("c20_9s") or {}).get("trades") or []:
        if abs((x.get("trigger_t") or x["t_in"]) - trig) < 1.5 and x["key"] == t["key"]:
            return None
    # c20_9s may be silent because it is HOLDING its own trade (state), not because of its veto: that is not a refusal
    for x in (books.get("c20_9s") or {}).get("trades") or []:
        if (x.get("trigger_t") or x["t_in"]) < trig - 1.5 and trig < x["t_out"]:
            return None
    return "c20_9s did not fire"
r_ = typed([TS, "c20_9t"], [TS], admit=unanimous)
print(f"   proposal + unanimity with c20_9s: {short(r_)}")
c = lab.compare(r_, prop)
blocked = []
for d in DAYS:
    kp = {tkey(t) for t in r_[d]["trades"]}
    blocked += [(d, t["time_in"], t["ret_pct"]) for t in prop[d]["trades"] if tkey(t) not in kp and t["src"] == TS]
print("   leader trades refused:", len(blocked), " winners", sum(b[2] > 0 for b in blocked), " sum", round(sum(b[2] for b in blocked), 1))
for b in blocked:
    print("     ", b)

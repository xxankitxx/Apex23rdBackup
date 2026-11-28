"""s08: tests of the three steps of the proposal.
 step 1  R-021: the siblings may take the account on NORMAL days only (leader unchanged, c20_9y)
 step 2  the leader is ts_c20_9y (tp on expiry days, st15 on normal days) instead of c20_9y
 step 3  the normal-day siblings are reduced to c20_9t
plus the trade-level shuffle test of step 1 on the account's own recorded trades, and what the freeze dates leave as
forward evidence."""
import random, statistics
import pandas as pd
from common import *

NORM = [d for d in DAYS if d not in EXP]; EXPD = [d for d in DAYS if d in EXP]
SIB = ["c20_9s", "c20_9v", "c20_9x", "c20_9t"]


def typed(norm_members, exp_members):
    a = acct(norm_members, days=NORM); a.update(acct(exp_members, days=EXPD)); return a


base = acct(LIVE)
s1 = typed(["c20_9y"] + SIB, ["c20_9y"])
s2 = typed([TS] + SIB, [TS])
s3 = typed([TS, "c20_9t"], [TS])
for nm, new, old in (("step 1: siblings on normal days only (R-021), leader c20_9y", s1, base),
                     ("step 2: leader ts_c20_9y instead of c20_9y", s2, s1),
                     ("step 3: normal-day siblings reduced to c20_9t", s3, s2),
                     ("all three steps against the baseline", s3, base),
                     ("steps 1+2 (ts > 9s > 9v > 9x > 9t, siblings normal days only) against the baseline", s2, base)):
    print(f"\n{nm}\n   new: {short(new)}\n   old: {short(old)}")
    lab.compare(new, old)

print("\n--- step 1 as a veto on the account's own recorded trades (book 'conductor'): block an expiry-day trade copied from a sibling ---")
df = lab.trades()
c = df[df.book == "conductor"]
print("recorded account trades:", len(c), " owners:", c.owner_book.value_counts().to_dict())
r = lab.veto_test(lambda row: bool(row["expiry_day"]) and row["owner_book"] != "c20_9y", books=["conductor"])
print("   blocked by day:", r["blocked_by_day"])
print("--- the same on normal days (what step 1 KEEPS): a normal-day trade copied from a sibling ---")
r2 = lab.veto_test(lambda row: (not bool(row["expiry_day"])) and row["owner_book"] != "c20_9y", books=["conductor"])
print("   'blocked' by day:", r2["blocked_by_day"])

print("\n--- forward evidence only (after each rule's freeze date) ---")
print("c20_9y's vetoes (R-018) were frozen on 4 Nov; the expiry days after it: 9 Nov only.")
for d in ["2026-11-09"]:
    print(f"   {d}: live pool {base[d]['ret_day_pct']:+.1f}, siblings blocked {s1[d]['ret_day_pct']:+.1f}")
print("the five-book pool was fixed on 9 Nov; sessions from 9 Nov (5):")
for nm, r_ in (("baseline", base), ("step 1", s1), ("steps 1+2", s2), ("steps 1+2+3", s3), ("ts alone", acct([TS])), ("c20_9y alone", acct(["c20_9y"]))):
    print(f"   {nm:14s} " + "  ".join(f"{d[5:]} {r_[d]['ret_day_pct']:+6.1f}" for d in DAYS[-5:]) + f"   sum {sum(r_[d]['ret_day_pct'] for d in DAYS[-5:]):+.1f}")

print("\n--- how often is 'the leader alone beats the live pool' true by chance? among the ORIGINAL five books only ---")
for b in LIVE:
    r_ = acct([b]); lab_c = lab.compare(r_, base, show=False)
    print(f"   {b} alone: {tot(r_):+8.1f}  vs live {lab_c['sum_diff']:+7.1f}  better {lab_c['better']} worse {lab_c['worse']} same {lab_c['same']}  p {lab_c['p_signflip']:.3f}")

print("\n--- trade counts by day: baseline against the proposal (the owner wants more trades, fewer losers) ---")
print(f"   {'day':10s} {'type':6s} | {'base %':>7s} {'n':>3s} {'W':>3s} {'L':>3s} | {'new %':>7s} {'n':>3s} {'W':>3s} {'L':>3s} | {'diff':>7s}")
for d in DAYS:
    b, n = base[d], s3[d]
    print(f"   {d} {'EXPIRY' if d in EXP else 'normal':6s} | {b['ret_day_pct']:+7.1f} {b['n']:3d} {b['wins']:3d} {b['losses']:3d} | {n['ret_day_pct']:+7.1f} {n['n']:3d} {n['wins']:3d} {n['losses']:3d} | {n['ret_day_pct'] - b['ret_day_pct']:+7.1f}")
print(f"   {'total':17s} | {tot(base):+7.1f} {sum(base[d]['n'] for d in DAYS):3d} {sum(base[d]['wins'] for d in DAYS):3d} {sum(base[d]['losses'] for d in DAYS):3d} | "
      f"{tot(s3):+7.1f} {sum(s3[d]['n'] for d in DAYS):3d} {sum(s3[d]['wins'] for d in DAYS):3d} {sum(s3[d]['losses'] for d in DAYS):3d} | {tot(s3) - tot(base):+7.1f}")

"""s01: self-checks before any idea is scored.
 1. the slim cached day gives fastlab's own play loop the same trades as apex.fastlab.live_day (c20_9y, 19 Oct;
    the reference list is the output of s00_timing.py, which used the real live_day);
 2. runlib.to_sim equals lab.to_sim;
 3. the live account on the 13 discovery sessions is the brief's +935.5 %."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov\agents\a15_new_trend")
import runlib as R
import slim
from runlib import lab

REF = [('09:25', 'PE', 51.6, 'PREM_TRAIL'), ('09:35', 'CE', 12.7, 'FWD_TRAIL'), ('09:52', 'PE', -15.6, 'SL'), ('09:55', 'PE', 28.6, 'FWD_TRAIL'),
       ('10:19', 'CE', -0.6, 'BE_LOCK'), ('10:30', 'CE', -16.0, 'SL'), ('10:33', 'PE', 28.1, 'FWD_TRAIL'), ('11:34', 'PE', 16.3, 'FWD_TRAIL'),
       ('11:51', 'PE', 21.1, 'TIME'), ('12:16', 'PE', -17.3, 'SL'), ('12:41', 'PE', -15.3, 'SL'), ('12:55', 'PE', -15.6, 'SL'),
       ('13:10', 'PE', 49.6, 'TIME'), ('13:44', 'PE', -16.5, 'SL')]
from apex import fastlab as FL
D, L = slim.load("2026-10-19")
tr = FL.play(D, L, "c20_9y")
got = [(t['t_in'], t['side'], round(t['ret'], 1), t['why']) for t in tr]
print("1. c20_9y on the slim day equals the real live_day:", got == REF, len(got), "trades")
if got != REF:
    print(got)
a = R.to_sim("2026-10-19", tr, L.expiry)
b = lab.to_sim("2026-10-19", tr)
print("2. to_sim equal:", a == b)
s = lab.summary(R.base_account())
print("3. live account:", s["sum_pct"], "w/o best", s["sum_without_best_day"], "trades", s["trades"], s["by_day"])

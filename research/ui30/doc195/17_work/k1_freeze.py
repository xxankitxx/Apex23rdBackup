"""Counts the final curve on October and November, writes the table and the two function files."""
from f0 import *
import json,csv,hashlib
STEP=[0,.1,.2,.3,.4,.5,.6,.7,.8,.9,1,1.2,1.4,1.6,1.8,2,2.25,2.5,3,3.5,4,5]; USUAL={"opt":4.8,"idx":7.2}; WN=["90 seconds","5 minutes","10 minutes","20 minutes"]
rows=[];tot=np.zeros(len(STEP),int);looks=0
for kind,nm in (("opt","option"),("idx","NIFTY")):
    a,d=load(kind,"fit"); rec=(a[:,16] if kind=="opt" else a[:,5])*.7979; U,Dn=(a[:,20:24],a[:,24:28]) if kind=="opt" else (a[:,9:13],a[:,13:17]); m=(rec+USUAL[kind])/2
    print(nm,"average of the 30-minute minute change %.3f"%rec.mean(),"days",len(set(d)))
    for h in range(4):
        for way,X in (("up",U),("down",Dn)):
            x=X[:,h]/(m*math.sqrt(HM[h])); x=x[np.isfinite(x)]; k=[len(x) if s==0 else int((x>=s-1e-9).sum()) for s in STEP]; rows.append([nm,WN[h],way,len(set(d[np.isfinite(X[:,h])])),len(x)]+k); tot+=np.array(k); looks+=len(x)
with open("counts.csv","w",newline="",encoding="utf-8") as f:
    w=csv.writer(f); w.writerow(["price","window","direction","days","cases"]+["reached %g times"%s for s in STEP]); w.writerows(rows); w.writerow(["all","all","both",28,looks]+tot.tolist())
print("looks",looks); print("step   ",STEP); print("reached",tot.tolist()); print("in 100 ",[round(100*x/looks,1) for x in tot])
json.dump(dict(steps=STEP,reached=tot.tolist(),looks=looks,usual=dict(option=4.8,nifty=7.2)),open("counts.json","w"))
C=json.load(open("counts.json")); st=json.dumps(C["steps"]); rc=json.dumps(C["reached"])
PY=f'''"""Chance that a price is reached, counted and not modelled.

chance_reached(distance, minute_move, minutes, usual_move) -> how often in 100 the price got at least that far, or None.
  distance     points from the price now to the target or level, up or down alike
  minute_move  average change from one minute to the next over the last 30 minutes, in points (average_minute_move below)
  minutes      time allowed, 1.5 to 20
  usual_move   what a minute usually moves: 4.8 points for an option bought about 50 points in the money, 7.2 for NIFTY
Counted on 28 days, 19 October to 30 November 2026, judged once on 1 to 24 December. Table: counts.csv. Limits: research/ui30/doc195/17.md.
It says how often a price is touched. It does not say which way the price goes, and not that a trade wins."""
import math

STEPS = {st}
REACHED = {rc}      # of LOOKS, at least that many times the usual distance away
LOOKS = {C["looks"]}
USUAL = {{"option": 4.8, "nifty": 7.2}}


def _number(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x)


def average_minute_move(prices):
    """prices: one price a minute, oldest first. The last 31 are used; fewer than 6 is too short a record."""
    p = list(prices or [])[-31:]
    if len(p) < 6 or not all(_number(x) for x in p):
        return None
    return sum(abs(b - a) for a, b in zip(p, p[1:])) / (len(p) - 1)


def chance_reached(distance, minute_move, minutes, usual_move=USUAL["option"]):
    if not all(_number(x) for x in (distance, minute_move, minutes, usual_move)):
        return None
    if minute_move < 0 or usual_move <= 0 or minutes < 1.5 or minutes > 20:
        return None
    r = abs(distance) / ((minute_move + usual_move) / 2 * math.sqrt(minutes))
    if r >= STEPS[-1]:
        return 100 * REACHED[-1] / LOOKS
    i = 1
    while STEPS[i] <= r:
        i += 1
    share = (r - STEPS[i - 1]) / (STEPS[i] - STEPS[i - 1])
    return 100 * (REACHED[i - 1] + share * (REACHED[i] - REACHED[i - 1])) / LOOKS
'''
JS=f'''// Chance that a price is reached, counted and not modelled. Same function as chance_reached.py; the 20 cases in cases.json hold both.
// chanceReached(distance, minuteMove, minutes, usualMove) -> how often in 100 the price got at least that far, or null.
//   distance    points from the price now to the target or level, up or down alike
//   minuteMove  average change from one minute to the next over the last 30 minutes, in points (averageMinuteMove below)
//   minutes     time allowed, 1.5 to 20
//   usualMove   what a minute usually moves: 4.8 points for an option bought about 50 points in the money, 7.2 for NIFTY
// Counted on 28 days, 19 October to 30 November 2026, judged once on 1 to 24 December. Table: counts.csv. Limits: research/ui30/doc195/17.md.
// It says how often a price is touched. It does not say which way the price goes, and not that a trade wins.
(function (root, make) {{
  if (typeof module === 'object' && module.exports) module.exports = make();
  else root.ApexChance = make();
}})(typeof self !== 'undefined' ? self : this, function () {{
  'use strict';
  const STEPS = {st};
  const REACHED = {rc};      // of LOOKS, at least that many times the usual distance away
  const LOOKS = {C["looks"]};
  const USUAL = Object.freeze({{ option: 4.8, nifty: 7.2 }});
  const number = x => typeof x === 'number' && Number.isFinite(x);

  // prices: one price a minute, oldest first. The last 31 are used; fewer than 6 is too short a record.
  function averageMinuteMove(prices) {{
    const p = Array.isArray(prices) ? prices.slice(-31) : [];
    if (p.length < 6 || !p.every(number)) return null;
    let sum = 0;
    for (let i = 1; i < p.length; i++) sum += Math.abs(p[i] - p[i - 1]);
    return sum / (p.length - 1);
  }}

  function chanceReached(distance, minuteMove, minutes, usualMove = USUAL.option) {{
    if (![distance, minuteMove, minutes, usualMove].every(number)) return null;
    if (minuteMove < 0 || usualMove <= 0 || minutes < 1.5 || minutes > 20) return null;
    const r = Math.abs(distance) / ((minuteMove + usualMove) / 2 * Math.sqrt(minutes));
    if (r >= STEPS[STEPS.length - 1]) return 100 * REACHED[REACHED.length - 1] / LOOKS;
    let i = 1;
    while (STEPS[i] <= r) i++;
    const share = (r - STEPS[i - 1]) / (STEPS[i] - STEPS[i - 1]);
    return 100 * (REACHED[i - 1] + share * (REACHED[i] - REACHED[i - 1])) / LOOKS;
  }}

  return Object.freeze({{ chanceReached, averageMinuteMove, USUAL }});
}});
'''
open("chance_reached.py","w",encoding="utf-8",newline="\n").write(PY); open("chance_reached.js","w",encoding="utf-8",newline="\n").write(JS)
import datetime
with open("frozen.txt","w") as f:
    f.write("Frozen %s, before December was looked at.\n"%datetime.datetime.now().strftime("%d %b %Y %H:%M:%S"))
    for p in ("counts.csv","counts.json","chance_reached.py","chance_reached.js"): f.write(hashlib.sha256(open(p,"rb").read()).hexdigest()+"  "+p+"\n")
print(open("frozen.txt").read())

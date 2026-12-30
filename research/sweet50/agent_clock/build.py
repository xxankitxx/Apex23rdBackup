import re
D="D:/ApexOptions/research/sweet50/agent_clock/"
def blocks(f,stop=None):
    t=open(D+f,encoding="utf8").read()
    if stop: t=t.split(stop)[0]
    out={}
    for m in re.finditer(r'(?ms)^@add\("([^"]+)".*?(?=^@add|^# ----|^MECHS|^near=|\Z)',t): out[m[1]]=m[0].rstrip()+"\n"
    return out
B=blocks("mech.py"); B.update(blocks("b2.py")); B.update(blocks("b4.py"))
drop={"three shifts","rest that shrinks","weekday roster learned","one day pair, next day Leader","lunch box break","whole room's bad hours","follow the gap early","hours that have paid the pair","days from expiry","spacing after a close"}
first=[k for k in blocks("mech.py") if k not in drop]
more=["Leader's quarter-hour","steady book mid-morning","first hour picks the roster","Leader against the gap","same hour yesterday","new high or low by the clock","noon exam","closing specialist","no repeat in a hurry","morning's better side","panel shrinks with the day","panel grows with the day","opening premium melt"]
head=open(D+"mech.py",encoding="utf8").read().split("# ---- shifts")[0].replace('L, T = "apex_edge", "spot_orb45", "c20_9y", "t28_tt8" ','L, T = "apex_edge", "spot_orb45", "c20_9y", "t28_tt8" ').replace("M = []",'PB = "spot_pb45"\nM = []')
combo='''# ---- eight combinations of the best single ideas above
near = lambda s: s.facts["expiry"] or s.facts["eve"]
base = lambda s: [A] if near(s) else PAIR                              # Pullback alone on expiry day and its eve
quarter_ = lambda s: 15 <= s.min < 30
mid_ = lambda s: 75 <= s.min < 105
def melting(s, q=.06): v = s.straddle; return len(v) > 31 and v[-1] < v[-31] * (1 - q)
def moving(s, q=60, a=150):
    if s.min < a: return True
    v = s.spot; return len(v) - max(int(np.nanargmax(v)), int(np.nanargmin(v))) <= q
CAL = "The Leader alone 09:30-09:45; otherwise Pullback alone on expiry day and its eve and the live pair on other days"
@add("calendar panel", CAL + ".")
def c1(): return lambda s: pick(s, [L] if quarter_(s) else base(s))
@add("calendar panel, silent in a melt", CAL + "; nothing is bought when the at-the-money straddle has lost more than 6 % in 30 minutes.")
def c2(): return lambda s: None if melting(s) else pick(s, [L] if quarter_(s) else base(s))
@add("calendar panel with steady mid-morning", CAL + "; from 10:30 to 11:00 the steady book (t28_tt8) takes over, sold at +10 %.")
def c3(): return lambda s: pick(s, [L] if quarter_(s) else [(T, "sell +10")] if mid_(s) else base(s))
@add("full timetable", CAL + "; from 10:30 to 11:00 the steady book (t28_tt8) takes over, sold at +10 %; nothing is bought when the at-the-money straddle has lost more than 6 % in 30 minutes.")
def c4(): return lambda s: None if melting(s) else pick(s, [L] if quarter_(s) else [(T, "sell +10")] if mid_(s) else base(s))
@add("full timetable, sell at +15", CAL + "; from 10:30 to 11:00 the steady book (t28_tt8) takes over, sold at +10 %; every other trade is sold at +15 % or by its book's own exit; nothing is bought when the at-the-money straddle has lost more than 6 % in 30 minutes.")
def c5(e="sell +15", q=.06): return lambda s: None if melting(s, q) else pick(s, [L] if quarter_(s) else [(T, "sell +10")] if mid_(s) else base(s), e)
@add("calendar panel, moving market only", CAL + "; after 11:45 a trade also needs the index to have made a new high or low of the day in the last 60 minutes.")
def c6(): return lambda s: pick(s, [L] if quarter_(s) else base(s)) if moving(s) else None
@add("calendar panel, noon exam", CAL + "; nothing is bought when the straddle has lost more than 6 % in 30 minutes, and from 11:45 nothing more is bought on a day that is in profit.")
def c7(): return lambda s: None if melting(s) or (s.min >= 150 and s.pnl > 0) else pick(s, [L] if quarter_(s) else base(s))
@add("Leader's quarter-hour and gap fighter", "The Leader alone 09:30-09:45; otherwise the live pair, joined until 14:00 by the Leader for trades against the opening gap only.")
def c8(): return lambda s: pick(s, [L]) if quarter_(s) else pick(s, PAIR) or (pick(s, [L], ok=lambda x: gap(s) * sgn(x) < 0) if s.min < 285 else None)
MECHS = M
'''
print(len(first),len(more)); open(D+"new.py","w",encoding="utf8").write(head+"".join(B[k] for k in first+more)+combo)

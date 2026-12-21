"""17 Dec 2026 (owner: "Build it"): the honest report. Each recorded day is traded with the rules that were best on the
days BEFORE it, never with rules chosen with that day in view.

  py -3.13 research/walkforward17dec/wf.py            choosers A and B (about 3 minutes)
  py -3.13 research/walkforward17dec/wf.py greedy     chooser C as well (longer)

Read-only on data/. The account's walk is the study's (research/best15dec, as research/summit16dec/parity.py uses it),
the rules are the engine's own (apex/engine/summit.refuse), so a rule set here decides as the live account does.

What is chosen each morning, from earlier days only: which of the account's 14 entry rules, the volatility rule and
the 14:00 exit are switched on. Three ways of choosing:
  A  a rule is on when the account with that ONE rule beat the account with no rule, on the days before
  B  a rule is on when the full account beat the full account WITHOUT that rule, on the days before
  C  greedy: start with no rule, keep adding the rule that helps most on the days before, stop when none helps
"Beat" = more money, all-in, each day from Rs 1,00,000 (the day results multiplied together).
The first BURN days have too little before them: they are traded with no rule and are NOT counted in the comparison.

STILL TOO KIND, and said in the report: the rules' own wording and numbers (15.0, 60 minutes, the top tenth ...) were
written with all these days in view. Only the on/off choice is walked forward here. Fills are the study's, not live.
"""
import json, os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = r"D:\ApexOptions"
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "research", "best15dec"))
import akit as AK, rebuild3 as R3
import summit as RS
from apex.engine import summit as SM
BK = AK.BK; DAYS = list(RS.DAYS); RDIR = os.path.join(ROOT, "research", "summit16dec", "ranges")
SM._grid = lambda day: AK.tape(day)
ENTRY = tuple(SM.SUMMIT_RULES); EXITS = ("late_take",); ALL = ENTRY + EXITS
BURN = 10; START = RS.START; LOT = RS.LOT
CACHE_F = os.path.join(HERE, "cache.json")
try: CACHE = json.load(open(CACHE_F))
except (OSError, ValueError): CACHE = {}


def _key(cfg): return ",".join(r for r in ALL if r in cfg)


def run(cfg):
    """{day: [trades]} for the account with exactly the rules in cfg. One run covers every day (days do not touch)."""
    k = _key(cfg)
    if k not in CACHE:
        rules = tuple(r for r in ENTRY if r in cfg)

        def rule(day, trig, m, t, closed, ctx):
            return SM.refuse(m["book"], t["rr"], t["strike"], trig, closed, SM.OfflineEnv(day, t, ctx["all"], folder_=RDIR), rules, {})
        by, _ = BK.run(AK.SPEC, rule, days=DAYS, xform=R3.late_take() if "late_take" in cfg else None)
        CACHE[k] = {d: [{"t_in": float(t["t_in"]), "t_out": float(t["t_out"]), "book": RS.src(t), "rr": t["rr"], "strike": float(t["strike"]),
                         "entry": float(t["entry"]), "exit": float(t["exit"]), "reason": t.get("reason")} for t in by.get(d) or []] for d in DAYS}
        tmp = CACHE_F + ".tmp"; json.dump(CACHE, open(tmp, "w")); os.replace(tmp, CACHE_F)
    return CACHE[k]


def day_mult(trades):
    """the day's money multiple, all-in from Rs 1,00,000 in whole lots (as the study's walk)."""
    pot = START
    for t in trades:
        lots = int(pot // (t["entry"] * LOT))
        if t["entry"] > 0 and lots >= 1: pot += lots * LOT * (t["exit"] - t["entry"])
    return pot / START


MULT = {}
def mult(cfg, d):
    k = _key(cfg)
    if k not in MULT: MULT[k] = {x: day_mult(v) for x, v in run(cfg).items()}
    return MULT[k][d]


def before(cfg, i):
    m = 1.0
    for d in DAYS[:i]: m *= mult(cfg, d)
    return m


def pick_A(i): none = before((), i); return tuple(r for r in ALL if before((r,), i) > none)
def pick_B(i): full = before(ALL, i); return tuple(r for r in ALL if full > before(tuple(x for x in ALL if x != r), i))
def pick_C(i):
    cfg, best = (), before((), i)
    while True:
        cand = [(before(cfg + (r,), i), r) for r in ALL if r not in cfg]
        if not cand: break
        m, r = max(cand)
        if m <= best: break
        cfg, best = cfg + (r,), m
    return tuple(r for r in ALL if r in cfg)


def walk(by_day, days):
    """owner's way: the money carried, all-in. Also each day from Rs 1,00,000."""
    pot = START; rows = []; n = l = 0
    for d in days:
        p0 = pot; dn = dl = 0
        for t in by_day[d]:
            lots = int(pot // (t["entry"] * LOT))
            if t["entry"] <= 0 or lots < 1: continue
            pnl = lots * LOT * (t["exit"] - t["entry"]); pot += pnl; dn += 1; dl += pnl <= 0
        n += dn; l += dl
        rows.append({"day": d, "trades": dn, "lost": dl, "carry_pct": round(100 * (pot / p0 - 1), 2), "fresh_pct": round(100 * (day_mult(by_day[d]) - 1), 2), "money": round(pot)})
    return {"end": round(pot), "trades": n, "lost": l, "won": n - l, "up": sum(r["fresh_pct"] > 0 for r in rows), "down": sum(r["fresh_pct"] < 0 for r in rows),
            "flat": sum(r["fresh_pct"] == 0 for r in rows), "sum_fresh_pct": round(sum(r["fresh_pct"] for r in rows), 1),
            "worst": min(rows, key=lambda r: r["fresh_pct"]), "best": max(rows, key=lambda r: r["fresh_pct"]), "days": rows}


if __name__ == "__main__":
    t0 = time.time(); greedy = "greedy" in sys.argv[1:]; days = DAYS[BURN:]
    print(f"{len(DAYS)} recorded days {DAYS[0]} to {DAYS[-1]}; counted: the {len(days)} from {days[0]} (the first {BURN} only feed the choice)", flush=True)
    OUT = {"days": days, "burn": BURN, "accounts": {}, "chosen": {}}
    fixed = {"hindsight: full account (conductor_summit)": ALL, "hindsight: conductor_alpha rules": tuple(SM.ALPHA_RULES), "no rule at all (five books)": ()}
    for nm, cfg in fixed.items():
        by = run(cfg); OUT["accounts"][nm] = walk(by, days); print(nm, {k: v for k, v in OUT["accounts"][nm].items() if k != "days"}, round(time.time() - t0), "s", flush=True)
    _D = BK.C.load(); OUT["accounts"]["c20_9y alone"] = walk({d: [{"entry": float(t["entry"]), "exit": float(t["exit"])} for t in _D[d]["books"].get("c20_9y", [])] for d in DAYS}, days)
    print("c20_9y alone", {k: v for k, v in OUT["accounts"]["c20_9y alone"].items() if k != "days"}, flush=True)
    for nm, pick in (("A: rules that helped alone, earlier days", pick_A), ("B: rules the full account missed, earlier days", pick_B)) + ((("C: greedy, earlier days", pick_C),) if greedy else ()):
        ch = {DAYS[i]: pick(i) for i in range(BURN, len(DAYS))}
        by = {d: run(ch[d])[d] for d in days}
        OUT["accounts"][nm] = walk(by, days); OUT["chosen"][nm] = {d: list(c) for d, c in ch.items()}
        print(nm, {k: v for k, v in OUT["accounts"][nm].items() if k != "days"}, "| distinct rule sets:", len(set(ch.values())), round(time.time() - t0), "s", flush=True)
    json.dump(OUT, open(os.path.join(HERE, "wf_greedy.json" if greedy else "wf.json"), "w"), indent=1)
    print("configs run:", len(CACHE), "| done", round(time.time() - t0), "s")

"""The late-entry shadow (conductor_pl), applied to the tree given as argv[1]. Every replacement must match exactly once."""
import sys,os
R=sys.argv[1]
def ed(rel,*pairs):
    p=os.path.join(R,rel); b=open(p,'rb').read(); crlf=b'\r\n' in b; s=b.decode('utf-8').replace('\r\n','\n')
    for a,c in pairs:
        assert s.count(a)==1,(rel,s.count(a),a[:70]); s=s.replace(a,c)
    if rel.endswith('.py'): compile(s,rel,'exec')
    out[p]=(s.replace('\n','\r\n') if crlf else s).encode('utf-8')
out={}
ed('apex/config.py',
 ("PAIR_FLOOR_PCT = 3.0            # ... the account sells when its bid is back at this much over the entry or less\n",
  "PAIR_FLOOR_PCT = 3.0            # ... the account sells when its bid is back at this much over the entry or less\nPAIR_LATE_PCT = 0.5             # conductor_pl: no Opening-range trade once Nifty is this far (%) from its open in the trade's direction\n"),
 ("#   conductor_pp  the pair with Opening-range trades managed on Pullback's premium plan (+20 % / -10 % / 30 minutes)\n",
  "#   conductor_pp  the pair with Opening-range trades managed on Pullback's premium plan (+20 % / -10 % / 30 minutes)\n"
  "#   conductor_pl  the pair without late Opening-range trades (24 Dec, owner: \"Build the shadow\"; docs/189: two earlier\n"
  "#                 years, 61 such trades of 538, 42 lost, -3.9 % a trade against +1.2 % for the rest)\n"),
 ('for _account in ("pf", "p4", "pp"):','for _account in ("pf", "p4", "pp", "pl"):'),
 ('PAIR_SHADOWS = ("conductor_y23", "conductor_pf", "conductor_p4", "conductor_pp")','PAIR_SHADOWS = ("conductor_y23", "conductor_pf", "conductor_p4", "conductor_pp", "conductor_pl")'),
 ('"conductor_pp": "Pair, Opening range on +20 % target",\n','"conductor_pp": "Pair, Opening range on +20 % target",\n               "conductor_pl": "Pair, no late Opening range",\n'))
ed('apex/engine/conductor.py',
 ('#   "pp"   conductor_pp: the pair, Opening-range trades managed on Pullback\'s premium plan\n',
  '#   "pp"   conductor_pp: the pair, Opening-range trades managed on Pullback\'s premium plan\n#   "pl"   conductor_pl: the pair, no Opening-range trade once Nifty is config.PAIR_LATE_PCT % from its open that way\n'),
 ('                 "pp": tuple(config.PAIR_BOOKS)}\n','                 "pp": tuple(config.PAIR_BOOKS), "pl": tuple(config.PAIR_BOOKS)}\n'),
 ('      "pp"  manages an Opening-range trade itself on Pullback\'s premium numbers (target, stop, hold clock).\n',
  '      "pp"  manages an Opening-range trade itself on Pullback\'s premium numbers (target, stop, hold clock);\n'
  '      "pl"  leaves an Opening-range signal alone when Nifty is already config.PAIR_LATE_PCT % or more from its open in\n'
  '            the trade\'s direction (24 Dec, docs/189). With no reading of the open or of Nifty it takes the trade.\n'),
 ("            out.append(f\"PAIR plan: {PAIR_PLAN_SRC} trades are managed on {PAIR_PLAN_BOOK}'s premium target, stop and hold clock\")\n",
  "            out.append(f\"PAIR plan: {PAIR_PLAN_SRC} trades are managed on {PAIR_PLAN_BOOK}'s premium target, stop and hold clock\")\n"
  '        elif self.policy == "pl":\n            out.append(f"PAIR late: no {PAIR_LATE_SRC} trade once Nifty is {config.PAIR_LATE_PCT:g} % or more from its open that way")\n'),
 ('            return pair_rest(m.get("book"), cb.trades)\n        return None\n',
  '            return pair_rest(m.get("book"), cb.trades)\n        if self.policy == "pl":\n            return pair_late(m.get("book"), pe.get("key"), index_move(ctx))\n        return None\n'),
 ('            p["source_instance"] = p["src"]\n            self._log(ctx, "management", book=p["src"], key=p["key"], plan=p["exit_plan"], instance=p["src"],\n                      policy=self.policy)\n        return p\n',
  '            p["source_instance"] = p["src"]\n            if self.policy == "pl":                     # evidence: how far Nifty had moved, or None when not readable\n                p["index_move_pct"] = index_move(ctx)\n            self._log(ctx, "management", book=p["src"], key=p["key"], plan=p["exit_plan"], instance=p["src"],\n                      policy=self.policy, **({"index_move_pct": p["index_move_pct"]} if self.policy == "pl" else {}))\n        return p\n'),
 ('def pair_rest(book, trades):\n',
  'def index_move(ctx):\n    """Nifty\'s move from today\'s open in %, or None when it cannot be read. The open is the exchange\'s own, sent with every\n    index packet, so a late start or a restart does not change it."""\n'
  '    try:\n        i = (ctx.get("_eng") or {}).get("spot_id")\n        sp = ctx.get("spot")\n        if i is None or sp is None:\n            return None\n'
  '        op, sp = float(ctx["_m"].snap["open"][i]), float(sp)\n    except (TypeError, ValueError, KeyError, IndexError, AttributeError):\n        return None\n'
  '    if not (math.isfinite(op) and math.isfinite(sp) and op > 0 and sp > 0):\n        return None\n    return round(100.0 * (sp / op - 1.0), 3)\n\n\n'
  'def pair_late(book, key, move):\n    """conductor_pl\'s one rule: None, or why an Opening-range signal is left alone. move = index_move()."""\n'
  '    side = str(key or "").rsplit("|", 1)[-1]\n    if book != PAIR_LATE_SRC or move is None or side not in ("CE", "PE"):\n        return None\n    way = move if side == "CE" else -move\n'
  '    if way >= config.PAIR_LATE_PCT:\n        return f"late: Nifty is already {way:.2f} % from its open in this direction (limit {config.PAIR_LATE_PCT:g} %)"\n    return None\n\n\n'
  'def pair_rest(book, trades):\n'),
 ('PAIR_NAMES = {"apex_edge"','PAIR_LATE_SRC = "spot_orb45"                                  # "pl": the only book its rule reads\nPAIR_NAMES = {"apex_edge"'))
ed('apex/engine/learning.py',('"conductor_y23", "conductor_pf", "conductor_p4", "conductor_pp")','"conductor_y23", "conductor_pf", "conductor_p4", "conductor_pp", "conductor_pl")'))
ed('apex/engine/summit_readiness.py',('    "conductor_pp": ("pair", "pp"),\n','    "conductor_pp": ("pair", "pp"),\n    "conductor_pl": ("pair", "pl"),\n'))
ed('apex/conductor/scorecard.py',('"conductor_pf", "conductor_p4", "conductor_pp")\nLABELS','"conductor_pf", "conductor_p4", "conductor_pp", "conductor_pl")\nLABELS'),
 ('"conductor_pp": "Pair, Opening range on +20 % target"}','"conductor_pp": "Pair, Opening range on +20 % target",\n          "conductor_pl": "Pair, no late Opening range"}'))
for p,b in out.items(): open(p,'wb').write(b)
print('patched',len(out))
# INSTALL (after the live session has stopped, never before): py -3.13 -B patch.py D:/ApexOptions, then copy the five files in tests/ over
# tests/, then patch the comment in offline_admit ("those two accounts" -> three, pl included), run the pair tests, the full suite,
# research/summit16dec/parity.py (ALL MATCH), the live preflight and graphify update. The tested copy is D:/ApexStage.
# ALSO INSTALL static/*.js (4 files) over apex/static/ and tests/dashboard_169.cjs, peer171.cjs over tests/: the score panels blinked from 12:50
# because the laptop clock ran 1.9 s slow after the power cut, the delay read -1.3 s, and the page hid the scores below -1 s. Limit now -5 s,
# and the health row says when the clock is slow. First check that apex/static has not changed since 24 Dec 14:05 (diff against D:/ApexStage).

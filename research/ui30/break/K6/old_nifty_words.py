"""K6: Nifty's index price is 30 s old and the option has fallen through the 10 % stop. What does the page say, and what
does the book do, on 24 December and from 28 December (config.LIVE_FIXES_FROM)? No engine; the book's own check_exit and the
page's own sentence, on the test file's own made-up position."""
import os, sys, copy
os.environ["APEX_DATA"] = r"C:/Users/Ankit Madhogaria/AppData/Local/Temp/claude/s/656832260553/scratchpad/k6/tmpdata"; os.environ["APEX_PORT"] = "9466"
sys.path[:0] = [r"D:/ApexOptions", r"D:/ApexOptions/tests"]
from datetime import datetime
from apex import config
from apex.engine import paper, decision_commentary as D
import test_faults_25dec as T
T0 = T.T0
for name in ("apex_edge", "spot_orb45"):
    print(name, {k: config.VARIANTS[name].get(k) for k in ("spot_trail", "prem_tgt", "prem_stop", "prem_hard_stop", "lock_arm", "lock_pct", "lvl_book")})
    for day in ("2026-12-24", "2026-12-28", "2026-12-30"):
        for px in (88.0, 121.0):
            b = T._held(name); b.day = day; b.pos["expiry"] = "2027-01-05"
            src = b.pos; sold = None
            for dt in (0.0, 0.5, 1.0):
                c = T._ctx(T0 + 4000 + dt, px, 30.0) if T._ctx.__code__.co_argcount >= 3 else None
                sold = paper.check_exit(b, c)
                if sold: break
            words = D._pair_holding({"hold": {"ret_pct": px - 100.0}}, dict(src, src=name, lots=1), dict(T._ctx(T0 + 4000, px, 30.0), now_dt=datetime.fromisoformat(day + "T10:21:40")), T0 + 4000)
            o = {"hold": {"ret_pct": px - 100.0}}; D._pair_holding(o, dict(src, src=name, lots=1), dict(T._ctx(T0 + 4000, px, 30.0), now_dt=datetime.fromisoformat(day + "T10:21:40")), T0 + 4000)
            print(f"  {day} option {px - 100:+.0f} %, Nifty 30 s old: BOOK {'SELLS: ' + str(sold['reason']) if sold else 'does not sell'} | PAGE: {o['headline']} {words[1] if len(words) > 1 else ''}")

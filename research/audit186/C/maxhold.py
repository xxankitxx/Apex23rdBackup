import sys, datetime
sys.path.insert(0, "D:/ApexOptions")
from unittest.mock import patch
from apex import config
from apex.engine import paper, summit
from apex.engine.summit_policy import ManagedSummit
DAY = "2026-12-23"
order = list(dict.fromkeys((*config.VARIANTS, "summit_turn")))
lead = ManagedSummit(DAY, order, "conductor", "entry_plan_pressure", log_dir="")
cb = paper.Book("conductor", config.VARIANTS.get("conductor", {}), DAY)
t0 = datetime.datetime(2026, 12, 23, 10, 0, tzinfo=config.IST).timestamp()
def run(plan, held_s, hh, mm, expiry="2026-12-29", ltp=101.0):
    cb.pos = dict(src=summit.PULL, key="X", id=0, t_in=t0, entry=100., rr="CE", strike=25000., lots=5, qty=325, time_in="10:00:00",
                  expiry=expiry, plan_day=DAY, exit_plan=plan, pb=dict(ext_px=25050., origin=25000., rng=50.), dir=1,
                  fut_in=25050., best=25050., trail=False, spot_in=25050., stop_spot=25000.)
    q = dict(key="X", age=.1, bid=ltp, ask=ltp + .05, ltp=ltp, id=0, delta=.55)
    ctx = dict(now_s=t0 + held_s, now_dt=datetime.datetime(2026, 12, 23, hh, mm, tzinfo=config.IST), by_key={"X": q}, by_id={0: q}, spot=25051., fut=25054.,
               fut_age=.1, spot_age=.1, advisors={}, entry_fid=None, w0=expiry, blackout={}, domino={"z": 0.0})
    seen = {}
    def fake_close(book, c, px, reason, o): seen["reason"] = reason; return dict(src=book.pos["src"], key="X", exit=px, reason=reason, pnl_rs=0, ret_pct=0)
    with patch.object(paper, "close_trade", fake_close), patch.object(lead, "_record", lambda cb, ctx, t: ("exit", t)):
        try: lead._follow(cb, {}, ctx)
        except Exception as e: seen["error"] = f"{type(e).__name__}: {e}"
    return seen.get("reason") or seen.get("error") or "no exit"
print("premium plan, held 29 min 59 s, 10:29 ->", run("premium", 1799, 10, 29))
print("premium plan, held 30 min, 10:30      ->", run("premium", 1800, 10, 30))
print("structure plan, held 30 min, 10:30    ->", run("structure", 1800, 10, 30, expiry=DAY))
print("structure plan, 15:00                 ->", run("structure", 5 * 3600, 15, 0, expiry=DAY))
print("premium plan, premium +0.5% above entry, lock?  ->", run("premium", 60, 10, 1, ltp=119.0), "(no lock/trail exit below +20%)")

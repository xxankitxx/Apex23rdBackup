import sys, datetime
sys.path.insert(0, "D:/ApexOptions")
from apex.engine import alignment
day = datetime.date(2026, 12, 23)
class B:
    def __init__(s, name, pos, ctl=None): s.name, s.pos, s.day, s.ctl = name, pos, day, ctl or {}
def pos(exp, k, rr, **kw):
    return dict(key=f"NIFTY|OPT|{exp}|{k}|{rr}", rr=rr, strike=k, expiry=exp, qty=65, t_in=100.0, **kw)
print("this week :", alignment._peer("spot_orb45", "spot_orb45", B("spot_orb45", pos("2026-12-24", 25050, "CE")), day, "CE"))
print("next week :", alignment._peer("spot_orb45", "spot_orb45", B("spot_orb45", pos("2026-12-31", 25050, "CE")), day, "CE"))
print("expired   :", alignment._peer("spot_orb45", "spot_orb45", B("spot_orb45", pos("2026-12-17", 25050, "CE")), day, "CE"))
print("pending exit on member:", alignment._peer("spot_orb45", "spot_orb45", B("spot_orb45", pos("2026-12-24", 25050, "PE", pending={"since": 101, "reason": "STOP"})), day, "CE"))
print("mark stale member (last only):", alignment._peer("spot_orb45", "spot_orb45", B("spot_orb45", pos("2026-12-24", 25050, "PE", stale_exit=True)), day, "CE"))
print("flat+pending entry:", alignment._peer("spot_orb45", "spot_orb45", B("spot_orb45", None, {"pending_entry": {"key": "x"}}), day, "CE"))
print("yesterday's book object:", (lambda b: (setattr(b, "day", datetime.date(2026,12,22)), alignment._peer("spot_orb45", "spot_orb45", b, day, "CE"))[1])(B("spot_orb45", None)))

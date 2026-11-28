"""props.py: the proposals of agent a08_losers as ONE re-runnable admit function for lab.account.

    import sys; sys.path.insert(0, r"D:\\ApexOptions\\data\\research\\16nov"); import lab
    sys.path.insert(0, r"D:\\ApexOptions\\data\\research\\16nov\\agents\\a08_losers"); import props
    res = lab.account(members=props.MEMBERS, admit=props.admit(p1=True, p2=True, p3=False, sl=False))
    lab.compare(res, lab.account())

  p1  normal days: st15_c20_9y leads the pool (the 15-minute stall exit owns the entries it shares with c20_9y)
  p2  expiry days: the account follows the leader's line only (c20_9s / 9v / 9x / 9t may not trade)
  p3  expiry days: the leader is tp_c20_9y (c20_9y with the +60 % take-profit) instead of c20_9y
  sl  normal days: side lock (the engine's shadow policy 'sidelock'): refuse side s when today's last 12 closed
      c20-family trades on s (at least 3) lost more often than they won
Everything is decided from the day type (photograph item dte == 0 on the option's expiry day), the book's name and
trades already CLOSED at the trigger second. Nothing from the future."""
import sys

sys.path.insert(0, r"D:\ApexOptions\data\research\16nov")
import lab

MEMBERS = ["tp_c20_9y", "st15_c20_9y"] + lab.LIVE_POOL
SIBLINGS = ("c20_9s", "c20_9v", "c20_9x", "c20_9t")


def _side(t):
    return str(t.get("key") or "").rsplit("|", 1)[-1]


def side_lock(trig, t, books, n_last=12, n_min=3):
    from apex.engine import conductor as cond
    sd = _side(t)
    rows = []
    for name in cond.SIDE_TAPE_BOOKS:
        for x in ((books.get(name) or {}).get("trades") or []):
            if x.get("t_out") is not None and float(x["t_out"]) <= trig and _side(x) == sd:
                rows.append((float(x["t_out"]), 1 if (x.get("pnl_rs") or 0) > 0 else 0))
    rows.sort()
    last = [w for _, w in rows[-n_last:]]
    if len(last) >= n_min and len(last) - sum(last) > sum(last):
        return f"side lock {sd}: {sum(last)} won, {len(last) - sum(last)} lost"
    return None


def admit(p1=True, p2=True, p3=False, sl=False):
    def f(trig, m, t, taken, books):
        exp = (t.get("weather_trig") or {}).get("dte") == 0
        b = m["book"]
        if exp:
            if b == "st15_c20_9y":
                return "the stall twin is c20_9y on an expiry day"
            if b == "tp_c20_9y" and not p3:
                return "take-profit twin not used"
            if b == "c20_9y" and p3:
                return "the take-profit twin leads"
            if p2 and b in SIBLINGS:
                return "expiry day: the leader's line only"
            return None
        if b == "tp_c20_9y":
            return "the take-profit twin is c20_9y on a normal day"
        if b == "st15_c20_9y" and not p1:
            return "stall twin not used"
        if sl:
            return side_lock(trig, t, books)
        return None
    return f

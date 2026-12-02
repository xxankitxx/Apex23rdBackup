"""The counted record behind the "which side now" card (2 Dec 2026): data/learning/side_now.json.

On every recorded session, every 5 minutes from 09:20 to 15:00, the four readings of apex/engine/sidenow.py are
taken (rows <= i only). Where they give a side, the option the leader's picker would choose is bought at the next
second's ask and sold by the leader's exit ladder (apex.fastlab). Counted by how many more readings point that way
than the other (2, 3, 4), apart for normal and expiry days. "any" is the yardstick: BOTH sides bought at every one of
the same sample times, whatever the readings say. "against" is the other side bought where the readings gave a side.

The samples overlap (a trade can still be open at the next sample), so they are not independent trades and this is
no account result. In-sample: the readings and their cut-offs were written before this was run, and nothing was
tuned on it.

    py -3.13 research/conductor/side_now.py [out]         prints the table, writes the file"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
from apex import fastlab as FL, fsutil                                     # noqa: E402
from apex.engine import sidenow as SN                                      # noqa: E402
from apex.engine.council import noise_brk as NB                            # noqa: E402

STEP, FIRST, LAST = 300, 300, 20700
OTHER = {"CE": "PE", "PE": "CE"}


def _cell():
    return {"n": 0, "won": 0, "sum": 0.0}


def _add(c, t):
    c["n"] += 1; c["won"] += int(t["ret"] > 0); c["sum"] += float(t["ret"])


def _buy(D, i, side):
    j = FL.pick(D, i, side)
    return FL.exit_ladder(D, i, side, j) if j is not None else None


def day_rows(d):
    D = FL.load_day(d)
    if D is None:
        return None
    band, _why = NB.band_for(d)
    memo, rows = {}, []
    black = D.get("black")
    for i in range(FIRST, LAST + 1, STEP):
        if black is not None and black[i]:
            continue
        r = SN.read(i, D["fwd"], band, memo)
        if r is None:
            continue
        both = {s: _buy(D, i, s) for s in ("CE", "PE")}
        rows.append((i, r["score"], r["side"], both))
    return bool(D["dte0"]), rows


def build(out=None, days=None):
    out = SN.PATH if out is None else out
    days = FL.days() if days is None else days
    rec = {"version": 1, "n_days": 0, "to": None, "step_s": STEP,
           "normal": {}, "expiry": {}, "halves": {}}
    used = []
    per = {}
    for d in days:
        try:
            got = day_rows(d)
        except Exception as e:
            print(d, "not read:", repr(e)); continue
        if not got:
            continue
        used.append(d); per[d] = got
    half = set(used[:len(used) // 2])
    for d in used:
        exp, rows = per[d]
        G = rec["expiry" if exp else "normal"]
        H = rec["halves"].setdefault("first" if d in half else "second", {})
        for i, score, side, both in rows:
            for t in both.values():
                if t:
                    _add(G.setdefault("any", _cell()), t); _add(H.setdefault("any", _cell()), t)
            if side is None:
                continue
            t = both[side]
            if t:
                k = str(min(abs(score), 4))
                _add(G.setdefault(k, _cell()), t); _add(G.setdefault("side", _cell()), t)
                _add(H.setdefault(k, _cell()), t); _add(H.setdefault("side", _cell()), t)
            t = both[OTHER[side]]
            if t:
                _add(G.setdefault("against", _cell()), t); _add(H.setdefault("against", _cell()), t)
    for G in (rec["normal"], rec["expiry"], *rec["halves"].values()):
        for c in G.values():
            c["sum"] = round(c["sum"], 2)
    rec["n_days"], rec["to"] = len(used), (used[-1] if used else None)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    tmp = out + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(rec, fh, indent=1)
    fsutil.replace(tmp, out)
    return rec


def show(rec):
    def line(name, c):
        return (f"  {name:28s} {c['n']:5d} buys, {100.0 * c['won'] / c['n']:3.0f} % won, average {c['sum'] / c['n']:+.2f} %"
                if c and c["n"] else f"  {name:28s}     0")
    lab = {"any": "either side, any time", "side": "the side the readings gave", "against": "the other side",
           "2": "2 more readings one way", "3": "3", "4": "all 4"}
    print(f"{rec['n_days']} recorded days to {rec['to']}, a sample every {rec['step_s'] // 60} minutes")
    for g in ("normal", "expiry"):
        print(f"{g} days")
        for k in ("any", "side", "against", "2", "3", "4"):
            print(line(lab[k], rec[g].get(k)))
    for h in ("first", "second"):
        print(f"{h} half of the days (normal and expiry together)")
        for k in ("any", "side", "against", "2", "3", "4"):
            print(line(lab[k], rec["halves"].get(h, {}).get(k)))


if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if not (len(x) == 10 and x[4] == "-" and x[7] == "-")]    # the nightly passes the day
    show(build(a[0] if a else None))

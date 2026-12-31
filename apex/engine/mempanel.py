"""The "Memory break" panel (30 Dec 2026): what the two memory-break paper books are watching, whether they are armed,
the last thing each said, today's trades and the record since the first session. Display only; no book reads it.

The engine builds the view on its own thread once a minute (plain dict reads); a worker writes the files:
apex/static/live/memory_break.json for the page, data/learning/memory_record.json for the record across days."""
import json
import os

from .. import config, fsutil

BOOKS = (("mem_brk", "First five minutes"), ("mem_day", "All day"))
RECORD = os.path.join(config.LEARN_DIR, "memory_record.json")


def _hhmm(i):
    s = 9 * 3600 + 15 * 60 + int(i)
    return f"{s // 3600:02d}:{s % 3600 // 60:02d}"


def _trades(book):
    out = []
    for t in book.trades or []:
        if t.get("exit") is None or t.get("adjustment"):
            continue
        out.append({"rr": t.get("rr"), "strike": t.get("strike"), "t": t.get("t_in"), "entry": t.get("entry"), "exit": t.get("exit"),
                    "ret": t.get("ret_pct"), "why": str(t.get("reason") or "")[:120]})
    return out


def _levels(name, s):
    """[(strike, rr, trigger price, top, where the fall came from)] still unused."""
    if name == "mem_brk":
        return [(k, rr, L["H"], L["H"], "yesterday") for (k, rr), L in (s.lv or {}).items()]
    from .council import mem_day as MD                                     # the book's own number, so the panel cannot drift from it
    return [(k, rr, MD.N["OVER"] * x["H"], x["H"], x["from"]) for (k, rr), L in s.lv.items() for x in L]


def view(day, expiry, D, i, books, adapters):
    out = []
    for name, label in BOOKS:
        b, ad = books.get(name), (adapters or {}).get(name)
        if b is None:
            continue
        s = getattr(ad, "strat", None)
        r = {"book": name, "label": label, "trades": _trades(b), "state": "waiting", "levels": 0, "near": [], "last": None}
        if b.pos:
            r["hold"] = {"rr": b.pos.get("rr"), "strike": b.pos.get("strike"), "entry": b.pos.get("entry"), "last": b.pos.get("last")}
        if s is not None and getattr(s, "_day", None) == day:
            lv = _levels(name, s)
            near = []
            for k, rr, trig, top, src in lv:
                j = D.col.get((k, rr))
                px = float(D.ltp[i, j]) if j is not None and i >= 0 else float("nan")
                if px == px and px > 0:
                    near.append((trig / px - 1.0, k, rr, px, trig, top, src))
            near.sort(key=lambda x: abs(x[0]))
            r["levels"] = len(lv)
            r["near"] = [{"strike": k, "rr": rr, "px": round(px, 2), "trigger": round(tr, 2), "top": round(tp, 2), "away": round(100 * g, 1), "from": src}
                         for g, k, rr, px, tr, tp, src in near[:3]]
            if s.log:
                n = s.log[-1]
                r["last"] = {"t": _hhmm(n[0]), "note": n[3]}
            finished = bool(getattr(s, "done", False)) if name == "mem_brk" else False
            r["state"] = "holding" if b.pos else "done" if finished or getattr(s, "traded_today", False) else "armed" if lv else "none"
            if not lv and getattr(s, "why", None):
                r["last"] = r["last"] or {"t": "", "note": s.why}
        elif b.pos:
            r["state"] = "holding"
        out.append(r)
    return {"day": day, "expiry": expiry, "ok": True, "t": _hhmm(i) if i >= 0 else "", "books": out}


def read_record(path=None):
    try:
        with open(RECORD if path is None else path, encoding="utf-8") as fh:
            d = json.load(fh)
        return d if isinstance(d, dict) and isinstance(d.get("days"), dict) else None
    except FileNotFoundError:
        return {"days": {}}
    except (OSError, ValueError):
        return None                                        # 31 Dec: locked or damaged is not "empty": it must not be written over


def record(v, path=None):
    """Put today's trades into the record (only when they changed) and add the totals to the view."""
    path = RECORD if path is None else path
    J = read_record(path)
    if J is None:
        return v                                           # no totals this minute; the next one reads again
    today = {r["book"]: r["trades"] for r in v["books"]}
    if J["days"].get(v["day"]) != today:
        J["days"][v["day"]] = today
        os.makedirs(os.path.dirname(path), exist_ok=True)
        tmp = f"{path}.tmp{os.getpid()}"
        with open(tmp, "w", encoding="utf-8") as fh:
            json.dump(J, fh)
        fsutil.replace(tmp, path)
    for r in v["books"]:
        days = [d for d, x in J["days"].items() if r["book"] in x]
        tr = [t for d in days for t in J["days"][d][r["book"]] if t.get("ret") is not None]
        r["record"] = {"since": min(days) if days else None, "sessions": len(days), "trades": len(tr),
                       "lost": sum(1 for t in tr if t["ret"] <= 0), "won": sum(1 for t in tr if t["ret"] > 0),
                       "avg": round(sum(t["ret"] for t in tr) / len(tr), 2) if tr else None}
    return v

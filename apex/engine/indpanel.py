"""6 Dec: the live side of the indicator panel and of the shadow-book panel.

The engine feeds one second of the future's quote into Panel.second() and calls Panel.tick() once a second. When a
minute finishes, the minute's bar is closed (cheap) and the whole table is handed to a WORKER PROCESS
(apex/engine/indworker.py, below-normal priority), which computes every indicator and setup and writes
apex/static/live/indicators.json for the dashboard. The engine never computes an indicator itself: its step time
does not change (9 and 13 Nov: lapses came from work done inside the engine's second).

Only the live engine (the default port) starts the worker and writes the files; a test, a drill or a replay on another
port does neither.
"""
import json
import math
from operator import attrgetter
import os
import pickle
import queue
import subprocess
import sys
import threading
import time

import numpy as np

from .. import config, fsutil
from . import avwap, indicators as IND, phases as PH, setups as SU
from .truefill import after_costs

DEFAULT_PORT = 8780
REC_PATH = os.path.join(config.LEARN_DIR, "indicators.json")
LIVE_DIR = os.path.join(config.STATIC_DIR, "live")
N_BREACH = 80


def live_name(stem, port=None):
    port = int(config.PORT if port is None else port)
    return f"{stem}.json" if port == DEFAULT_PORT else f"{stem}_{port}.json"


def hhmm(b):
    """clock time at which bar b closes."""
    m = 9 * 60 + 15 + int(b) + 1
    return f"{m // 60:02d}:{m % 60:02d}"


_rec = {"mt": None, "rec": None}


def load_record(path=None):
    path = path or REC_PATH
    try:
        mt = os.path.getmtime(path)
        if _rec["mt"] != (path, mt):
            with open(path, "r", encoding="utf-8") as f:
                _rec["rec"] = json.load(f)
            _rec["mt"] = (path, mt)
        return _rec["rec"]
    except (OSError, ValueError):
        return None


def _rec_of(rec, kind, iid, side):
    """the counted record of this reading turning this way: a short dict for the screen, or None."""
    if not rec or side not in (1, -1):
        return None
    nm = "bull" if side > 0 else "bear"
    s = ((rec.get(kind) or {}).get(iid) or {}).get(nm)
    b = (rec.get("base") or {}).get(nm) or {}
    if not s or not s.get("n"):
        return None
    return dict(n=s["n"], w10=s["w10"], l10=s["l10"], base=b.get("w10"), ev=s["ev10"], dip=s["dip"], h1=s.get("h1"), h2=s.get("h2"),
                holds=bool(s.get("holds")))


def build_view(C, d0, P, oisg, day, nb, rec=None):
    """everything the dashboard's indicator panel shows, from the raw columns. Runs in the worker (and in tests)."""
    T = IND.make_table(C, d0, P, oisg)
    if T.n - T.d0 != nb or not np.array_equal(C["tb"][d0:], np.arange(nb)):
        raise ValueError("Indicator timestamps disagree with completed minutes")
    R = IND.compute(T)
    E = SU.compute(T)
    rows = IND.panel_rows(T, R)
    out_rows = []
    for r in rows:
        m = IND.META[r["id"]]
        try:
            val = m["fmt"].format(r["v"]) if r["v"] is not None and math.isfinite(r["v"]) else None
        except (ValueError, TypeError):
            val = None
        out_rows.append(dict(id=r["id"], cat=m["cat"], name=m["name"], s=r["s"], val=val,
                             since=hhmm(r["since"]) if r["since"] is not None else None,
                             rec=_rec_of(rec, "ind", r["id"], r["s"])))
    M = np.array([R[i][0][d0:] for i in IND.IDS])
    bull, bear = (M > 0).sum(axis=0), (M < 0).sum(axis=0)
    side = (M == 0).sum(axis=0)
    cur = [r["s"] for r in out_rows]
    cats = []
    for cid, cname in IND.CATS:
        x = [r["s"] for r in out_rows if r["cat"] == cid]
        cats.append(dict(id=cid, name=cname, bull=sum(1 for v in x if v == 1), bear=sum(1 for v in x if v == -1),
                         side=sum(1 for v in x if v == 0), off=sum(1 for v in x if v is None)))
    br = []
    for k, iid in enumerate(IND.IDS):
        s = M[k]
        for b in np.flatnonzero((s[1:] != s[:-1]) & np.isfinite(s[1:]) & np.isfinite(s[:-1])) + 1:
            br.append((int(b), iid, int(s[b - 1]), int(s[b])))
    br.sort(key=lambda x: -x[0])
    breaches = [dict(t=hhmm(b), id=iid, name=IND.META[iid]["name"], cat=IND.META[iid]["cat"], frm=f, to=t,
                     rec=_rec_of(rec, "ind", iid, t)) for b, iid, f, t in br[:N_BREACH]]
    sv = []
    for sid in SU.IDS:
        e = E[sid][d0:]
        for b in np.flatnonzero(e != 0):
            sv.append((int(b), sid, int(e[b])))
    sv.sort(key=lambda x: -x[0])
    setups = [dict(t=hhmm(b), id=sid, name=SU.META[sid]["name"], what=SU.META[sid]["what"], side=sg,
                   rec=_rec_of(rec, "setup", sid, sg)) for b, sid, sg in sv[:60]]
    net = int(bull[-1] - bear[-1]) if len(bull) else 0
    crec = None
    for r in (rec or {}).get("count") or ():
        if r["lo"] < net <= r["hi"]:
            crec = dict(lo=r["lo"], hi=r["hi"], call=dict(n=r["call"].get("n"), w10=r["call"].get("w10")),
                        put=dict(n=r["put"].get("n"), w10=r["put"].get("w10")))
    try:
        phase = _phase_view(T, R, rec)
        status = "ready" if phase is not None else "insufficient_inputs"
    except Exception as exc:
        phase, status = None, "calculation_failed_" + type(exc).__name__
    return dict(ok=True, day=str(day), t=hhmm(nb - 1), nb=int(nb), made=time.time(), phase=phase, phase_status=status,
                count=dict(bull=sum(1 for v in cur if v == 1), bear=sum(1 for v in cur if v == -1),
                           side=sum(1 for v in cur if v == 0), off=sum(1 for v in cur if v is None), n=len(cur), net=net, rec=crec),
                cats=cats, hist=dict(bull=[int(x) for x in bull], bear=[int(x) for x in bear], side=[int(x) for x in side]),
                rows=out_rows, breaches=breaches, setups=setups, n_setups=len(sv),
                left_out=[dict(name=a, why=b) for a, b in IND.LEFT_OUT],
                record=(dict(days=rec.get("days"), first=rec.get("first"), last=rec.get("last"), rule=rec.get("rule"),
                             base=dict(bull=(rec.get("base") or {}).get("bull", {}).get("w10"), bear=(rec.get("base") or {}).get("bear", {}).get("w10")),
                             held=sum(1 for k in ("ind", "setup") for o in (rec.get(k) or {}).values() for n in ("bull", "bear") if (o.get(n) or {}).get("holds")),
                             tested=sum(1 for k in ("ind", "setup") for o in (rec.get(k) or {}).values() for n in ("bull", "bear") if (o.get(n) or {}).get("n")))
                        if rec else None))


def _cell(c):
    return dict(n=c.get("n"), w10=c.get("w10"), l10=c.get("l10"), h1=c.get("h1"), h2=c.get("h2")) if c and c.get("n") else None


def _phase_view(T, R, rec):
    """the phase the market stands in and the five scores (apex/engine/phases.py), each with its counted record."""
    P = PH.compute(T, R)
    d0 = T.d0
    ph, pdir = P["phase"][d0:], P["pdir"][d0:]
    if not len(ph) or ph[-1] != ph[-1]:
        return None
    code, sg = int(ph[-1]), int(pdir[-1]) if pdir[-1] == pdir[-1] else 0
    j = len(ph) - 1
    while j > 0 and ph[j - 1] == ph[-1] and pdir[j - 1] == pdir[-1]:
        j -= 1
    name = PH.PHASES[code]
    ps = ((rec or {}).get("phase_state") or {}).get(name) or {}
    base = (rec or {}).get("base") or {}
    out = dict(code=code, name=name, dir=sg, since=hhmm(j) if j > 0 else None, comp=int(P["comp"][-1]) if P["comp"][-1] == P["comp"][-1] else None,
               share=ps.get("share"), base=dict(bull=(base.get("bull") or {}).get("w10"), bear=(base.get("bear") or {}).get("w10")),
               rec=(dict(with_=_cell(ps.get("with")), against=_cell(ps.get("against"))) if code >= 2 else
                    dict(call=_cell(ps.get("call")), put=_cell(ps.get("put")))) if ps else None,
               trail=[dict(t=hhmm(b), name=PH.PHASES[int(ph[b])], dir=int(pdir[b]) if pdir[b] == pdir[b] else 0)
                      for b in range(len(ph) - 1, 0, -1) if ph[b] == ph[b] and (ph[b] != ph[b - 1] or pdir[b] != pdir[b - 1])][:8],
               scores=[], composite=None)
    sr = (rec or {}).get("scores") or {}
    for sid, nm, w in tuple(PH.SCORES) + (("composite", "All five, weighted", 1.0),):
        v = P[sid][-1]
        r = sr.get(sid) or {}
        cut = r.get("cut")
        side = None
        if v == v and cut is not None:
            side = "high_call" if v >= cut else ("low_put" if v <= -cut else None)
        row = dict(id=sid, name=nm, w=w, v=None if v != v else round(float(v), 0), cut=cut,
                   rec=dict(_cell(r.get(side)) or {}, side="call" if side == "high_call" else "put") if side and _cell(r.get(side)) else None,
                   hi=_cell(r.get("high_call")), lo=_cell(r.get("low_put")))
        if sid == "composite":
            out["composite"] = row
        else:
            out["scores"].append(row)
    return out


def write_json(path, obj):
    payload = json.dumps(obj, separators=(",", ":"), allow_nan=False, default=lambda o: None)
    return _write_payload(path, payload)


def _panel_scalar(value):
    if isinstance(value, (np.floating, np.integer)):
        return _clean(value.item())
    return None


def write_panel(path, view):
    """Panel workers share the engine's interpreter. Encode ordinary dicts and
    lists directly, falling back to the full cleanup for NaN or infinity.
    Keep the file write outside the retry so a failed write is never repeated."""
    try:
        payload = json.dumps(view, separators=(",", ":"), allow_nan=False, default=_panel_scalar)
    except ValueError:
        return write_json(path, _clean(view))
    return _write_payload(path, payload)


write_shadow = write_panel


def _write_payload(path, payload):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = f"{path}.{os.getpid()}.tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        f.write(payload)
    return fsutil.replace(tmp, path, budget_s=fsutil.SNAPSHOT_BUDGET_S, must=False)   # 13 Dec: never hold the engine's step 3 s on a locked file


def _clean(o):
    if isinstance(o, float):
        return o if math.isfinite(o) else None
    if isinstance(o, dict):
        return {k: _clean(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [_clean(v) for v in o]
    if isinstance(o, (np.floating, np.integer)):
        return _clean(o.item())
    return o


class Panel:
    def __init__(self, day, prior=None, spawn=None, out=None, paper_dir=None):
        self.day = str(day)
        self.t_open = avwap.t_open_of(day)
        self.book = IND.Book(day, prior if prior is not None else avwap.load_prior(day), capacity=avwap.NBAR)
        self.spawn = (int(config.PORT) == DEFAULT_PORT) if spawn is None else bool(spawn)
        self.live = self.spawn         # this run writes the dashboard's files (the live engine, or a replay with a screen)
        self.out = out or os.path.join(LIVE_DIR, live_name("indicators"))
        if self.spawn and out is None and int(config.PORT) != DEFAULT_PORT:
            for stem in ("indicators", "shadow_books", "premium_hold", "agree", "money_map", "trade_card", "side_watch", "memory_break"):          # an earlier run on this port: not this day's readings
                try:
                    os.remove(os.path.join(LIVE_DIR, live_name(stem)))
                except OSError:
                    pass
        self._b = None                 # the minute being filled
        self._proc = None
        self._q = queue.Queue(maxsize=2)
        self._thr = None
        self.sent = 0
        self.err = None
        self._li = -1
        # a restart inside the session: the minutes already recorded today (high, low, close, volume) come back
        # from the engine's own minute file, so the readings do not start cold
        try:
            r = avwap._read_day_file(os.path.join(paper_dir or config.PAPER_DIR, f"avwap_{self.day}.jsonl")) if self.live or paper_dir else None
            if r is not None:
                h, l, c, v = r[:4]
                for b in np.flatnonzero(np.isfinite(c)):
                    self.book.rows[b] = dict(h=float(h[b]), l=float(l[b]), c=float(c[b]), v=float(v[b]))
                    self.book.nb = max(self.book.nb, int(b) + 1)
        except Exception:
            pass

    def second(self, now_s, px, cv, bq, aq):
        i = int(float(now_s) - self.t_open)
        if 0 <= i <= self.book.capacity * 60:
            self.book.second(i, px, cv, bq, aq)

    def tick(self, now_s, L=None, vw=None):
        """once a second: closes the minute that has just finished. Returns the bar closed, or None."""
        i = int(float(now_s) - self.t_open)
        b = i // 60
        if i < 0 or b > self.book.capacity:
            return None
        if self._b is None:
            self._b = b
            return None
        if b == self._b:
            return None
        done, self._b = self._b, b
        if not (0 <= done < self.book.capacity):
            return None
        if L is not None and int(getattr(L, "i", done * 60 + 59)) >= done * 60:
            i1 = max(0, min(done * 60 + 59, int(getattr(L, "i", done * 60 + 59))))
            self.book.close(done, L, vw, i0=self._li if self._li >= 0 else -1, i1=i1)
            self._li = i1
        else:
            self.book.close(done, None, vw)
        if self.spawn:
            self._send(done + 1)
        return done

    # ---------------------------------------------------------------- the worker process
    def _send(self, nb):
        try:
            job = pickle.dumps((self.book.cols(nb), self.day, nb, self.out), protocol=pickle.HIGHEST_PROTOCOL)
        except Exception as e:
            self.err = repr(e)
            return
        if self._thr is None or not self._thr.is_alive():
            self._thr = threading.Thread(target=self._pump, name="indicator-panel", daemon=True)
            self._thr.start()
        try:
            self._q.put_nowait(job)
        except queue.Full:                    # the worker is behind: drop the older job, keep the newest
            try:
                self._q.get_nowait()
            except queue.Empty:
                pass
            try:
                self._q.put_nowait(job)
            except queue.Full:
                pass

    def _start(self):
        flags = getattr(subprocess, "BELOW_NORMAL_PRIORITY_CLASS", 0) | getattr(subprocess, "CREATE_NO_WINDOW", 0)
        root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        self._proc = subprocess.Popen([sys.executable, "-m", "apex.engine.indworker"], stdin=subprocess.PIPE,
                                      stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, cwd=root, creationflags=flags)

    def _pump(self):
        while True:
            job = self._q.get()
            if job is None:
                return
            try:
                if self._proc is None or self._proc.poll() is not None:
                    self._start()
                self._proc.stdin.write(len(job).to_bytes(8, "little"))
                self._proc.stdin.write(job)
                self._proc.stdin.flush()
                self.sent += 1
                self.err = None
            except Exception as e:            # the worker died: the next minute starts a new one
                self.err = repr(e)
                self._proc = None

    def stop(self):
        try:
            self._q.put_nowait(None)
        except queue.Full:
            pass
        p, self._proc = self._proc, None
        if p is not None:
            try:
                p.stdin.close()
            except Exception:
                pass

    def view_now(self, nb=None, rec=None):
        """the view computed here and now (tests, the preview server, the research tool): not for the engine's loop."""
        nb = self.book.nb if nb is None else nb
        C, d0, P, sg = self.book.cols(nb)
        return _clean(build_view(C, d0, P, sg, self.day, nb, load_record() if rec is None else rec))


# ------------------------------------------------------------------------------------------------- shadow books
def _rec_book(rec, name):
    a = (((rec or {}).get("books") or {}).get(name) or {}).get("all")
    if not a or not a.get("n"):
        return None
    return dict(n=int(a["n"]), won=int(a["won"]), sum=round(float(a.get("sum") or 0.0), 1))


_TRADE_TOKEN = attrgetter("_change_token")


def shadow_view(books, account, prob_rec, accounts=(), now_s=None, max_trades=12, cache=None):
    """every book but the account's own: what it holds, what it did today, and its counted record on live trades
    (data/learning/prob_record.json: all earlier live days). `books` = {name: PaperBook}. `cache` (a dict the caller
    keeps) holds a book's closed-trade rows until any revision, replacement or reordering.
    Plain unversioned dictionaries always rebuild."""
    rows = []
    for name, b in books.items():
        if name == account:
            continue
        tr = getattr(b, "trades", None) or ()
        pos, day = getattr(b, "pos", None), getattr(b, "day", None)
        if not tr and not pos:
            continue
        hit = cache.get(name) if cache is not None else None
        version = None
        if cache is not None:
            try:
                version = (max_trades, tuple(map(_TRADE_TOKEN, tr)))
            except AttributeError:
                pass
        if version is None or hit is None or hit[0] != version:
            pts = [float(t.get("pnl_pts") or 0.0) for t in tr]
            net = [after_costs(t, day) if day else None for t in tr]      # 24 Dec: at the offer and the bid, charges off
            priced = [x for x in net if x is not None]
            base = dict(net=round(sum(priced), 1) if priced else None, net_n=len(priced), net_lost=sum(1 for x in priced if x <= 0),
                        name=name, kind=None, n=len(tr), won=sum(1 for x in pts if x > 0),
                        lost=sum(1 for x in pts if x <= 0), pts=round(sum(pts), 1),
                        pct=round(sum(float(t.get("ret_pct") or 0.0) for t in tr), 1), rec=None,
                        last=(tr[-1].get("time_out") if tr else None),
                        trades=[dict(i=t.get("time_in"), o=t.get("time_out"), k=t.get("strike"), rr=t.get("rr"), e=t.get("entry"),
                                     x=t.get("exit"), p=round(float(t.get("pnl_pts") or 0.0), 1), r=round(float(t.get("ret_pct") or 0.0), 1),
                                     why=t.get("reason"), src=t.get("src"), a=None if a is None else round(a, 1))
                                for t, a in list(zip(tr, net))[-max_trades:]][::-1])
            hit = (version, base)
            if cache is not None:
                cache[name] = hit
        r = dict(hit[1], kind="account" if name in accounts else "book", rec=_rec_book(prob_rec, name), open=None)
        if pos:
            last = pos.get("last")
            e = pos.get("entry")
            r["open"] = dict(i=pos.get("time_in"), k=pos.get("strike"), rr=pos.get("rr"), e=e, last=last,
                             p=round(float(last) - float(e), 1) if (last is not None and e) else None,
                             r=round(100.0 * (float(last) / float(e) - 1.0), 1) if (last is not None and e) else None,
                             src=pos.get("src"))
        rows.append(r)
    rows.sort(key=lambda r: (0 if r["open"] else 1, -(r["pct"] if r["net"] is None else r["net"])))
    full = [r["net_n"] == r["n"] for r in rows]                # 24 Dec: after costs wherever every trade could be priced
    lost = sum(r["net_lost"] if k else r["lost"] for r, k in zip(rows, full))
    day_ = [r["net"] if k and r["n"] else r["pct"] for r, k in zip(rows, full)]
    n_all = sum(r["n"] for r in rows)
    tot = dict(books=len(rows), open=sum(1 for r in rows if r["open"]), trades=n_all, won=n_all - lost, lost=lost,
               up=sum(1 for x in day_ if x > 0), down=sum(1 for x in day_ if x < 0))
    return dict(ok=True, made=time.time() if now_s is None else now_s, total=tot, rows=rows,
                rec_to=((prob_rec or {}).get("days") or [None])[-1], rec_days=len((prob_rec or {}).get("days") or ()))

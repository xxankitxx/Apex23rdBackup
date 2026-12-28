"""Builds one scenario tape for the test server from RECORDED data. Offline, run once per window.

    py -3.13 -B research/ui30/rig/build_tape.py NAME DAY FROM TO     (e.g. orb_win 2026-12-24 09:40 10:28)

Reads (never writes): data/ticks/<day>.jsonl.gz, data/paper/<day>.json, data/paper/forecasts_<day>.jsonl,
data/learning. Its own private table and its own temporary APEX_DATA. NOT an engine replay: Engine.step and
Engine.run_books are never called (both are replaced by a function that raises). The recorded packets are decoded by
the feed's own decoder; the engine's display calculators and Engine.publish() turn them into publications;
every position, trade and capital figure is copied from the recorded paper day, so no book ever decides anything here.
"""
import gzip
import json
import math
import os
import shutil
import sys
import tempfile
import time
import types
from datetime import datetime

NAME, DAY, T0, T1 = sys.argv[1:5]
HZ = 1
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
REAL = os.path.join(ROOT, "data")
TMP = tempfile.mkdtemp(prefix="a17rig_")
os.environ["APEX_DATA"] = TMP
os.environ["APEX_PORT"] = "8817"
sys.path.insert(0, ROOT)
for d in ("learning", "paper", "logs"):
    os.makedirs(os.path.join(TMP, d), exist_ok=True)
for f in os.listdir(os.path.join(REAL, "learning")):
    if f.endswith(".json"):
        shutil.copy2(os.path.join(REAL, "learning", f), os.path.join(TMP, "learning", f))

import numpy as np                                                          # noqa: E402

from apex import config, dashboard_anchors, engine_main as em, feed_core    # noqa: E402
from apex.engine import conductor as cm, paper                              # noqa: E402
from apex.table import StateBlob, Table                                     # noqa: E402

config.STATIC_DIR = os.path.join(TMP, "static")                             # no panel file of the project is touched
os.makedirs(os.path.join(config.STATIC_DIR, "live"), exist_ok=True)
from apex.engine import agree as agm, indpanel as ipm, moneymap as mmm, sidewatch as swm, track   # noqa: E402
from apex.engine import tradecard as tcm, winchance, summit_odds, learning                        # noqa: E402

ipm.LIVE_DIR = os.path.join(config.STATIC_DIR, "live")


def _never(*a, **k):
    raise RuntimeError("the rig never lets the engine step or trade")


em.Engine.step = em.Engine.run_books = _never

epoch = lambda hm: datetime.fromisoformat(f"{DAY}T{hm}:00").replace(tzinfo=config.IST).timestamp()   # noqa: E731
START, END = epoch(T0), epoch(T1)

tab = Table(create=True, name=f"a17_t_{os.getpid()}")
blob = StateBlob(create=True, name=f"a17_b_{os.getpid()}")
eng = em.Engine(tab, blob, "sim")
warned = {}


def safe(what, fn, default=None):
    try:
        return fn()
    except Exception as e:                                                  # noqa: BLE001
        k = f"{what}: {type(e).__name__}: {e}"
        warned[k] = warned.get(k, 0) + 1
        return default


# ---------------------------------------------------------------- the recorded paper day
with open(os.path.join(REAL, "paper", f"{DAY}.json"), encoding="utf-8") as fh:
    PAPER = json.load(fh)
EXIT_KEYS = ("exit exit_bid exit_ask time_out t_out hold_s reason pnl_pts pnl_rs ret_pct exit_quote_age fut_out fut_out_ltp "
             "capital_after phase_out fill_exit fill_out fees_rs net_rs unpriced fill_out_why depth_sell depth_net_estimate "
             "fee_estimate trade_age_out mid_out iv_out delta_out ret_pct_mid live_sell exit_fill_delay_s exit_trigger_px "
             "exit_trigger_t weather_hold lock_armed lock_armed_at lock_floor worst_pts best_spot best peak_t peak_pts "
             "best_prem sr_breaks last weather_trig edge_trig signal_trig").split()
RAW = {n: d for n, d in PAPER.items() if isinstance(d, dict) and "trades" in d}


def books():
    out = {}
    for n in config.VARIANTS:
        d = RAW.get(n)
        out[n] = paper.Book(n, (d or {}).get("p") or config.VARIANTS[n], DAY)
        out[n]._all = sorted((d or {}).get("trades") or [], key=lambda t: t["t_in"])
        out[n]._done = 0
    return out


def set_books(now):
    """Each book as its own recorded trades say it stood at this second."""
    for b in eng.books.values():
        held = None
        while b._done < len(b._all) and (b._all[b._done].get("t_out") or 9e12) <= now:
            t = b._all[b._done]
            b.trades.append(paper.ClosedTrade(t))
            b.capital = t.get("capital_after") or b.capital
            b._done += 1
        if b._done < len(b._all):
            t = b._all[b._done]
            trig = t.get("trigger_t") or t["t_in"]
            if t["t_in"] <= now:
                held = t
            elif trig <= now and b.name == cm.BOOK:
                b.ctl["owner"] = dict(key=t["key"], time=t.get("trigger_time") or t.get("time_in"), why=t.get("why"),
                                      book=t.get("src"), t=trig)
        if held is None:
            b.pos = None
            continue
        b.ctl.pop("owner", None)
        q = eng.ctx["by_key"].get(held["key"]) or {}
        if b.pos is None or b.pos.get("t_in") != held["t_in"]:
            b.pos = {k: v for k, v in held.items() if k not in EXIT_KEYS}
            b.pos.update(last=held["entry"], peak_pts=0.0, best_prem=held["entry"], worst_pts=0.0, sr_breaks=[],
                         best=held.get("fut_in"), best_spot=held.get("spot_in"))
        p = b.pos
        px = q.get("ltp") if q.get("age") is not None and q["age"] <= 5 else None
        if px:
            p["last"] = px
            top = min(max(p["best_prem"], px), max(held.get("best_prem") or px, held["entry"]))
            if top > p["best_prem"]:
                p["best_prem"], p["peak_pts"], p["peak_t"] = top, round(top - p["entry"], 2), now
            p["worst_pts"] = min(p["worst_pts"], round(px - p["entry"], 2))
        clock = eng.now_dt.strftime("%H:%M:%S")
        p["sr_breaks"] = [r for r in held.get("sr_breaks") or [] if r[0] <= clock]
        if held.get("lock_armed") and (held.get("lock_armed_at") or "99") <= clock:
            p.update(lock_armed=True, lock_armed_at=held["lock_armed_at"], lock_floor=round(p["best_prem"] * .9, 2))


# ---------------------------------------------------------------- recorded premium forecasts
FC = []
p_fc = os.path.join(REAL, "paper", f"forecasts_{DAY}.jsonl")
if os.path.exists(p_fc):
    with open(p_fc, encoding="utf-8") as fh:
        for line in fh:
            try:
                r = json.loads(line)
            except ValueError:
                continue
            if START - 60 <= r.get("issued_t", 0) <= END and isinstance(r.get("forecast"), dict):
                FC.append(r)
FC.sort(key=lambda r: r["issued_t"])


class Forecast:
    """The recorded forecasts of this day in the panel's own shape. up/down/ranges recorded, `ask` is the quote."""
    i, last = 0, {}

    def panel(self):
        now = eng.now_s
        while self.i < len(FC) and FC[self.i]["issued_t"] <= now:
            self.last[FC[self.i]["instrument"]] = FC[self.i]
            self.i += 1
        cb = eng.books[cm.BOOK]
        rows = []
        for ins, r in self.last.items():
            k, rr = ins.split("|")[-2:]
            held = bool(cb.pos and int(cb.pos["strike"]) == int(k) and cb.pos["rr"] == rr)
            if now - r["issued_t"] > 35:
                continue
            f, q = r["forecast"], eng.ctx["by_key"].get(f"NIFTY|OPT|{eng.w0}|{k}|{rr}") or {}
            up, dn = f["pT"]["300"], f["pA"]["300"]
            rg = f.get("range") or {}
            rows.append(dict(strike=float(k), side=rr, tag="held" if held else (r.get("extra") or {}).get("tag") or "exe",
                             ask=q.get("ask"), up=up, down=dn, flat=round(max(0, 1 - up - dn), 4), up60=f["pT"]["60"],
                             down60=f["pA"]["60"], edge=f.get("edge"), above_line=False, rng60=rg.get("60"), rng300=rg.get("300")))
        return dict(ok=True, ready=True, why=None if rows else "no forecast recorded in the last 35 s", model="recorded",
                    trained_through="2026-11-11", in_sample=False, horizon_s=300, short_s=60, barrier_pct=5.0, line_in=None,
                    line_out=None, expiry=eng.w0, rows=rows, missing=[], signals=0, last=None, ranges=True, t=now,
                    range_model="recorded", range_trained_through=None, evaluation=None, books={})


# ---------------------------------------------------------------- one display tick: calculators, no step, no books
VIX = [None]
last = dict(g=0., one=0., m=-1, b=-1, shadow=0.)
moneymap = tracker = agree = anchors = None
SIDE = {}


def begin(now):
    global tracker, agree, anchors
    eng.day = DAY
    eng.now_s, eng.now_dt = now, datetime.fromtimestamp(now, config.IST)
    eng.books = books()
    eng.champion = cm.BOOK
    eng.conductor = cm.live_conductor(DAY, list(eng.books))
    eng.shadow_conductors = {}
    for n, b in eng.books.items():
        if b.p.get("conductor") and b.p.get("shadow_policy") and n != cm.BOOK:
            c = safe("shadow " + n, lambda n=n, b=b: cm.comparison_conductor(DAY, list(eng.books), n, b.p))
            if c is not None:
                eng.shadow_conductors[n] = c
    eng.regime = em.Regime()
    eng.quant = safe("quant", em.QuantView) if getattr(em, "QuantView", None) else None
    eng.voice = em.Voice()
    eng.pred = Forecast()
    eng.guard.new_day()
    eng.gates = []
    eng.watch = em.StraddleWatch()
    from apex.engine import ideas as im
    config.PAPER_DIR = os.path.join(TMP, "paper")
    eng.ideas = safe("ideas", lambda: im.Board(DAY))
    eng.avwap = safe("avwap", lambda: em.avwap_mod.Live(DAY))
    eng.day_state = safe("day levels", lambda: em.DayState(DAY, em.load_prior(DAY)))
    from apex.engine.summit_policy import Peers
    eng.summit_peers = Peers()
    tracker = tcm.Tracker(DAY)
    agree = agm.Live(DAY, (agm.load(os.path.join(config.LEARN_DIR, "agree.json")) or {}).get("table"), cm.account_books(DAY))
    dashboard_anchors.time = types.SimpleNamespace(time=lambda: eng.now_s)
    anchors = dashboard_anchors.Anchors(DAY, paper=os.path.join(REAL, "paper"), persist=False)


def tick(now):
    global moneymap
    tab.set("now_ns", int(now * 1e9))
    eng.now_s, eng.now_dt = now, datetime.fromtimestamp(now, config.IST)
    em.MKT["dt"] = eng.now_dt
    snap = tab.snapshot()
    dt = now - eng.m.now if eng.m.now else .5
    eng.m.push(snap, now)
    eng.flow.update(eng.m, dt)
    spot, fut = eng.px(eng.spot_id), eng.px(eng.fut_id)
    safe("greeks", lambda: eng.compute_greeks(spot, fut))
    one = now - last["one"] >= 1
    if one:
        last["one"] = now
        eng.iv_hist.append((now, eng.atm_iv))
        eng.oi_hist.append((now, {it["id"]: float(snap["oi"][it["id"]]) for it in eng.items if it["kind"] in ("opt", "fut", "sfut")}))
        eng.fut_hist.append((now, float(fut)))
        if eng._spot_age(snap) is not None and eng._spot_age(snap) <= config.SPOT_STALE_S:
            safe("spot", lambda: eng._add_spot(now, float(spot)))
        safe("bars", lambda: eng.avwap.update(now, float(fut), float(snap["ttq"][eng.fut_id])))
        if eng.quant is not None:
            safe("quant step", lambda: eng.quant.step(eng, snap))
    safe("chain", lambda: eng.pressure.refresh(tab, spot))
    safe("gex", lambda: eng.update_gex(fut))
    fid = eng.fut_id
    fut_age = (now * 1e9 - int(snap["recv_ns"][fid])) / 1e9
    px = float(snap["ltp"][fid])
    eng._day_hi = float(snap["high"][fid]) or px
    eng._day_lo = float(snap["low"][fid]) or px
    eng.guard.update(now, 2, fut_age, True, px, step_gap=dt, feed_age_s=(now * 1e9 - int(snap["recv_ns"].max())) / 1e9)
    safe("domino", lambda: eng.domino.update(eng.m, now, learn_scales=not eng.guard.on))
    dm = eng.domino
    safe("regime", lambda: eng.regime.update(now, float(fut), float(snap["ttq"][fid]),
                                             snap["ltp"][dm.eq_ids].astype(float), dm.eq_w, live=not eng.guard.on, in_session=True))
    K_up, K_dn = safe("coherence", eng.coherence, (0., 0.))
    safe("straddle", lambda: eng.straddle.update(eng.m, snap, eng.key, eng.atm, eng.w0, now))
    safe("watch", lambda: eng.update_watch(snap, now, float(fut)))
    safe("bank", lambda: eng.bank.update(eng.m, eng.bn_id, now, dm.episode_view(now)))
    safe("force", lambda: eng.force.update(eng.m, eng.flow, fid, spot, eng.pressure,
                                           K_up if dm.state.get("dir", 1) > 0 else K_dn, now))
    rng = safe("range", eng._spot_range, (None, None))
    opts = eng.option_rows(snap)
    eng.ctx = ctx = dict(now_s=now, now_dt=eng.now_dt, fut=float(fut), spot=float(spot), fut_mid=eng._fut_mid(snap, fut),
                         domino=dm.state, episode=dm.episode_view(now), w0=eng.w0, options=opts, advisors={}, book_state=safe("book state", eng.book_state, {}), straddle_watch={}, K_up=K_up, K_dn=K_dn,
                         blackout=eng.guard.view(now), fut_age=fut_age, regime=eng.regime.view(), avwap=eng.avwap,
                         spot_hi=rng[0], spot_lo=rng[1], spot_age=eng._spot_age(snap), fut_ltp=px, step_gap=dt, day={},
                         by_id={o["id"]: o for o in opts}, by_key={o["key"]: o for o in opts}, edge={}, pb={"ok": False})
    ctx["summit_peers"] = safe("peers", lambda: eng.summit_peers.update(eng, snap, now), {})
    eng.advisors = safe("advise", lambda: eng.advise(ctx, dm.state.get("dir", 1)), {}) or {}
    set_books(now)
    if one:
        safe("ideas step", lambda: eng.ideas.step(eng, ctx, snap))
        safe("voice", lambda: eng.voice.view(eng, ctx))
    eng.engine_ok_s, eng.loop_ms = now, 60.
    eng.mode = "live"                                   # the publication of a live session, on the private table only
    try:
        got = []
        eng.blob = types.SimpleNamespace(write_state=lambda st, raw=None: got.append((st, raw)), last_state_oversize=False)
        eng._slow = None if one else getattr(eng, "_slow", None)
        eng.publish()
    finally:
        eng.mode = "sim"
    if not got:
        return None
    state = em.clean(got[0][0])
    for k, v in (got[0][1] or {}).items():
        state[k] = json.loads(v) if v else None
    return state, snap, one


# ---------------------------------------------------------------- side files, by the same modules the live engine uses
def side(now, snap, one, state):
    global moneymap
    out = {}
    clock = eng.now_dt.strftime("%H:%M:%S")
    if one:
        a = safe("anchors", lambda: anchors.sample(tab))
        w = json.load(open(os.path.join(ROOT, "apex", "static", "live", "nifty_breadth.json"), encoding="utf-8")) if "_w" not in SIDE else SIDE["_w"]
        SIDE["_w"] = w
        rows = {it["sym"]: it["id"] for it in eng.items if it["kind"] == "eq"}
        stocks, fresh, fw = [], 0, 0.
        for s in w["stocks"]:
            i = rows.get(s[0])
            t_, px = (float(snap["ltt"][i]), float(snap["ltp"][i])) if i is not None else (0, 0)
            ok = px > 0 and 0 <= now - t_ <= 60
            stocks.append([*s[:3], t_ if ok else None, px if ok else None])
            if ok and now - t_ <= 10:
                fresh, fw = fresh + 1, fw + s[1]
        out["nifty_breadth"] = dict(day=DAY, made=now, asof=w["asof"], verified=w["verified"], status="Streaming" if fresh >= 50 else "Partial cash coverage",
                                    stream="rig-1", resolved=50, stats=dict(accepted=1, stale=0, bad=0, duplicate=0, gaps=0), attempts=1,
                                    last_seen={}, av={}, cash_health={}, reader=dict(stage="wait", progress_age_s=.2, remaining_s=59, last_disconnect=None),
                                    receiving=50, fresh=fresh, fresh_weight=round(fw, 6), stocks=stocks, anchors=a,
                                    anchor_status="Ready" if a and a.get("marks") else "No current marks", write_failures=0, max_gap=1.,
                                    previous_cycle_ms={}, max_write_gap_s=1., previous_write_age_s=1., previous_write=now - 1, last_failure=None,
                                    sampler_errors=0, sampler_kept=0)
        v = safe("agree", lambda: agree.step(eng.books, eng.champion, now, clock))
        if v is not None:
            out["agree"] = ipm._clean(dict(v, made=now))
    m = int(now - epoch("09:15")) // 60 - 1
    if m != last["m"] and m >= 0:
        last["m"] = m

        def mm():
            global moneymap
            if moneymap is None:
                moneymap = mmm.Live(DAY, eng.w0)
            bk = {}
            for o in eng.ctx["options"]:
                if o["expiry"] == eng.w0 and o["bid"] and o["ask"]:
                    bk[(int(o["strike"]), o["rr"])] = (o["bid"], o["ask"])
            oi = {(int(o["strike"]), o["rr"]): float(snap["oi"][o["id"]]) for o in eng.ctx["options"] if o["expiry"] == eng.w0}
            moneymap.minute(m, float(eng.fwd), eng.pressure.oi, bk, float(eng.pressure.chain_age or 0), oi)
            view = moneymap.view()
            tracker.note(view)
            out["money_map"] = ipm._clean(view)
        safe("money map", mm)
    cb = eng.books[cm.BOOK]
    if cb.pos:
        if now - last.get("card", 0) >= 5 or last.get("cardkey") != cb.pos["t_in"]:
            last["card"], last["cardkey"] = now, cb.pos["t_in"]

            def card():
                p = cb.pos
                ch = (state.get("pos") or {}).get("win_chance")
                q = eng.ctx["by_key"].get(p["key"]) or {}
                gain = (ch or {}).get("gain_pct")
                if gain is None and q.get("bid"):
                    gain = 100 * (q["bid"] / p["entry"] - 1)
                from apex.engine.tradecard import leaders as tcl
                lead = safe("leaders", lambda: tcl.top_books(tcl.from_engine(eng, now, SIDE.setdefault("_lead", {})), {"side": p["rr"], "book": p["src"]}))
                tr = dict(side=p["rr"], strike=p["strike"], entry=p["entry"], book=p["src"], key=f"{p['key']}|{p['t_in']}", t_in=p["t_in"],
                          time_in=p["time_in"], name=p["key"])
                c = tcm.build(moneymap.view() if moneymap else None, tracker, tr, ch, gain, max(0, now - p["t_in"]),
                              int((p["t_in"] - epoch("09:15")) // 60) - 1, leaders=lead)
                c["made"] = now
                out["trade_card"] = ipm._clean(c)
            safe("trade card", card)
    elif last.get("cardkey") is not False:
        last["cardkey"] = False
        out["trade_card"] = dict(tcm.FLAT)
    if now - last["shadow"] >= 5:
        last["shadow"] = now

        def sh():
            v = ipm.shadow_view(eng.books, eng.champion, track.load(), accounts=learning.SHADOW_ACCOUNTS, cache=SIDE.setdefault("_sh", {}))
            v.update(t=clock, day=DAY, made=now)
            out["shadow_books"] = json.loads(json.dumps(ipm._clean(v)))
        safe("shadow", sh)
    return out


# ---------------------------------------------------------------- change-only lines (see server.mjs `patch`)
def diff(a, b):
    if type(a) is type(b):
        if a == b:
            return None
        if isinstance(b, dict):
            ch = {k: d for k in b for d in [diff(a[k], b[k]) if k in a else [0, b[k]]] if d is not None}
            return [1, ch, [k for k in a if k not in b]]
        if isinstance(b, list) and len(a) == len(b) and len(b) < 400:
            return [2, {i: d for i, (x, y) in enumerate(zip(a, b)) for d in [diff(x, y)] if d is not None}]
    elif a == b and not isinstance(a, bool) and not isinstance(b, bool):
        return None
    return [0, b]


LAST, STAT = {}, []
def main():
    began, out = time.time(), os.path.join(HERE, "tape", NAME + ".jsonl.gz")
    by_token, reg_items, due, prev, pf, n, done = None, None, START, None, {}, 0, False
    base = os.path.join(REAL, "ticks", DAY)
    parts = [p for p in (base + ".jsonl.gz", base + ".p2.jsonl.gz", base + ".p3.jsonl.gz") if os.path.exists(p)]
    lead = START - 90 if START > epoch("09:16") else START - 600             # quotes are filled in over the 90 s before
    trades = [dict(t) for t in RAW[cm.BOOK]["trades"] if t["t_in"] < END and t.get("t_out", 9e12) > START]
    with gzip.open(out, "wt", encoding="utf-8", compresslevel=6) as g:
        g.write(json.dumps(dict(v=1, name=NAME, day=DAY, start=START, end=END, hz=HZ, trades=[
            {k: t.get(k) for k in ("src", "key", "rr", "strike", "qty", "entry", "exit", "trigger_t", "t_in", "t_out", "reason", "why")} for t in trades])) + "\n")
        for part in parts:
            for line in gzip.open(part, "rt", encoding="utf-8"):
                kind = line[6]
                j = line.index('"t":') + 4
                rt = int(line[j:line.index(",", j)])
                t = rt / 1e9
                if t >= END:
                    done = True
                    break
                if kind == "p":
                    if t < lead or by_token is None:
                        continue
                    while t >= due:                                         # a tick before anything newer is applied
                        if eng.day is None:
                            begin(due)
                        r = tick(due)
                        if r:
                            state, snap, one = r
                            files = side(due, snap, one, state)
                            rec = {"t": due}
                            d = diff(prev, state) if prev is not None else [0, state]
                            rec["s"], prev = d, json.loads(json.dumps(state))
                            for k, v in files.items():
                                v = json.loads(json.dumps(v))
                                rec.setdefault("f", {})[k] = diff(pf[k], v) if k in pf else [0, v]
                                pf[k] = v
                            full = dict(t=due, s=state, f=files)
                            LAST.update(files)
                            tr = state.get("pos"); ep = state.get("episode")
                            STAT.append([int(due), state.get("spot"), (state.get("spot_range") or {}), bool(tr), ep and ep.get("age"), sum(1 for x in (state.get("advisors") or {}).values() if x), state.get("reason")])
                            if n % 10 == 0: g.write(json.dumps(dict(t=due, s=state, f=dict(LAST)), separators=(",", ":")) + "\n")
                            n += 1
                        due += 1 / HZ
                    feed_core.apply_packet(tab, by_token, json.loads(line)["d"], rt)
                elif line.startswith('{"k":"reg"'):
                    reg_items = json.loads(line)["d"]
                    with open(config.INSTRUMENTS_JSON, "w", encoding="utf-8") as fh:
                        json.dump(dict(version=int(tab.c("reg_version")) + 1, items=reg_items), fh)
                    tab.set("reg_version", int(tab.c("reg_version")) + 1)
                    tab.set("feed_state", 2)
                    by_token = feed_core.Registry.tokens_from_items(reg_items)
                    eng.load_registry()
                elif line.startswith('{"k":"chain"'):
                    with open(os.path.join(TMP, "chain_latest.json"), "w", encoding="utf-8") as fh:
                        json.dump(json.loads(line)["d"], fh)
                    tab.set("chain_ns", rt)
                    tab.set("chain_version", int(tab.c("chain_version")) + 1)
                elif line.startswith('{"k":"vix"'):
                    tab.set("vix", json.loads(line)["d"])
            if done:
                break
    with open(os.path.join(HERE, "tape", NAME + ".instruments.json"), "w", encoding="utf-8") as fh:
        json.dump({"version": 1, "items": [{k: it.get(k) for k in ("id", "key", "kind", "sym", "strike", "rr", "expiry", "week", "group")} for it in reg_items]}, fh)
    json.dump(STAT, open(os.path.join(HERE, NAME + "_stat.json"), "w"))
    print(f"{NAME}: {n} publications, {os.path.getsize(out) / 1e6:.1f} MB, {time.time() - began:.0f} s")
    for k, c in sorted(warned.items(), key=lambda x: -x[1])[:40]:
        print(f"  left out {c}x {k[:200]}")


try:
    main()
finally:
    for x in (tab, blob):
        x.close()
        x.unlink()
    shutil.rmtree(TMP, ignore_errors=True)

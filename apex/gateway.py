"""
GATEWAY process — serves the dashboard and pushes ticks to the browser.

  /                 the dashboard (static files)
  /api/instruments  the instrument list (id -> contract)
  /api/state        the engine's latest state (JSON)
  /ws/ticks         Latest quotes. The dashboard requests a 4 ms poll period,
                    including processing and send time. Older fast clients
                    wait 4 ms after processing and other clients 20 ms. Sends
                    only rows whose seqlock counter changed, as compact arrays
                    [id, ltp, bid, ask, bqty, aqty, ttq, oi, age_ms]
                    plus an optional sampling clock. An opted-in dashboard
                    can select one held row for stamped, five-level depth.
                    The table retains one value per instrument, not every print.
  /ws/state         the engine's state, pushed whenever it changes (~2 Hz plus fills); when it has
                    not changed for 1 s a small {"hb":1, engine_age_ms, feed_age_ms} frame
                    is sent instead, so the page can tell "quiet" from "frozen" (C-08)
The gateway never computes anything; a slow browser only slows itself.

Every state payload carries engine_age_ms / feed_age_ms: wall-clock age of the engine's and
the feed's heartbeat in the shared table (None until the first heartbeat).
Local hardening (C-73): only Host 127.0.0.1 / localhost; websocket Origin, when present, must
be this dashboard's own (http://127.0.0.1:PORT or http://localhost:PORT); at most
MAX_CONN concurrent connections per websocket endpoint.
"""
import asyncio
import json
import os
import re
import sys
import time
from datetime import datetime

import numpy as np
import uvicorn
from fastapi import FastAPI, Request, WebSocket, WebSocketDisconnect
from fastapi.responses import FileResponse, Response
from fastapi.staticfiles import StaticFiles
from starlette.middleware.trustedhost import TrustedHostMiddleware

from . import config
from .table import StateBlob, Table

app = FastAPI(title="ApexOptions")
app.add_middleware(TrustedHostMiddleware, allowed_hosts=["127.0.0.1", "localhost"])


@app.middleware("http")
async def no_cache(request, call_next):
    """index.html is served no-store, but /static/app.js and style.css were not: Chrome then keeps
    them for hours (heuristic freshness from Last-Modified), so a redesign shows up only after a hard
    refresh. The dashboard is local and tiny; never cache any of it."""
    resp = await call_next(request)
    resp.headers["Cache-Control"] = "no-store, max-age=0"
    return resp
T = None
B = None
LAST_STATE = b"{}"
LAST_OK = None             # engine_ok_s (WP-2) scraped from the latest blob, for hb frames
MAX_CONN = 16              # per websocket endpoint (supports multi-tab & fast reconnects)
CONN = {"ticks": 0, "state": 0}
HB_AFTER_S = 1.0           # /ws/state: heartbeat frame after this long without a new blob
_OK_RE = re.compile(rb'"engine_ok_s":(null|-?[0-9.eE+-]+)')
_LOGGED = {}               # key -> [last wall time logged, suppressed count]


def _log(key, msg):
    """Throttle repeated errors. Preserve each discrete observer lifecycle event."""
    now = time.time()
    ent = _LOGGED.setdefault(key, [0.0, 0])
    if now - ent[0] < 60 and key not in {"evidence", "evidence-stall", "evidence-exit", "evidence-retry", "evidence-stop"}:
        ent[1] += 1
        return
    extra = f" (+{ent[1]} more since the previous message)" if ent[1] else ""
    ent[0], ent[1] = now, 0
    line = f"{time.strftime('%Y-%m-%d %H:%M:%S')} gateway {key}: {msg}{extra}"
    try:
        print(line, file=sys.stderr, flush=True)
    except Exception:
        pass
    try:
        with open(os.path.join(config.LOG_DIR, "gateway.log"), "a", encoding="utf-8") as f:
            f.write(line + "\n")
    except Exception:
        pass


def attach():
    global T, B
    if T is None:
        T = Table()
        B = StateBlob()


def latest_state() -> bytes:
    global LAST_STATE
    global LAST_OK
    sequence, data = B.read()
    if data:
        LAST_STATE = data
        m = _OK_RE.search(data)
        LAST_OK = None if not m or m.group(1) == b"null" else float(m.group(1))
        # Only a wake hint on an existing state read. Neither the tick socket
        # nor the engine is involved. A failed hint leaves periodic polling.
        recorder = globals().get("OBSERVER")
        if recorder is not None:
            try:
                recorder.notify_state(sequence)
            except Exception:
                pass
    return LAST_STATE


def ages() -> dict:
    """Heartbeat ages in ms (wall clock, same machine). None = never written."""
    now = time.time_ns()
    out = {"gateway_time_s": now / 1e9}
    for name, field in (("engine_age_ms", "engine_hb_ns"), ("feed_age_ms", "feed_hb_ns")):
        try:
            hb = int(T.c(field))
        except Exception:
            hb = 0
        out[name] = round((now - hb) / 1e6) if hb > 0 else None
    # 23 Dec: at start-up the engine publishes nothing without the feed's price list, so the page only ever saw
    # "ENGINE STALE" when the real cause was a refused broker login. Sent only while that is so.
    try:
        if int(T.c("feed_state")) == 8:
            out["login_refused"] = True
    except Exception:
        pass
    return out


def with_ages(data: bytes) -> bytes:
    """The blob with engine_age_ms / feed_age_ms appended (no re-parse of the big JSON)."""
    extra = json.dumps(ages(), separators=(",", ":")).encode()[1:-1]
    body = data.rstrip()
    if not body.endswith(b"}") or not body.startswith(b"{"):
        return data
    inner = body[1:-1].strip()
    return b"{" + inner + (b"," if inner else b"") + extra + b"}"


def hb_frame() -> str:
    d = {"hb": 1}
    d.update(ages())
    if LAST_OK is not None:
        d["engine_ok_s"] = LAST_OK
    return json.dumps(d, separators=(",", ":"))


def origin_ok(ws: WebSocket) -> bool:
    """No Origin (a non-browser client) is fine; a browser must be on this dashboard."""
    o = ws.headers.get("origin")
    if o is None:
        return True
    return o.rstrip("/").lower() in (f"http://127.0.0.1:{config.PORT}", f"http://localhost:{config.PORT}")


async def _until_closed(ws: WebSocket):
    """Drain client messages. A depth hint selects one row on this socket only."""
    options = getattr(ws, "query_params", {})
    held = options.get("held") == "1" and all(options.get(k) == "1" for k in ("clock", "fast", "cadence"))
    while True:
        m = await ws.receive()
        if m.get("type") == "websocket.disconnect":
            return
        if held:
            # Ignore unrelated messages. An invalid selection revokes the old
            # one. Never queue requests, send an extra frame or touch the feed.
            msg = m.get("text")
            if not isinstance(msg, str) or not msg.startswith("held:"):
                continue
            ws._held_depth = None
            if len(msg) > 32 or not msg.isascii():
                continue
            version, _, ident = msg[5:].partition(":")
            if not version.isdecimal() or not ident.isdecimal():  # includes the explicit -1 clear
                continue
            version, ident = int(version), int(ident)
            if ident < config.MAX_ROWS and version == int(T.c("reg_version")):
                ws._held_depth = (version, ident)


async def serve(ws: WebSocket, name: str, pump):
    """Origin check and connection cap before accept; then run pump(ws) until either it
    ends or the client goes away. Unexpected errors are logged (throttled), never raised."""
    if not origin_ok(ws):
        _log("origin", f"refused /ws/{name} from Origin {ws.headers.get('origin')!r}")
        await ws.close(code=1008)
        return
    if CONN[name] >= MAX_CONN:
        _log("cap", f"refused /ws/{name}: {MAX_CONN} connections already open")
        await ws.close(code=1013)
        return
    CONN[name] += 1
    try:
        attach()
        await ws.accept()
        tasks = set()
        try:
            for worker in (pump, _until_closed):
                coro = worker(ws)
                try:
                    tasks.add(asyncio.ensure_future(coro))
                except BaseException:
                    coro.close()
                    raise
            done, _ = await asyncio.wait(tasks, return_when=asyncio.FIRST_COMPLETED)
        finally:
            # Cancelling the request while it awaits asyncio.wait does not
            # cancel its children. Drain both before releasing this slot.
            for task in tasks:
                if not task.done():
                    task.cancel()
            if tasks:
                await asyncio.gather(*tasks, return_exceptions=True)
        for t in done:
            e = t.exception()
            if e is not None and not isinstance(e, (WebSocketDisconnect, RuntimeError)):
                _log(f"ws_{name}", f"{type(e).__name__}: {e}")
    except (WebSocketDisconnect, RuntimeError):
        pass
    except Exception as e:
        _log(f"ws_{name}", f"{type(e).__name__}: {e}")
    finally:
        CONN[name] -= 1


BUILD_SLOT = '<span id="buildStamp"'
try:                                   # read at start, so the label is the code this process loaded
    from . import buildstamp as _buildstamp
    _buildstamp.stamp()
except Exception:  # noqa: BLE001
    pass


def _index_html():
    """The page with the installed build written into it (docs/179 F-15). A fault leaves the page as it is."""
    with open(os.path.join(config.STATIC_DIR, "index.html"), "rb") as f:
        page = f.read()
    try:
        from . import buildstamp
        label = ("build " + buildstamp.stamp()["label"]).encode()
        at = page.find(BUILD_SLOT.encode())
        if at >= 0:
            start = page.index(b">", at) + 1
            end = page.index(b"</span>", start)
            page = page[:start] + label + page[end:]
    except Exception as e:  # noqa: BLE001
        _log("build_stamp", f"{type(e).__name__}: {e}")
    return page


@app.get("/")
def index():
    return Response(_index_html(), media_type="text/html; charset=utf-8", headers={"Cache-Control": "no-store"})


@app.get("/shadow-24")
def live_shadow_comparison():
    """Only serve the current day's separately written paper comparison."""
    from pathlib import Path
    directory = "shadow24" if config.PORT == 8780 else f"shadow24_{config.PORT}"
    root = Path(config.DATA_DIR) / directory
    switched_on = os.environ.get("APEX_SHADOW24", "").strip() == "1"   # same rule as the engine
    try:
        pointer = root / "current.txt"
        if (not switched_on or
                pointer.stat().st_mtime < float(os.environ.get("APEX_SHADOW24_AFTER", "0"))):
            raise ValueError("not this launch")
        current = pointer.read_text(encoding="ascii")
        if not re.fullmatch(config.now_ist().date().isoformat() + "/[0-9a-f]{32}", current):
            raise ValueError("not today's comparison")
        page = (root / current / "comparison.html").read_bytes()
        page = page.replace(b"<!-- live-refresh -->", b'<script src="/static/shadow24.js"></script>')
    except (OSError, ValueError):
        if switched_on:      # a report may still come: look again every 10 seconds
            page = ('<title>Shadow books</title><meta http-equiv="refresh" content="10">'
                    "<h2>Today's comparison is unavailable</h2>"
                    "<p>No report for this session yet.</p>")
        else:
            page = ("<title>Shadow books</title>"
                    "<h2>Today's comparison is unavailable</h2>"
                    "<p>The 24-book comparison is switched off for this session.</p>")
    return Response(page, media_type="text/html", headers={"Cache-Control": "no-store"})


_RECORD = {"key": None, "body": None}


def record_summary(folder=None):
    """The newest nightly scorecard, cut to the live account's three lines for the page. None when there is none.
    Read by the gateway only; cached until the file changes."""
    folder = folder or os.path.join(config.DATA_DIR, "conductor", "scorecards")
    try:
        names = sorted(n for n in os.listdir(folder) if re.fullmatch(r"scorecard_\d{4}-\d\d-\d\d\.json", n))
        if not names:
            return None
        path = os.path.join(folder, names[-1])
        meta = os.stat(path)
        key = (path, meta.st_mtime_ns, meta.st_size, meta.st_ino)
        if _RECORD["key"] == key:
            return _RECORD["body"]
        with open(path, encoding="utf-8") as f:
            card = json.load(f)
        rec = card.get("record") or {}
        live = lambda rows: next((r for r in rows or [] if r.get("account") == "conductor"), {})
        pick = lambda row, names: {k: row.get(k) for k in names}
        today = next((r for r in card.get("today") or [] if r.get("account", "conductor") == "conductor"), {})
        if (today.get("has_journal") is False or today.get("bad_lines") or today.get("still_open")
                or today.get("repeated") or card.get("live_reconciled") is False):
            today = {}
        body = {"day": card.get("day"), "basis": card.get("basis"), "interim": bool(card.get("interim")),
                "last": pick(today, ("trades", "lost", "won", "net_rs")),
                "record": dict(pick(live(rec.get("rows")), ("days", "losing_days", "winning_days", "trades", "lost", "won", "net_rs")),
                               since=rec.get("since")),
                "enough": pick(rec.get("enough_to_tell") or {}, ("trades", "days", "mean", "call"))}
        if body["interim"]:
            body.update(last={}, record={}, enough={})
            # A partial ledger has no comparable P&L. Retain the actual date of the last close.
            for old in reversed(names[-8:-1]):
                try:
                    with open(os.path.join(folder, old), encoding="utf-8") as f:
                        prior = json.load(f)
                    row = live(prior.get("today"))
                    if (prior.get("interim") or prior.get("live_reconciled") is False or
                            row.get("has_journal") is False or any(row.get(k) for k in ("bad_lines","repeated","still_open"))
                            or not isinstance(row.get("net_rs"), (float,int)) or old != f"scorecard_{prior['day']}.json"):
                        continue
                    body["previous"] = dict(day=prior["day"], net_rs=row["net_rs"])
                    break
                except (ValueError, KeyError, OSError, TypeError, AttributeError):
                    continue
        rnd = None if body["interim"] else card.get("round")
        if rnd:                                                    # the improvement loop, apex/conductor/rounds.py
            from . import book_names
            visible = rnd.get("over") and not (rnd.get("review_pending") or rnd.get("incomplete"))
            flagged = {x.get("account") for x in rnd.get("rows") or [] if x.get("guard_notes")}
            body["round"] = dict(pick(rnd, ("name", "done", "sessions", "over", "incomplete", "eligible_days", "review_pending")),
                                 passed=[book_names.short(a) for a in rnd.get("passed") or [] if a not in flagged] if visible else [],
                                 flagged=[book_names.short(a) for a in rnd.get("passed") or [] if a in flagged] if visible else [],
                                 confirmed=[book_names.short(a) for a in rnd.get("confirmed") or [] if a not in flagged] if visible else [],
                                 challengers=len(rnd.get("rows") or []))
        _RECORD.update(key=key, body=body)
        return body
    except (OSError, ValueError, AttributeError, TypeError):
        return None


def overnight_summary(path=None):
    """The overnight rule followed on paper (docs/248), cut to one line for the page. None when there is no record."""
    try:
        with open(path or os.path.join(config.LEARN_DIR, "overnight_credit.json"), encoding="utf-8") as f:
            d = json.load(f)
        t = d.get("open")
        return {**{k: d[k] for k in ("asof", "since", "trades", "lost", "won", "net_rs", "need", "verdict")},
                "open": None if not t else {"day": t["day"], "expiry": t["expiry"], "worth_rs": t["marks"][-1][2] if t.get("marks") else None}}
    except (OSError, ValueError, KeyError, IndexError, AttributeError, TypeError):
        return None


@app.get("/api/record")
def record():
    body = record_summary()
    if body is None:
        return Response(status_code=204, headers={"Cache-Control": "no-store"})
    body = dict(body, overnight=overnight_summary())
    return Response(json.dumps(body), media_type="application/json", headers={"Cache-Control": "no-store"})


@app.get("/api/evolution")
def evolution():
    """One bounded file on the request worker. No journal reads, analytics or engine calls."""
    headers = {"Cache-Control": "no-store"}
    path = os.path.join(config.DATA_DIR, "conductor", "evolution", "latest.json")
    try:
        with open(path, "rb") as stream:
            raw = stream.read(192 * 1024 + 1)
        if len(raw) > 192 * 1024:
            raise ValueError
        body = json.loads(raw)
        if not isinstance(body, dict) or body.get("schema") != 1 or not isinstance(body.get("round"), dict):
            raise ValueError
        return Response(raw, media_type="application/json", headers=headers)
    except FileNotFoundError:
        return Response(status_code=204, headers=headers)
    except (OSError, ValueError, RecursionError):
        return Response(status_code=503, headers=headers)


@app.get("/api/build")
def build():
    from . import buildstamp
    return buildstamp.stamp()


@app.get("/api/instruments")
def instruments():
    try:
        with open(config.INSTRUMENTS_JSON, encoding="utf-8") as f:
            d = json.load(f)
        return {"version": d["version"],
                "items": [{k: it.get(k) for k in ("id", "key", "kind", "sym", "strike", "rr", "expiry", "week", "group")}
                          for it in d["items"]]}
    except Exception:
        return {"version": 0, "items": []}


@app.get("/api/dayrange")
def dayrange(id: int = 0):
    """One stable feed row, stamped with its receive date and instrument list."""
    empty = {"open": None, "high": None, "low": None, "day": None, "version": None}
    if not 0 <= id < config.MAX_ROWS:
        return empty
    try:
        attach()
        version = int(T.c("reg_version"))
        row = T.rows[id]
        seq = int(row["seq"])
        if seq & 1:
            return empty
        r = row.copy()
        if seq != int(row["seq"]) or version != int(T.c("reg_version")) or r["recv_ns"] <= 0:
            return empty
        day = datetime.fromtimestamp(int(r["recv_ns"]) // 10**9, config.IST).date().isoformat()
        prices = {k: round(float(r[k]), 2) if np.isfinite(r[k]) and r[k] > 0 else None
                  for k in ("open", "high", "low")}
        return {**prices, "day": day, "version": version}
    except (OSError, ValueError, RuntimeError, OverflowError, IndexError):
        return empty


@app.get("/api/state")
def state():
    attach()
    return Response(with_ages(latest_state()), media_type="application/json",
                    headers={"Cache-Control": "no-store"})


@app.websocket("/ws/ticks")
async def ws_ticks(ws: WebSocket):
    await serve(ws, "ticks", _dashboard_ticks)


def _price_timer():
    # Older Windows changes the system-wide resolution. Only use the
    # per-process API behavior available from Windows 10 build 19041.
    if sys.platform != "win32" or sys.getwindowsversion().build < 19041:
        return None
    try:
        import ctypes
        timer = ctypes.WinDLL("winmm.dll", winmode=0x800)  # system32 only
        release = timer.timeEndPeriod
        if timer.timeBeginPeriod(1) == 0:
            return release
    except (AttributeError, OSError):
        pass
    return None


async def _dashboard_ticks(ws: WebSocket):
    # Entered only after origin and connection checks. Pair each successful
    # request with a release on disconnect, send failure or cancellation.
    options = getattr(ws, "query_params", {})
    release = _price_timer() if options.get("clock") == "1" and options.get("fast") == "1" else None
    try:
        await _ticks_pump(ws)
    finally:
        if release is not None:
            release(1)


def _held_depth(row, ident):
    """Use just the same verified private row as the nine-column quote.

    The broker updates quote and book clocks independently. A later depth
    event must not renew the top quote or vice versa. Never compact holes,
    sort a damaged ladder or round malformed quantities into executable size.
    """
    def levels(px, qty, ascending):
        sides = []
        ended = False
        for p, q in zip(px.tolist(), qty.tolist(), strict=True):
            if (p == 0 and q == 0) or (p != p and q != q):
                ended = True
                continue
            if (ended or not (0 < p < 1e9 and p == round(p, 2))
                    or not (0 < q <= 9007199254740991 and q.is_integer())
                    or sides and (p <= sides[-1][0] if ascending else p >= sides[-1][0])):
                return []
            sides.append([p, int(q)])
        return sides

    quote = int(row["recv_ns"])
    depth = int(row["depth_ns"])
    bids = levels(row["bpx"], row["bq"], False)
    asks = levels(row["apx"], row["aq"], True)
    if quote <= 0 or depth <= 0 or not bids or not asks or bids[0][0] > asks[0][0]:
        bids, asks = [], []
    return dict(id=ident, quote_s=quote / 1e9 if quote > 0 else None,
                depth_s=depth / 1e9 if depth > 0 else None, bids=bids, asks=asks)


async def _ticks_pump(ws: WebSocket):
    # Optional clock for the dashboard. Quote ages below are measured at
    # sampling, before encoding, socket queues and the browser's event loop.
    options = getattr(ws, "query_params", {})
    clocked = options.get("clock") == "1"
    fast = clocked and options.get("fast") == "1"
    cadence = fast and options.get("cadence") == "1"
    held = cadence and options.get("held") == "1"
    # Only an opted-in tab gets a quiet pulse. It carries no quotes and
    # cannot extend the age of an instrument, the engine or the feed.
    pulse = clocked and options.get("hb") == "1"
    quiet_since = None
    interval = 0.004 if fast else 0.02
    age_digits = 3 if cadence else 1
    sent = np.zeros(config.MAX_ROWS, dtype=np.uint64)
    last_g = -1
    registry = None
    last_hdr = 0.0
    while True:
        started = time.monotonic() if cadence else None
        g = int(T.c("gseq"))
        if g != last_g:
            last_g = g
            version = int(T.c("reg_version"))
            if registry != version:
                sent.fill(0)
                registry = version
            rows = T.rows
            seq = rows["seq"].copy()
            ch = np.nonzero((seq != sent) & ((seq & 1) == 0))[0]
            if ch.size:
                # The shared table is a flat ndarray of packed numeric rows.
                # take copies each selected row as a block, rather than copying
                # the structured fields one at a time. Keep both sequence reads.
                r = rows.take(ch) if type(rows) is np.ndarray else rows[ch]
                seq2 = rows["seq"][ch]                         # C-40: re-check after the copy
                good = seq2 == seq[ch]
                if not good.all():                             # torn: leave unsent, the writer's
                    ch, r = ch[good], r[good]                  # end() bumps gseq so we come back
                if version != int(T.c("reg_version")):
                    # The indices may now refer to different contracts. Retry
                    # a consistent table without acknowledging any of its rows.
                    last_g = -1
                elif ch.size:
                    sent[ch] = seq[ch]
                    # Read wall time first so a scheduling pause between the
                    # two clocks cannot give an older quote a newer timestamp.
                    sampled_s = time.time_ns() / 1e9 if clocked else None
                    now = T.now_ns()
                    age = (now - r["recv_ns"]) / 1e6
                    # Convert the already verified private columns once. Keep
                    # Python rounding, row order and the per-client sent sequence.
                    out = [[i, _n(px), _n(b), _n(a), _n(bq), _n(aq), _n(q), _n(oi), round(dt, age_digits)]
                           for i, px, b, a, bq, aq, q, oi, dt in zip(
                               ch.tolist(), r["ltp"].tolist(), r["bid"].tolist(), r["ask"].tolist(),
                               r["bqty"].tolist(), r["aqty"].tolist(), r["ttq"].tolist(),
                               r["oi"].tolist(), age.tolist(), strict=True)]
                    packet = {"r": out, "v": version}
                    if clocked:
                        packet["gateway_time_s"] = sampled_s
                    if held:
                        selected = getattr(ws, "_held_depth", None)
                        if selected is not None and selected[0] == version:
                            ident = selected[1]
                            # ch is sorted and still aligned with r after the
                            # seqlock mask. No second read of the live table.
                            index = ch.searchsorted(ident)
                            if index < ch.size and ch[index] == ident:
                                packet["held"] = _held_depth(r[index], ident)
                    await ws.send_text(json.dumps(packet, separators=(",", ":")))
                    quiet_since = None
        t = time.monotonic()
        if pulse:
            if quiet_since is None:
                quiet_since = t
            elif t - quiet_since >= 1.0:
                await ws.send_text(json.dumps({"hb": 1, "gateway_time_s": time.time_ns() / 1e9},
                                              separators=(",", ":")))
                t = quiet_since = time.monotonic()
        if t - last_hdr >= 1.0:
            last_hdr = t
            T.set("gateway_hb_ns", time.time_ns())
        # Charge the conversion and socket send to this poll, not the next.
        # No catch-up loop, extra subscription or spin even if a send stalls.
        delay = interval if started is None else max(0.001, interval - (t - started))
        await asyncio.sleep(delay)


@app.websocket("/ws/state")
async def ws_state(ws: WebSocket):
    await serve(ws, "state", _state_pump)


async def _state_pump(ws: WebSocket):
    last = None
    last_sent = time.monotonic()
    while True:
        data = latest_state()
        t = time.monotonic()
        if data is not last:
            last = data
            last_sent = t
            await ws.send_text(with_ages(data).decode())
        elif t - last_sent >= HB_AFTER_S:
            last_sent = t
            await ws.send_text(hb_frame())
        await asyncio.sleep(0.05)


def _n(x, _inf=float("inf")):
    x = float(x)
    # Quantities and most prices already have their wire precision. Require
    # an exact round trip for cents. Leave ties and non-finite values below.
    if x.is_integer():
        return x
    if -1e9 < x < 1e9:
        cents = x * 100
        if cents.is_integer() and cents / 100 == x:
            return x
    return round(x, 2) if -_inf < x < _inf else None


_LIVE_RE = re.compile(r"^(forecast_lab|indicators|shadow_books|premium_hold|agree|money_map|trade_card|side_watch|memory_break|nifty_breadth)(_\d+)?\.json$")
LAB_MEM = {}               # 13 Nov (R13 idea 3): name -> (bytes, wall time); the Forecast Lab posts here once a second
LAB_FRESH_S = 30.0
LAB_MAX_BYTES = 4_000_000


@app.post("/api/lab/{name}")
async def lab_put(name: str, request: Request):
    """The Lab hands its dashboard payload over in memory, so no reader ever holds a file the Lab is swapping.
    Host-checked like every route (127.0.0.1 / localhost only)."""
    if not _LIVE_RE.match(name) or name.startswith("nifty_breadth"):
        return Response(status_code=404)
    body = await request.body()
    if not body or len(body) > LAB_MAX_BYTES:
        return Response(status_code=413)
    LAB_MEM[name] = (body, time.time())
    return Response(status_code=204)


@app.get("/static/live/{name}")
def live_file(name: str):
    """13 Nov: the Forecast Lab rewrites its file every second. The static server sent the size first and then the
    file, so a swap between the two raised "Response content shorter than Content-Length" (09:09 on 13 Nov). The
    whole file is read first and sent as one body, so the size always matches."""
    if not _LIVE_RE.match(name):
        return Response(status_code=404)
    hit = LAB_MEM.get(name)
    if hit is not None and time.time() - hit[1] < LAB_FRESH_S:     # the fresh copy in memory: no disk, no lock
        return Response(hit[0], media_type="application/json", headers={"Cache-Control": "no-store"})
    data = None
    for _ in range(4):                                              # a swap in flight: try again 5 ms later
        try:
            with open(os.path.join(config.STATIC_DIR, "live", name), "rb") as f:
                data = f.read()
            break
        except FileNotFoundError:
            return Response(status_code=404)
        except OSError:
            time.sleep(0.005)
    if data is None:
        return Response(status_code=503)
    return Response(data, media_type="application/json", headers={"Cache-Control": "no-store"})


@app.get("/api/pin")
def pin_levels():
    """The pin risk levels for the live panel, worked out from this system's own feed (apex/pinrisk.py). Display only."""
    from . import pinrisk
    return Response(json.dumps(pinrisk.current(T), allow_nan=False), media_type="application/json", headers={"Cache-Control": "no-store"})


GATEWAY_BUILD = "171.1"
OBSERVER = None


@app.get("/api/evidence")
def evidence():
    """A prior worker's file never counts as a current observation."""
    observer = OBSERVER
    state = observer.status if observer is not None else "inactive"
    headers = {"Cache-Control": "no-store", "X-Apex-Build": GATEWAY_BUILD, "X-Apex-Observer": state}
    if state != "running":
        return Response(status_code=503, headers=headers)
    started = observer.started_ns
    tag = getattr(observer, "worker_tag", None)
    try:
        # On Windows the worker can be refused a rename while this handle
        # is open. Use the existing fstat and one bounded raw read. Avoid
        # allocating 1.5 MB per poll or building a response with the file open.
        windows = os.name == "nt"
        with (observer.directory() / "current.json").open("rb", buffering=0 if windows else -1) as f:
            meta = os.fstat(f.fileno())
            stale = meta.st_mtime_ns < started
            data = None
            if not stale:
                if not windows:
                    data = f.read(1_500_001)
                elif 0 < meta.st_size <= 1_500_000:
                    data = f.read(meta.st_size + 1)
        if stale:
            headers["X-Apex-Observer"] = "starting"
            return Response(status_code=503, headers=headers)
        if windows and data is not None and len(data) != meta.st_size:
            data = None  # short read or changed file, never serve a partial snapshot
        if not data or len(data) > 1_500_000 or observer.started_ns != started or observer.status != state:
            headers["X-Apex-Observer"] = "unavailable"
            return Response(status_code=503, headers=headers)
        if tag is not None:
            # The worker writes the generation last. A copied, truncated or
            # previous-session file can have a new mtime. Match both ends of
            # the atomic envelope without decoding the entire analysis here.
            prefix = f'{{"version":1,"build":"{GATEWAY_BUILD}","day":"{config.now_ist().date()}","at":'
            if not data.startswith(prefix.encode("ascii")) or not data.endswith(
                    f',"worker":"{tag}"}}'.encode("ascii")):
                headers["X-Apex-Observer"] = "starting"
                return Response(status_code=503, headers=headers)
        return Response(data, media_type="application/json", headers=headers)
    except FileNotFoundError:
        headers["X-Apex-Observer"] = "starting"
        return Response(status_code=404, headers=headers)
    except OSError:
        headers["X-Apex-Observer"] = "unavailable"
        return Response(status_code=503, headers=headers)


app.mount("/static", StaticFiles(directory=config.STATIC_DIR), name="static")


def main():
    attach()
    # ws="wsproto": the default "websockets" backend's legacy asyncio protocol has a known
    # race between its periodic keepalive ping and a client disconnect/close (browser refresh,
    # tab close, flaky network) — both try to drain the same transport at once and raise
    # AssertionError("waiter is None or waiter.cancelled()") inside websockets.legacy.protocol.
    # It doesn't crash the gateway (that one connection is just dropped) but floods the console
    # every time a client reconnects. wsproto is a sans-I/O implementation with no such race.
    # 13 Nov (R13 idea 9): uvicorn's own errors (a traceback like 13 Nov 09:09) also go to data/logs/gateway.log
    logcfg = {"version": 1, "disable_existing_loggers": False,
              "formatters": {"f": {"format": "%(asctime)s gateway %(levelname)s %(name)s: %(message)s"}},
              "handlers": {"console": {"class": "logging.StreamHandler", "formatter": "f"},
                           "file": {"class": "logging.FileHandler", "formatter": "f", "encoding": "utf-8",
                                    "filename": os.path.join(config.LOG_DIR, "gateway.log")}},
              "loggers": {"uvicorn.error": {"handlers": ["console", "file"], "level": "WARNING", "propagate": False},
                          "uvicorn": {"handlers": ["console", "file"], "level": "WARNING", "propagate": False}}}
    global OBSERVER
    _log("start", "Gateway started on configured local port")
    if os.environ.get("APEX_LAUNCH_MODE") == "live":
        try:
            from .evidence_recorder import Recorder
            OBSERVER = Recorder(_log)
            OBSERVER.start()
        except Exception as exc:
            _log("evidence", type(exc).__name__)
    from . import pinrisk
    pinrisk.keep(T)                     # 31 Dec: the levels are set on time with no page open
    try:
        uvicorn.run(app, host=config.HOST, port=config.PORT, log_level="warning",
                    ws="wsproto", ws_ping_interval=20, log_config=logcfg)
    finally:
        if OBSERVER is not None:
            OBSERVER.stop()
            OBSERVER = None
        _log("stop", "Gateway stopped")


if __name__ == "__main__":
    main()

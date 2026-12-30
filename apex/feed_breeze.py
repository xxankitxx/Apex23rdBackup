"""
FEED process — live ICICI Breeze data (paper trading; no orders are ever sent).

Runs as its own process so nothing that thinks shares its interpreter.
  * logs in with the day's session token (secrets/breeze[_<profile>].json)
  * resolves every contract to a stream token offline (SDK security master)
  * hooks the SDK's raw socket.io message handler so we receive the untouched
    packet array (numeric exchange time, no per-tick strftime/dict building)
  * writes each packet into the shared table and the recorder
  * polls VIX (60 s) and the Nifty weekly chain (90 s) on a REST budget
  * re-centres the option band as Nifty drifts, reconnects on silence

Run via:  python run_apex.py live   (the supervisor starts this module)
"""
import json
import math
import os
import sys

import numpy as np
import threading
import time
import traceback
from datetime import datetime

from . import breeze_sdk, config, fsutil, universe
from .feed_core import HotStats, Recorder, Registry, apply_packet, replace_retry
from .table import Table

LOG = None


def log(msg):
    line = f"{datetime.now(config.IST).strftime('%Y-%m-%d %H:%M:%S')} FEED {msg}"      # 10 Nov: dated
    print(line, flush=True)
    try:
        LOG.write(line + "\n"); LOG.flush()
    except Exception:
        pass


def credentials_mtime(profile: str = ""):
    """Modified time of the credentials file, or None. Only stats the file: never opens or prints it (13 Nov: the
    supervisor waits on this after a refused login instead of restarting the feed in a loop)."""
    name = f"breeze_{profile}.json" if profile else "breeze.json"
    try:
        return os.stat(os.path.join(config.SECRETS_DIR, name)).st_mtime
    except OSError:
        return None


def read_profile(path):
    """Read the saved profile without including file contents in errors."""
    try:
        with open(path, encoding="utf-8-sig") as stream:
            profile = json.load(stream)
        if not isinstance(profile, dict):
            raise ValueError
    except (OSError, ValueError):
        raise SystemExit(f"Cannot read {path}. Check access or restore a valid JSON object before retrying.") from None
    return profile


def load_credentials(profile: str = ""):
    name = f"breeze_{profile}.json" if profile else "breeze.json"
    path = os.path.join(config.SECRETS_DIR, name)
    if not os.path.exists(path):
        raise SystemExit(f"Missing {path}. Run:  python run_apex.py session"
                         + (f" --profile {profile}" if profile else ""))
    c = read_profile(path)
    for k in ("api_key", "api_secret", "session_token"):
        if not isinstance(c.get(k), str) or not c[k].strip():
            raise SystemExit(f"{path} lacks a valid '{k}'. Run: python run_apex.py session"
                             + (f" --profile {profile}" if profile else ""))
    return c


def install_trust():
    """Trust the Windows certificate store (with intermediate fetching) for every
    TLS connection — the cure for the 16 Oct 'Failed to connect to live stream'.
    No-op if truststore isn't installed."""
    try:
        import truststore
        truststore.inject_into_ssl()
        return "truststore (Windows store)"
    except Exception:
        return "python default (install 'truststore' for Windows-store trust)"


# ── the tick socket, done by hand ──────────────────────────────────────────
# BreezeConnect.ws_connect() swallows every failure into one sentence, "Failed to
# connect to live stream", waits only 3 s for the server's CONNECT reply, and
# registers its connect_error handler AFTER connecting (so the server's reason is
# never heard).  These helpers do the same handshake the SDK does — same URL, same
# User-Agent, same auth dict, websocket-only transport — but keep the real error.
STREAM_HEADERS = {"User-Agent": "python-socketio[client]/socket"}
WS_CONNECT_WAIT_S = 15.0       # the SDK's 3 s is too short on a slow link / busy auth backend


def stream_versions():
    """Versions of the three libraries that make the socket, for the preflight line."""
    from importlib.metadata import version
    out = []
    for dist in ("python-socketio", "python-engineio", "websocket-client"):
        try:
            out.append(f"{dist} {version(dist)}")
        except Exception:
            out.append(f"{dist} missing")
    return ", ".join(out)


def stream_url(path="/socket.io/?EIO=4&transport=websocket"):
    breeze_sdk.ready(log)
    from breeze_connect import config as bcfg
    base = bcfg.LIVE_STREAM_URL.rstrip("/")
    return base.replace("https://", "wss://", 1).replace("http://", "ws://", 1) + path


def stream_probe(timeout=10.0):
    """Raw Engine.IO handshake with the livestream host — the first thing the SDK's
    socket does — returning (ok, detail).  A failure here is the real cause behind
    'Failed to connect to live stream': a 400 (protocol mismatch), 401/403 (refused),
    an SSL verification error (trust store), a proxy refusing CONNECT, or a timeout."""
    import websocket
    url = stream_url()
    try:
        ws = websocket.create_connection(url, header=dict(STREAM_HEADERS), timeout=timeout)
    except Exception as e:
        return False, f"{type(e).__name__}: {str(e)[:160]}"
    try:
        ws.settimeout(timeout)
        first = ws.recv()
    except Exception as e:
        first = f"<no open packet: {type(e).__name__}: {str(e)[:80]}>"
    finally:
        try:
            ws.close()
        except Exception:
            pass
    s = first.decode(errors="replace") if isinstance(first, bytes) else str(first)
    if s.startswith("0{"):
        return True, "engine.io OPEN received" + (" (sid ok)" if '"sid"' in s else "")
    return False, f"unexpected first frame: {s[:120]}"


def stream_hint(detail):
    """One line of advice for a stream_probe / connect_stream failure text."""
    d = detail.lower()
    if "handshake status 400" in d:
        return "server rejected the Engine.IO handshake — protocol mismatch: pip install -U python-socketio python-engineio websocket-client"
    if "handshake status 401" in d or "handshake status 403" in d:
        return "server refused the socket (401/403) — blocked network, or the stream is closed right now"
    if "handshake status 5" in d:
        return "livestream server error (5xx) — ICICI side; retry later"
    if "certificate_verify_failed" in d or "sslcertverificationerror" in d or "sslerror" in d or "ssl:" in d:
        return "TLS trust: pip install truststore (uses the Windows certificate store)"
    if "proxy" in d:
        return "a proxy is in the way — websocket CONNECT through it is being refused"
    if "timed out" in d or "timeout" in d:
        return "no answer in time — firewall / VPN / ISP blocking websockets, or a very slow link"
    if "refused" in d or "10061" in d:
        return "port closed — connection refused by the host"
    if "getaddrinfo" in d or "name or service" in d or "nodename" in d:
        return "DNS failure for the livestream host"
    if "namespaces failed to connect" in d:
        return "the server answered but rejected the Socket.IO connect — usually the session token (regenerate it) or the stream is not open right now"
    if "unexpected connection error" in d:
        return "transport connected but the server never sent CONNECT within the wait — slow auth backend, or the stream is not serving right now"
    return ""


def connect_stream(breeze, wait_timeout=WS_CONNECT_WAIT_S):
    """Connect the SDK's tick socket ourselves and hand it back to the SDK
    (breeze.sio_rate_refresh_handler), so subscribe_feeds() keeps working.
    Raises RuntimeError with the real cause instead of the SDK's one-liner."""
    from breeze_connect import breeze_connect as bc, config as bcfg
    h = bc.SocketEventBreeze("/", breeze)
    reasons = []

    def _connect_error(data=None):          # registered BEFORE connecting — the SDK does it after
        h.authentication = False
        if data is not None:
            reasons.append(str(data)[:160])
    h.sio.on("connect_error", _connect_error)
    auth = {"user": breeze.user_id, "token": breeze.session_key}
    if not auth["user"] or not auth["token"]:
        raise RuntimeError("no user id / session key — generate_session() did not complete")
    try:
        h.sio.connect(bcfg.LIVE_STREAM_URL, headers=dict(STREAM_HEADERS), auth=auth,
                      transports="websocket", wait_timeout=wait_timeout)
    except Exception as e:
        breeze.sio_rate_refresh_handler = h
        drop_stream(breeze)
        why = f"{type(e).__name__}: {str(e)[:160]}"
        if reasons:
            why += f" — server said: {reasons[-1]}"
        raise RuntimeError(why) from None
    if not h.sio.connected:
        raise RuntimeError("handshake returned but the socket is not connected")
    h.authentication = True
    breeze.sio_rate_refresh_handler = h
    return h


def install_sync_dispatch():
    """D-106 (council m17/m20): python-engineio hands EVERY websocket message to a brand-new thread
    (engineio/client.py `_receive_packet` -> `_trigger_event('message', ..., run_async=True)`). At
    ~230 packets/s that is ~230 thread starts per second on Windows; on 19 Oct from 10:10 the feed
    ran 4-12 s behind the exchange in a 30-s saw-tooth and 2.3 % of packets arrived out of order.
    Our handler takes ~13 us, so dispatching messages in the read loop itself, in arrival order,
    removes the thread churn and the reordering. Returns True if installed (or already installed).
    7 Nov (review 4.1): a False is the 19 Oct lag coming back, so the caller logs it as a WARNING and publishes
    ctrl.feed_sync (1 in the read loop, -1 thread per message) for the engine and the dashboard."""
    try:
        import engineio
        from engineio import packet as eio_packet
    except Exception:
        return False
    cls = getattr(engineio, "Client", None)
    if cls is not None and getattr(cls, "_apex_sync", False):
        return True                                    # already installed (a reconnect)
    if cls is None or not hasattr(cls, "_receive_packet") or not hasattr(eio_packet, "MESSAGE"):
        return False
    orig = cls._receive_packet

    def _receive_packet(self, pkt):
        if getattr(pkt, "packet_type", None) == eio_packet.MESSAGE:
            return self._trigger_event("message", pkt.data, run_async=False)
        return orig(self, pkt)

    cls._receive_packet = _receive_packet
    # Engine.IO starts a dedicated read thread on each WebSocket connection.
    # Match the engine thread at loop entry, outside all packet callbacks.
    reader = getattr(cls, "_read_loop_websocket", None)
    if callable(reader) and os.name == "nt" and os.environ.get("APEX_LAUNCH_MODE") == "live":
        from .host_perf import live_dispatch

        def read_socket(self, *args, **kwargs):
            with live_dispatch("websocket", log):
                return reader(self, *args, **kwargs)

        cls._read_loop_websocket = read_socket
    elif os.name == "nt" and os.environ.get("APEX_LAUNCH_MODE") == "live":
        log("WARNING: websocket scheduling unchanged, read loop hook unavailable")
    cls._apex_sync = True
    log("engineio: messages dispatched in the read loop, in order (D-106)")
    return True


def drop_stream(breeze):
    """Tear the SDK's tick socket down for real (its ws_disconnect only EMITS an event)."""
    h = getattr(breeze, "sio_rate_refresh_handler", None)
    if h is not None:
        try:
            h.sio.reconnection = False
            h.sio.disconnect()
        except Exception:
            if getattr(getattr(h, "sio", None), "connected", False):
                return False
        # A refused disconnect must never orphan a socket that can still
        # call the packet handler. Retain it for the next bounded attempt.
        if getattr(getattr(h, "sio", None), "connected", False):
            return False
    breeze.sio_rate_refresh_handler = None
    return True


class RestLedger:
    """Counts every REST call per IST day, persisted, so restarts can't overspend."""

    def __init__(self, table):
        self.t = table
        self.path = os.path.join(config.DATA_DIR, "rest_ledger.json")
        self.day = config.now_ist().date().isoformat()
        self.n = 0
        self.chain = 0                          # 13 Dec: whole-chain calls today (their own allowance at the broker)
        self.minute = []
        try:
            d = json.load(open(self.path))
            if d.get("day") == self.day:
                self.n = int(d.get("n", 0))
                self.chain = int(d.get("chain", 0))
        except Exception:
            pass
        self.lock = threading.Lock()

    def take(self, cap=config.REST_DAY_DATA_CAP, chain=False) -> bool:
        with self.lock:
            now = time.time()
            self.minute = [t for t in self.minute if now - t < 60]
            if self.n >= cap or len(self.minute) >= 60:
                return False
            self.n += 1
            if chain:
                self.chain += 1
            self.minute.append(now)
            self.t.set("rest_today", self.n)
            try:                                # 13 Nov (R13 idea 10): atomic, never torn by a crash
                fsutil.write_text(self.path, json.dumps({"day": self.day, "n": self.n, "chain": self.chain}), budget_s=0.25, must=False)
            except Exception:
                pass
            return True


def chain_wait_s(sec_of_day, used, cap=None, base=None):
    """13 Dec: seconds to wait before the next whole-chain poll, or None when today's allowance is spent.
    sec_of_day = seconds since IST midnight; used = chain calls made today (two a poll: calls and puts)."""
    cap = config.CHAIN_DAY_CALLS if cap is None else cap
    base = config.CHAIN_POLL_S if base is None else base
    left = (cap - used) // 2
    if left <= 0:
        return None
    full = config.CHAIN_FULL_FROM[0] * 3600 + config.CHAIN_FULL_FROM[1] * 60
    end = config.CHAIN_UNTIL[0] * 3600 + config.CHAIN_UNTIL[1] * 60
    if sec_of_day < full:
        return min(config.CHAIN_PREOPEN_POLL_S, max(base, full - sec_of_day))
    if sec_of_day >= end:
        return base
    return max(base, (end - sec_of_day) / left)


def _subscription_ok(reply):
    """Reject explicit SDK failures. A message-only result is also supported.

    This is a local request result, never evidence of quote or depth arrival.
    """
    if not isinstance(reply, dict) or not reply or reply.get("Error") or reply.get("error"):
        return False
    if any(k in reply and (not reply[k] or str(reply[k]).strip().lower() in {"false", "0", "no"})
           for k in ("Success", "success")):
        return False
    # The installed SDK returns a message-only object on subscription.
    # A negative message must not consume a slot or advance feed state.
    message = str(reply.get("message") or reply.get("Message") or "").strip().lower()
    if any(term in message for term in ("not subscribed", "unsubscribed", "not connected",
                                         "failed", "rejected", "denied", "error", "exception")):
        return False
    if not message and not any(k in reply for k in ("Success", "success", "Status", "status")):
        return False
    status = str(reply.get("Status", reply.get("status", ""))).strip().lower()
    return not ((status.isdecimal() and int(status) >= 400)
                or status in {"failed", "failure", "error", "rejected"})


class BreezeFeed:
    def __init__(self, table: Table, profile: str = ""):
        self.t = table
        self.profile = profile
        self.reg = Registry()
        self.reg.version = int(table.c("reg_version"))      # a restart continues the sequence
        # 7 Nov (review 4.3): this zeroes the live table if the feed restarts mid-day. Safe because: the future's age
        # reads None, so the data guard turns ON; the registry version bump makes the engine reset its histories; and
        # D-095's volume-reset rule (VOLUME_RESET_FRAC) accepts the first volume after the reset.
        table.rows[:] = np.zeros(config.MAX_ROWS, dtype=table.rows.dtype)
        self.lock = threading.Lock()
        self.day = config.now_ist().date().isoformat()
        self.rec = Recorder(self.day)
        self.hot = HotStats(table)
        self.ledger = RestLedger(table)
        self.breeze = None
        self.subscribed = set()
        self.bad_packets = 0
        self._bad_log = 0.0
        self.last_msg = time.monotonic()
        self.band_center = 0.0
        self.w0 = self.w1 = self.mexp = None
        self.cache = self._load_cache()

    # ── tokens ─────────────────────────────────────────────────────────────
    def _load_cache(self):
        try:
            return json.load(open(config.TOKEN_CACHE_JSON))
        except Exception:
            return {"isec": {}, "index": {}, "fut_exp": {}}

    def _save_cache(self):
        try:
            json.dump(self.cache, open(config.TOKEN_CACHE_JSON, "w"), indent=1)
        except Exception:
            pass

    def token(self, exch, code, product="", expiry="", strike="", right="", depth=False):
        """Return (quote_token, depth_token|None) or (None, None). Offline lookup."""
        try:
            self.breeze.interval = ""
            r = self.breeze.get_stock_token_value(
                exchange_code=exch, stock_code=code, product_type=product,
                expiry_date=expiry, strike_price=strike, right=right,
                get_exchange_quotes=True, get_market_depth=depth)
            if isinstance(r, tuple) and r[0] and "False" not in str(r[0]):
                d = r[1] if (r[1] and "False" not in str(r[1])) else None
                return r[0], d
        except Exception:
            pass
        log(f"unresolved: {exch} {code} {product} {expiry} {strike} {right}")
        return None, None

    def isec(self, sym):
        if sym in self.cache["isec"]:
            return self.cache["isec"][sym]
        hint = universe.ISEC_HINT.get(sym)
        cands = [hint] if hint else []
        try:   # offline: reads the SDK's security master, no REST call
            r = self.breeze.get_names(exchange_code="NSE", stock_code=sym)
            if isinstance(r, dict) and r.get("isec_stock_code"):
                cands.insert(0, r["isec_stock_code"])
        except Exception:
            pass
        for c in cands:
            q, _ = self.token("NSE", c)
            if q:
                self.cache["isec"][sym] = c
                self._save_cache()
                return c
        return None

    # ── session ────────────────────────────────────────────────────────────
    def login(self):
        import requests
        import socket
        _orig = requests.Session.request
        def _req(self_, *a, **k):               # the SDK never sets a timeout
            k.setdefault("timeout", 15)
            return _orig(self_, *a, **k)
        requests.Session.request = _req
        # C-38: the SDK's urlopen(SECURITY_MASTER_URL) is outside the requests patch; a socket
        # default timeout bounds it. Restored after login so the tick socket is untouched.
        prev_to = socket.getdefaulttimeout()
        socket.setdefaulttimeout(60)
        try:
            breeze_sdk.ready(log)                   # 30 Dec: the broker refused the SDK's download address
            from breeze_connect import BreezeConnect
            c = load_credentials(self.profile)
            self.breeze = BreezeConnect(api_key=c["api_key"])
            try:                                    # paper-only interlock (WP-6), when present
                from apex import interlock
            except ImportError:
                interlock = None
            if interlock:
                interlock.install(self.breeze)
            t0 = time.monotonic()
            log("generate_session: start")
            try:
                self.breeze.generate_session(api_secret=c["api_secret"], session_token=c["session_token"])
            except Exception as e:                  # 13 Nov: say what to do, not only the SDK's traceback
                if "session key is expired" in str(e).lower() or "could not authenticate" in str(e).lower():
                    log("LOGIN REFUSED: the broker says today's session token is expired or wrong. Leave this "
                        "window open. In a second window, in this folder, run:  py -3.13 run_apex.py session"
                        + (f" --profile {self.profile}" if self.profile else "") +
                        "  and paste the new session value. The feed starts again by itself within about 10 s.")
                    raise LoginRefused(str(e)) from None
                raise
            log(f"generate_session: done in {time.monotonic() - t0:.1f} s")
        finally:
            socket.setdefaulttimeout(prev_to)
        log("session established")

    def rest_spot(self):
        for code, exch, prod, exp in (("NIFTY", "NSE", "cash", ""),):
            try:
                if not self.ledger.take():
                    return 0.0
                r = self.breeze.get_quotes(stock_code=code, exchange_code=exch, product_type=prod,
                                           expiry_date=exp, right="", strike_price="")
                rows = (r or {}).get("Success") or []
                if rows:
                    return float(rows[0].get("ltp") or 0) or float(rows[0].get("previous_close") or 0)
            except Exception as e:
                log(f"spot quote failed: {e}")
        return 0.0

    # ── registry build ─────────────────────────────────────────────────────
    def add(self, key, kind, sym, exch, code, product="", expiry=None, strike=0.0,
            right="", depth=False, hero=False, **extra):
        exp_s = config.ws_expiry(expiry) if expiry else ""
        q, d = self.token(exch, code, product, exp_s,
                          str(int(strike)) if strike else "", right, depth)
        if not q:
            return None
        if d:
            segment, _, token_id = (q if isinstance(q, str) else "").partition(".1!")
            if not segment.isdecimal() or not token_id.isdecimal() or d != f"{segment}.2!{token_id}":
                log("Unmatched depth token omitted · retaining primary quote")
                d = None
        i = self.reg.add(key, kind, sym, q, strike, right,
                         expiry.isoformat() if expiry else "", depth=bool(d), hero=hero,
                         seg="eq" if exch == "NSE" else "fo", depth_token=d, **extra)
        return i

    def build(self):
        now = config.now_ist()
        self.w0, self.w1 = config.weekly_expiries(now, 2)
        self.mexp = config.monthly_expiry(now)
        log(f"weekly expiry {self.w0} · next {self.w1} · futures {self.mexp}")
        self.add("NIFTY|SPOT", "spot", "NIFTY", "NSE", "NIFTY")
        self.add("NIFTY|FUT", "fut", "NIFTY", "NFO", "NIFTY", "futures", self.mexp, depth=True)
        if "NIFTY|FUT" not in self.reg.by_key:  # C-19: an empty security master is not "LIVE"
            raise SystemExit("NIFTY futures did not resolve (security master empty/failed?) — "
                             "the supervisor restart re-downloads it")
        self.add("INDIAVIX|SPOT", "vix", "INDIAVIX", "NSE", "INDVIX")
        for name in ("BANKNIFTY", "FINNIFTY"):
            ok = False
            for code in ([self.cache["index"].get(name)] if self.cache["index"].get(name) else []) \
                    + universe.INDEX_CODES[name]:
                if self.add(f"{name}|SPOT", "spot", name, "NSE", code) is not None:
                    self.add(f"{name}|FUT", "fut", name, "NFO", code, "futures", self.mexp,
                             depth=(name == "BANKNIFTY"))
                    self.cache["index"][name] = code
                    ok = True
                    break
            if not ok:
                log(f"{name}: no working code among {universe.INDEX_CODES[name]} — absent today")
        spot = self.rest_spot()
        if not math.isfinite(spot) or spot <= 0:
            raise SystemExit("Could not read Nifty spot by REST — session/market issue.")
        self.band_center = round(spot / config.STRIKE_STEP) * config.STRIKE_STEP
        self.add_options(self.band_center)
        n_w0 = sum(1 for it in self.reg.items if it.get("kind") == "opt" and it.get("week") == 0)
        if n_w0 < 2 * config.WEEKLY_BAND:
            raise SystemExit(f"only {n_w0} weekly options resolved (< {2 * config.WEEKLY_BAND}) — "
                             "security master incomplete; the supervisor restart re-downloads it")
        for sym, (wn, wb, wf, tag, grp) in universe.STOCKS.items():
            code = self.isec(sym)
            if not code:
                log(f"{sym}: ISEC code unresolved — skipped")
                continue
            self.add(f"{sym}|EQ", "eq", sym, "NSE", code, wn=wn, wb=wb, wf=wf, wtag=tag, group=grp)
            depth = sym in ("HDFCBANK", "ICICIBANK", "SBIN", "AXISBANK", "KOTAKBANK", "RELIANCE")
            cached = self.cache["fut_exp"].get(sym)
            exps = [datetime.fromisoformat(cached).date()] \
                if cached and cached >= now.date().isoformat() else config.monthly_expiry_candidates(now)
            for e in exps:
                if self.add(f"{sym}|FUT", "sfut", sym, "NFO", code, "futures", e, depth=depth,
                            wn=wn, wb=wb, wf=wf, group=grp) is not None:
                    self.cache["fut_exp"][sym] = e.isoformat()
                    break
        self._save_cache()
        self.reg.save(self.t)
        self.rec.put("reg", time.time_ns(), [dict(row) for row in self.reg.items])
        log(f"{len(self.reg.items)} instruments resolved (spot {spot:.1f}, band centre {self.band_center:.0f})")

    def add_options(self, center):
        for k in range(-config.WEEKLY_BAND, config.WEEKLY_BAND + 1):
            strike = center + k * config.STRIKE_STEP
            for right, rr in (("call", "CE"), ("put", "PE")):
                self.add(f"NIFTY|OPT|{self.w0}|{int(strike)}|{rr}", "opt", "NIFTY", "NFO", "NIFTY",
                         "options", self.w0, strike, right, depth=abs(k) <= config.HERO_BAND + 1,
                         rr=rr, week=0)
        for k in range(-config.NEXTWEEK_BAND, config.NEXTWEEK_BAND + 1):
            strike = center + k * config.STRIKE_STEP
            for right, rr in (("call", "CE"), ("put", "PE")):
                self.add(f"NIFTY|OPT|{self.w1}|{int(strike)}|{rr}", "opt", "NIFTY", "NFO", "NIFTY",
                         "options", self.w1, strike, right, rr=rr, week=1)

    # ── streaming ──────────────────────────────────────────────────────────
    def hook(self):
        from breeze_connect import breeze_connect as bc
        feed = self
        by_token = self.reg.by_token

        def on_message(sock_self, data):          # runs on the SDK's socket threads
            t0 = time.perf_counter_ns()
            recv = time.time_ns()
            feed.last_msg = time.monotonic()
            with feed.lock:                        # SDK dispatches each packet on its own thread
                try:
                    apply_packet(feed.t, by_token, data, recv)
                except Exception as e:             # C-41: never into the SDK thread
                    feed.bad_packet(e)
                feed.rec.put("p", recv, data)      # C-37: recording order = application order
            feed.hot.add((time.perf_counter_ns() - t0) / 1000.0)
            feed.shape_canary()

        bc.SocketEventBreeze.on_message = on_message
        if config.FEED_SYNC_DISPATCH:
            ok = install_sync_dispatch()
            if not ok:
                log("WARNING: engineio sync dispatch NOT installed (engineio changed?): the feed runs one thread per "
                    "message again, the 19 Oct lag and reordering (D-106). Check python-engineio.")
            feed.t.set("feed_sync", 1 if ok else -1)
        else:
            feed.t.set("feed_sync", -1)

    def shape_canary(self):
        """D-138: once a minute, log any packet layouts that are not the verified Breeze shapes."""
        now = time.monotonic()
        if now - getattr(self, "_shape_log", 0.0) < 60:
            return
        self._shape_log = now
        from .feed_core import SHAPE_ODD
        snap = dict(SHAPE_ODD)
        if snap and snap != getattr(self, "_shape_last", {}):
            self._shape_last = snap
            log("PACKET SHAPE CHANGED? unexpected layouts so far: " + ", ".join(f"{k}: {v}" for k, v in sorted(snap.items())))

    def bad_packet(self, e):
        self.bad_packets += 1
        now = time.monotonic()
        if now - self._bad_log >= 60:
            self._bad_log = now
            log(f"packet apply failed ({self.bad_packets} so far): {type(e).__name__}: {e}")

    def subscribe_all(self):
        toks = []
        for it in self.reg.items:
            if it["token"] and it["token"] not in self.subscribed:
                toks.append(it["token"])
            if it.get("depth_token") and it["depth_token"] not in self.subscribed:
                toks.append(it["depth_token"])
        bad = 0
        for k in range(0, len(toks), 50):
            chunk = toks[k:k + 50]
            r = self.breeze.subscribe_feeds(stock_token=chunk)
            if not _subscription_ok(r):
                bad += 1
                log(f"subscribe rejected ({len(chunk)} streams)")
            else:
                self.subscribed.update(chunk)
        log(f"subscribed {len(self.subscribed)} streams ({bad} rejected batches)")
        return bad == 0

    def _nap(self, s):
        """Sleep s seconds in 0.25 s steps; False as soon as the supervisor asks the feed to stop (13 Nov, R13 idea 6:
        a reconnect round used to sleep up to 2.5 minutes without looking at the stop flag)."""
        end = time.monotonic() + s
        while time.monotonic() < end:
            if int(self.t.c("stop")):
                return False
            time.sleep(0.25)
        return True

    def connect(self):
        t_down = getattr(self, "_down_since", None)
        # 15 Nov (review): a round that follows a drop stays RECONNECTING (3). It used to go back to CONNECTING (1) a
        # second after reconnect() set 3, so the supervisor's "FEED reconnecting" line never printed and the dashboard
        # said CONNECTING through an outage. The engine treats 1 and 3 alike (neither is in guard.LIVE_STATES).
        self.t.set("feed_state", 3 if t_down is not None else 1)
        for attempt, wait in enumerate((2, 4, 8, 16, 30, 30, 30), 1):
            if int(self.t.c("stop")):
                return False
            try:
                if drop_stream(self.breeze) is False:
                    raise RuntimeError("previous websocket is still connected")
                connect_stream(self.breeze)      # real error text, 15 s wait (SDK: 3 s, one-liner)
                self.subscribed.clear()
                self._depth_center = None
                self._dashboard_depths = set()
                self._depth_next = 0.
                self._band_retry_at = None
                if self.subscribe_all():
                    # 23 Dec: silence counts from here. After an outage longer than 30 s the old time was still held,
                    # so the main loop could tear the new connection down before its first packet.
                    self.last_msg = time.monotonic()
                    self.t.set("feed_state", 2)
                    if t_down is not None:
                        d = time.monotonic() - t_down
                        log(f"websocket LIVE after {int(d // 60)} min {int(d % 60)} s down")
                        self._down_since = None
                    else:
                        log("websocket LIVE")
                    return True
                log(f"ws connected but subscriptions were rejected ({attempt})")
            except Exception as e:
                hint = stream_hint(str(e))
                log(f"ws connect failed ({attempt}): {e}" + (f" — {hint}" if hint else ""))
            # A partially joined final socket could keep last_msg fresh
            # indefinitely and prevent the silence watchdog from retrying.
            drop_stream(self.breeze)
            self.subscribed.clear()
            if not self._nap(wait):
                return False
        self.t.set("feed_state", 4)
        return False

    def reconnect(self):
        if getattr(self, "_down_since", None) is None:
            self._down_since = time.monotonic()
        self.t.set("feed_state", 3)
        self.t.set("reconnects", int(self.t.c("reconnects")) + 1)
        drop_stream(self.breeze)                # the SDK's ws_disconnect only EMITS an event;
        time.sleep(1)                           # tear the old client down for real
        return self.connect()

    # ── REST poller ────────────────────────────────────────────────────────
    def poller(self):
        last_vix = last_chain = 0.0
        while not int(self.t.c("stop")):
            now = time.monotonic()
            try:
                if now - last_vix >= config.VIX_POLL_S and self.ledger.take():
                    last_vix = now
                    r = self.breeze.get_quotes(stock_code="INDVIX", exchange_code="NSE",
                                               product_type="cash", expiry_date="", right="", strike_price="")
                    rows = (r or {}).get("Success") or []
                    if rows:
                        v = float(rows[0].get("ltp") or 0)
                        if 0 < v < 5:
                            v *= 100
                        if 5 <= v <= 90:
                            self.t.set("vix", v); self.t.set("vix_ns", time.time_ns())
                            self.rec.put("vix", time.time_ns(), v)
                ist = config.now_ist()
                wait = chain_wait_s(ist.hour * 3600 + ist.minute * 60 + ist.second, self.ledger.chain)
                if wait is None or getattr(self, "_chain_refused", False):
                    if not getattr(self, "_chain_done", False):
                        self._chain_done = True
                        log("no more whole-chain polls today (" + ("the broker refused them" if getattr(self, "_chain_refused", False)
                            else f"{self.ledger.chain} calls made, allowance {config.CHAIN_DAY_CALLS}") +
                            "); the option feed's own open interest carries on")
                elif last_chain == 0.0 or now - last_chain >= wait:
                    last_chain = now
                    self.poll_chain()
            except Exception as e:
                log(f"poller: {e}")
            time.sleep(1.0)

    def poll_chain(self):
        out = {}
        received = {}
        legs = {"call": 0, "put": 0}
        for right in ("call", "put"):
            if not self.ledger.take(chain=True):
                return
            try:
                r = self.breeze.get_option_chain_quotes(
                    stock_code="NIFTY", exchange_code="NFO", product_type="options",
                    expiry_date=config.rest_expiry(self.w0), right=right, strike_price="")
            except Exception as e:
                log(f"chain {right}: {e}")
                return
            err = (r or {}).get("Error")
            if err and not (r or {}).get("Success"):      # 13 Dec: say what the broker said, once per reason
                if err != getattr(self, "_chain_err", None):
                    self._chain_err = err
                    log(f"chain {right} refused by the broker: {str(err).strip()} ({self.ledger.chain} chain calls today)")
                if "limit exceed" in str(err).lower() and "day" in str(err).lower():
                    self._chain_refused = True            # the poller stops asking until tomorrow
                return
            received[right] = time.time_ns()
            rows = (r or {}).get("Success") or []
            for row in rows:
                try:
                    k, oi = float(row["strike_price"]), float(row["open_interest"])
                    if not (k > 0 and k.is_integer() and oi >= 0 and oi.is_integer()):
                        raise ValueError("invalid strike or interest")
                    side = str(row.get("right") or right).strip().lower()
                    if side not in (right, "ce" if right == "call" else "pe"):
                        raise ValueError("side mismatch")
                    expiry = row.get("expiry_date")
                    if expiry and not _matches_expiry(str(expiry), self.w0):
                        raise ValueError("expiry mismatch")
                    strike = out.setdefault(str(int(k)), {})
                    if right in strike:
                        raise ValueError("duplicate strike")
                    strike[right] = oi
                    legs[right] += 1
                except (KeyError, TypeError, ValueError, OverflowError):
                    log(f"chain {right}: invalid or duplicate contract, kept previous poll")
                    return
        nc, npt = legs["call"], legs["put"]
        # Equal counts do not guarantee matching contracts. Never synthesize
        # a zero on a side the broker did not return.
        paired = {k: v for k, v in out.items() if len(v) == 2}
        skew = (received["put"] - received["call"]) / 1e9
        if not paired or skew < 0 or len(paired) < .8 * max(nc, npt):
            log(f"chain partial: kept previous (call {nc}, put {npt}, matched {len(paired)})")
            return
        payload = {"expiry": self.w0.isoformat(), "oi": paired,
                   "received_ns": received, "pair_skew_s": skew}
        write_chain(self.t, payload)
        self.rec.put("chain", time.time_ns(), payload)

    def _note_quiet(self, in_mkt):
        """23 Dec: log a silent stretch of the whole stream that ended by itself. The tapes hold several of about 10 s
        a day that no log showed (the 30 s reconnect never came into it). Main loop only, never in the packet path."""
        idle = time.monotonic() - self.last_msg
        worst = getattr(self, "_quiet", 0.0)
        if in_mkt and idle > QUIET_LOG_S:
            self._quiet = max(worst, idle)
        elif worst:
            self._quiet = 0.0
            log(f"no packets on any stream for about {worst:.0f} s, " +
                ("then the stream resumed" if idle <= QUIET_LOG_S else "up to the end of market hours"))

    def _record_health(self):
        """Sample outside the socket callback. Retain counts across feed restarts."""
        if not hasattr(self, "_rec_base"):
            self._rec_base = (int(self.t.c("rec_dropped")), int(self.t.c("packet_errors")))
        running = self.rec.th.is_alive()
        self.t.set("rec_state", 1 if running else -1)
        self.t.set("rec_backlog", self.rec.q.qsize())
        self.t.set("rec_dropped", self._rec_base[0] + self.rec.dropped)
        self.t.set("packet_errors", self._rec_base[1] + self.bad_packets)
        state = (running, self.rec.dropped > 0, self.bad_packets > 0)
        if state != getattr(self, "_rec_last", (True, False, False)):
            log(f"recorder alive={running}, dropped={self.rec.dropped}, packet errors={self.bad_packets}")
        self._rec_last = state

    def _observe_breadth(self):
        # No wait on child startup, networking, output, or shutdown from the feed.
        delay = 3
        stop = self._breadth_stop
        while not stop.is_set() and self.day == config.now_ist().date().isoformat():
            try:
                from .breadth_live import launch
                launch(self.breeze, self.day, stop)
                return  # disabled by configuration, no handoff or normal stop
            except Exception as exc:
                if stop.is_set():
                    return
                log(f"Nifty observer unavailable ({type(exc).__name__}), retry in {delay}s")
            if stop.wait(delay):
                return
            delay = min(delay * 2, 60)

    # ── main loop ──────────────────────────────────────────────────────────
    def run(self):
        self.t.set("feed_state", 1)
        self.login()
        self._breadth_stop = threading.Event()
        try:
            threading.Thread(target=self._observe_breadth, daemon=True, name="BreadthBootstrap").start()
        except RuntimeError:
            log("Nifty observer could not start")
        try:                                    # C-01: every exit path closes the stream and the tape
            self.build()
            self.hook()
            if not self.connect():
                log("could not connect the websocket — run: python run_apex.py preflight (it prints the real handshake error)")
            threading.Thread(target=self.poller, name="Poller", daemon=True).start()
            try:
                while not int(self.t.c("stop")):
                    self.t.set("feed_hb_ns", time.time_ns())
                    self._record_health()
                    now = config.now_ist()
                    in_mkt = (config.is_trading_day(now.date())
                              and config.mins(config.MARKET_OPEN) <= config.hm(now) <= config.mins(config.MARKET_CLOSE))
                    self._note_quiet(in_mkt)
                    failed = self.t.c("feed_state") == 4
                    if in_mkt and (failed or time.monotonic() - self.last_msg > 30):
                        log("retrying failed feed" if failed else "no packets for 30 s in market hours — reconnecting")
                        self.last_msg = time.monotonic()
                        self._quiet = 0.0               # reconnect() reports this one itself
                        self.reconnect()
                    self.maybe_recenter()
                    time.sleep(0.25)
            except KeyboardInterrupt:           # engineio re-installs SIGINT; treat it as stop
                pass
        finally:
            self.shutdown()

    def display_targets(self, now):
        # Engine publishes one atomic time/strike pair per field. Never infer
        # the forward ATM from spot, or use an old hint after a stalled engine.
        def hint(name):
            stamp, code = divmod(int(self.t.c(name)), 1_000_000)
            return code if 0 <= now-stamp <= 4 else 0

        atm, code = hint("display_atm"), hint("display_held")
        if not atm or atm % config.STRIKE_STEP or abs(atm-self.band_center) >= config.WEEKLY_BAND*config.STRIKE_STEP:
            return None, None
        strike, put = divmod(code, 2)
        held = (strike, "PE" if put else "CE") if strike and not strike % config.STRIKE_STEP else None
        return atm, held

    def follow_dashboard_depth(self, atm, held=None):
        """Promote existing quotes for the eight roles and exact held contract.
        Outside the packet callback. Do not change strike selection, orders, or
        the regular 30 second band policy, and never tear down an active depth.
        """
        if getattr(self, "_depth_center", None) == (atm, held):
            return
        if time.monotonic() < getattr(self, "_depth_next", 0.):
            return
        self._depth_next = time.monotonic() + 2
        # An existing quote and its depth share the numeric registry id. Keep
        # the optional subscriptions separate, without changing the registry,
        # waking the engine's reindexer or delaying the normal re-centre.
        if (int(self.t.c("rec_state")) != 1 or int(self.t.c("rec_backlog")) > 0
                or int(self.t.c("rec_dropped")) > 0 or int(self.t.c("packet_errors")) > 0):
            self._depth_next = time.monotonic() + 10
            return
        extras = getattr(self, "_dashboard_depths", set())
        missing = set()
        complete = True
        targets = [(int(atm + d*j*config.STRIKE_STEP), rr)
                   for rr, d in (("CE", -1), ("PE", 1)) for j in (-1, 0, 1, 2)]
        if held and held not in targets:
            targets.insert(0, held)
        first = None
        for k, rr in targets:
            right = "call" if rr == "CE" else "put"
            key = f"NIFTY|OPT|{self.w0}|{k}|{rr}"
            idx = self.reg.by_key.get(key)
            if idx is None:
                complete = False
                continue
            row = self.reg.items[idx]
            if row.get("depth_token"):
                continue
            quote, depth = self.token("NFO", "NIFTY", "options", config.ws_expiry(self.w0),
                                      str(k), right, True)
            # The packet reader splits at the first "!". A matching suffix
            # alone can name a different stream or an unroutable packet.
            segment, _, token_id = (quote if isinstance(quote, str) else "").partition(".1!")
            if (not segment.isdecimal() or not token_id.isdecimal() or quote != row.get("token")
                    or not isinstance(depth, str) or depth != f"{segment}.2!{token_id}"
                    or self.reg.by_token["fo"].get(token_id) != idx):
                complete = False
                continue
            if depth not in self.subscribed:
                if (k, rr) == held:
                    first = depth
                missing.add(depth)
        if missing:
            # Never unsubscribe primary data. At most eight optional additions
            # per connection, excluding ones subsequently taken into the band.
            extras = extras.difference(it.get("depth_token") for it in self.reg.items)
            if len(extras | missing) > 8:
                complete = False
                missing = set(sorted(missing, key=lambda x: (x != first, x))[:max(0, 8-len(extras))])
                self._depth_next = time.monotonic() + 30
                if not missing:
                    return
            answer = self.breeze.subscribe_feeds(stock_token=sorted(missing))
            if not _subscription_ok(answer):
                self._depth_next = time.monotonic() + 30
                return
            self.subscribed.update(missing)
            self._dashboard_depths = extras | missing
        if complete:
            self._depth_center = (atm, held)

    def maybe_recenter(self):
        # 7 Nov (review 4.3): runs on the main thread and changes reg.by_token while the read loop reads it. Safe
        # under the GIL (a new token can miss one packet); do not widen feed.lock to cover it. Live, the table's
        # now_ns is never written: Table.now_ns() falls back to wall time by design.
        if getattr(self, "_reg_retry", False):           # 13 Nov (R13 idea 7): a refused save is retried here
            if not self._save_registry():
                return
        now = config.now_ist()
        # D-104 (council m18/m17): re-centre only in the continuous session and only after spot has
        # stayed beyond the threshold for RECENTER_HOLD_S. On 19 Oct the 09:00 pre-open indicative
        # index (23066-23482 within a minute) moved the band to 23350 and back, 4 re-centres in 36 min,
        # adding ~10 % of the day's packets on strikes nobody trades.
        if not (config.mins(config.MARKET_OPEN) <= config.hm(now) < config.mins(config.MARKET_CLOSE)):
            self._recenter_since = None
            return
        retry_at = getattr(self, "_band_retry_at", None)
        if retry_at is not None and time.monotonic() >= retry_at and self.t.c("feed_state") == 2:
            self._subscribe_band()
        i = self.reg.by_key.get("NIFTY|SPOT")
        if i is None:
            return
        spot = float(self.t.rows["ltp"][i])
        if not math.isfinite(spot) or spot <= 0:
            self._recenter_since = None
            return
        atm = round(spot / config.STRIKE_STEP) * config.STRIKE_STEP
        # Only perform optional work when the primary band is stable. Never
        # put secondary subscription lookup ahead of a required re-centre.
        if (abs(atm-self.band_center) < config.RECENTER_STRIKES * config.STRIKE_STEP
                and getattr(self, "_band_retry_at", None) is None and self.t.c("feed_state") == 2):
            try:
                display, held = self.display_targets(time.time())
                if display:
                    self.follow_dashboard_depth(display, held)
            except Exception as exc:
                self._depth_next = time.monotonic() + 30
                log(f"Dashboard depth coverage incomplete ({type(exc).__name__})")
        if abs(atm - self.band_center) < config.RECENTER_STRIKES * config.STRIKE_STEP:
            self._recenter_since = None
            return
        since = getattr(self, "_recenter_since", None)
        if since is None:
            self._recenter_since = time.monotonic()
            return
        if time.monotonic() - since >= config.RECENTER_HOLD_S:
            self._recenter_since = None
            log(f"re-centering option band {self.band_center:.0f} -> {atm:.0f}")
            self.band_center = atm
            self.add_options(atm)
            self._save_registry()

    def _save_registry(self):
        """Save instruments.json, tape the list and subscribe. A Windows lock on the file (Defender, a reader) used to
        raise out of run() and end the feed in session; now the old version stays and the save is tried again on
        the next loop (0.25 s later). True when saved."""
        try:
            self.reg.save(self.t)
        except OSError as e:
            self.reg.version -= 1                         # readers keep the old list and version
            if not getattr(self, "_reg_retry", False):
                log(f"registry save refused ({type(e).__name__}: {e}); trying again every loop")
            self._reg_retry = True
            return False
        if getattr(self, "_reg_retry", False):
            log("registry saved after a refused swap")
        self._reg_retry = False
        self.rec.put("reg", time.time_ns(), [dict(row) for row in self.reg.items])
        self._subscribe_band()
        return True

    def _subscribe_band(self):
        # A registry swap and an SDK join are separate operations. Retain
        # successful batches and retry only missing streams on the main loop.
        try:
            if self.subscribe_all():
                self._band_retry_at = None
                return
        except Exception as exc:
            log(f"Band subscription incomplete ({type(exc).__name__})")
        self._band_retry_at = time.monotonic() + 30

    def shutdown(self):
        try:
            drop_stream(self.breeze)            # real teardown (ws_disconnect only emits an event)
        except Exception as e:
            log(f"stream teardown: {e}")
        if self.rec.stop() is False:
            log("WARNING: recorder did not finish draining before shutdown")
        self.t.set("feed_state", 7)
        observer_stop = getattr(self, "_breadth_stop", None)
        if observer_stop is not None:
            observer_stop.set()
        # C-21: the recorder's drop count, where a human sees it
        log(f"stopped (recorder {os.path.basename(self.rec.path)}: {self.rec.dropped} dropped, "
            f"{self.rec.lines} lines; {self.bad_packets} bad packets)")


QUIET_LOG_S = 5.0                              # 23 Dec: a silence of the whole stream longer than this is logged
WRITE_CHAIN_FAILS = [0]
EXIT_LOGIN_REFUSED = 3                         # 13 Nov (R13 idea 8): run_apex.py waits for a new token on this code


class LoginRefused(RuntimeError):
    """The broker refused today's session token (expired or wrong)."""


def _matches_expiry(text, expected):
    value = text.strip().split(" ", 1)[0].lower()
    if value[10:11] == "t":
        value = value[:10]
    return value in {expected.isoformat(), expected.strftime("%d-%b-%Y").lower(),
                     expected.strftime("%d-%b-%y").lower(), expected.strftime("%d/%m/%Y"),
                     expected.strftime("%d-%m-%Y")}


def write_chain(table, payload):
    tmp = os.path.join(config.DATA_DIR, "chain_latest.json.tmp")
    with open(tmp, "w") as f:
        json.dump(payload, f)
    # 13 Nov: a refused swap (Windows lock) no longer raises; four 12 Nov replays died here. The chain is
    # written again on the next refresh, and the version moves only when the new file is in place.
    if not replace_retry(tmp, os.path.join(config.DATA_DIR, "chain_latest.json"), budget_s=1.0, must=False):
        WRITE_CHAIN_FAILS[0] += 1
        return False
    table.set("chain_ns", table.now_ns())
    table.set("chain_version", int(table.c("chain_version")) + 1)
    return True


def main():
    global LOG
    import signal
    signal.signal(signal.SIGINT, signal.SIG_IGN)   # Ctrl+C is the supervisor's: it sets ctrl.stop
    profile = sys.argv[1] if len(sys.argv) > 1 else ""
    LOG = open(os.path.join(config.LOG_DIR, "feed.log"), "a", encoding="utf-8")
    from .host_perf import ensure_live_priority
    ensure_live_priority("apex.feed_breeze", log)
    log(f"starting (TLS trust: {install_trust()})")
    t = Table()
    feed = None

    def _close_tape():                          # C-01: the tape gets its trailer on every exit
        rec = getattr(feed, "rec", None)
        if rec is not None:
            try:
                rec.stop()
            except Exception:
                pass
    try:
        if int(t.c("feed_state")) == 8:             # started again with a fresh token: the old refusal is over
            t.set("feed_state", 0)
        feed = BreezeFeed(t, profile)
        feed.run()
    except LoginRefused:
        _close_tape(); t.set("feed_state", 8)       # 23 Dec: its own state, so the page can say what to do
        LOG.flush()
        sys.exit(EXIT_LOGIN_REFUSED)
    except SystemExit as e:
        log(str(e)); _close_tape(); t.set("feed_state", 4); raise
    except BaseException:
        log(traceback.format_exc()); _close_tape(); t.set("feed_state", 4); raise


if __name__ == "__main__":
    main()

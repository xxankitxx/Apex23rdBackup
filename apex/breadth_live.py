"""Read-only Nifty 50 candle observer. Only the live broker process launches it.
No trading table writes, primary subscriptions, session creation, REST calls or tape writes.
"""
import csv
import io
import json
import math
import os
import sys
import threading
import time
from datetime import datetime
from pathlib import Path

from . import config, fsutil

WEIGHTS = Path(__file__).with_name("rules") / "nifty50_20261125.csv"
ASOF = "2026-11-25"
VERIFIED = "2026-12-21"
MAX_AGE = 5.0
STREAM = "https://breezeapi.icicidirect.com"


def roster(path=WEIGHTS):
    with open(path, encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    result = {r["symbol"]: (float(r["weight_pct"]), r["group"]) for r in rows}
    if (len(rows) != 50 or len(result) != 50 or len({r["isin"] for r in rows}) != 50
            or any(not k or not 0 < v[0] < 100 for k, v in result.items())
            or abs(sum(v[0] for v in result.values()) - 100) > .001):
        raise ValueError("Invalid dated index basket")
    return result


def resolve(basket, master):
    """Same NSE file as SDK get_names. Avoid its 50 repeated dataframe parses.
    Reject ambiguous symbols, tokens or broker short names instead of guessing.
    """
    rows = csv.DictReader(io.StringIO(master.decode("utf-8-sig", errors="replace")), skipinitialspace=True)
    rows.fieldnames = [s.strip(' "\t').lower() for s in (rows.fieldnames or [])]
    with open(WEIGHTS, encoding="utf-8-sig", newline="") as f:
        expected = {r["symbol"]: r["isin"] for r in csv.DictReader(f)}
    options = {}
    for row in rows:
        sym = (row.get("exchangecode") or "").strip().upper()
        if sym not in basket or (row.get("series") or "EQ").strip().upper() != "EQ":
            continue
        if "isincode" in row and (row["isincode"] or "").strip() != expected.get(sym):
            continue
        code = (row.get("shortname") or "").strip().upper()
        token = (row.get("token") or "").strip()
        if code and token.isdigit() and int(token) > 0:
            options.setdefault(sym, set()).add((code, token))
    unique = {s: next(iter(v)) for s, v in options.items() if len(v) == 1}
    aliases, rooms = {}, {}
    for sym, (code, token) in unique.items():
        for key in {sym, code, token, "4.1!" + token}:
            aliases.setdefault(key, set()).add(sym)
        rooms[sym] = "4.1!" + token
    usable = {s for s, (code, token) in unique.items()
              if len(aliases[code]) == len(aliases[token]) == len(aliases[s]) == 1}
    return ({s: v for s, v in rooms.items() if s in usable},
            {key: next(iter(v)) for key, v in aliases.items() if len(v) == 1 and v <= usable})


class Basket:
    def __init__(self, day, weights, rooms, aliases):
        self.day, self.weights, self.rooms, self.aliases = day, weights, rooms, aliases
        self.lock = threading.Lock()
        self.generation = 0
        self.latest = {}
        self.status = "Starting candle feed"
        self.serial = time.time_ns()

    def reset(self, message):
        with self.lock:
            self.latest.clear()
            self.status = message
            self.generation += 1
            return self.generation

    def receive(self, data, generation, now):
        # NSE,ShortName,low,high,open,close,volume,YYYY-MM-DD HH:MM:SS,1SEC
        try:
            ex, code, lo, hi, op, close, vol, stamp, interval = data.split(",")
            sym = self.aliases.get(code.strip().upper())
            if ex != "NSE" or interval.strip() != "1SEC" or not sym:
                return False
            dt = datetime.fromisoformat(stamp)
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=config.IST)
            dt = dt.astimezone(config.IST)
            t = dt.timestamp()
            price, volume = float(close), float(vol)
            if (dt.date().isoformat() != self.day or not 0 <= now - t <= MAX_AGE
                    or not (9 * 60 + 15 <= dt.hour * 60 + dt.minute < 15 * 60 + 30)
                    or not math.isfinite(price) or price <= 0 or not math.isfinite(volume) or volume <= 0):
                return False
        except (ValueError, TypeError, AttributeError, OverflowError):
            return False
        with self.lock:
            if generation != self.generation or (sym in self.latest and self.latest[sym][0] >= t):
                return False
            self.latest[sym] = (t, price)
            self.status = "Streaming"
        return True

    def snapshot(self, now):
        with self.lock:
            rows, generation, status = self.latest.copy(), self.generation, self.status
        return dict(day=self.day, made=now, asof=ASOF, verified=VERIFIED, status=status,
                    stream=f"{self.serial}-{generation}", resolved=len(self.rooms),
                    stocks=[[sym, w, g, *rows.get(sym, (None, None))] for sym, (w, g) in self.weights.items()])


def ordered(client):
    # Like the primary feed's D-106 fix, but only on this observer's connection.
    # The default engineio dispatch would create a separate thread per candle.
    from engineio import packet
    eio = client.eio
    original = eio._receive_packet

    def receive(pkt):
        if pkt.packet_type == packet.MESSAGE:
            return eio._trigger_event("message", pkt.data, run_async=False)
        return original(pkt)

    eio._receive_packet = receive


def listen(basket, auth, stop):
    from socketio import Client
    try:
        import truststore
        truststore.inject_into_ssl()
    except ImportError:
        pass
    delay = 2
    while not stop.is_set():
        generation = basket.reset("Connecting to 1-second candles")
        client = Client(reconnection=False, logger=False, engineio_logger=False, handle_sigint=False)
        ordered(client)
        client.on("1SEC", lambda data, g=generation: basket.receive(data, g, time.time()))
        try:
            client.connect(STREAM, socketio_path="ohlcvstream", auth=auth, transports=["websocket"],
                           headers={"User-Agent": "python-socketio[client]/socket"}, wait_timeout=12)
            client.emit("join", list(basket.rooms.values()))
            started = time.time()
            while client.connected and not stop.wait(2):
                now = time.time()
                with basket.lock:
                    last = max((r[0] for r in basket.latest.values()), default=started)
                    if not basket.latest:
                        basket.status = "Waiting for cash candles"
                dt = datetime.fromtimestamp(now, config.IST)
                if last > started:
                    delay = 2
                if 555 <= dt.hour * 60 + dt.minute < 930 and now - max(last, started) > 35:
                    break
        except Exception:
            pass  # do not print a broker exception or any authentication fields
        finally:
            basket.reset("Candle feed disconnected")
            try:
                client.disconnect()
            except Exception:
                pass
        stop.wait(delay)
        delay = min(60, delay * 2)


def launch(breeze, day, stop):
    """One private handoff of existing login and security master, before the tick socket.
    Never put credentials in files, arguments, logs or the environment.
    """
    if os.environ.get("APEX_NIFTY50", "1").lower() in {"0", "off", "false"}:
        return None
    import subprocess
    from breeze_connect import breeze_connect as bc, config as bcfg
    master = bc.zip.read(bcfg.ISEC_NSE_CODE_MAP_FILE["nse"])
    auth = dict(user=breeze.user_id, token=breeze.session_key)
    if not master or not all(auth.values()):
        return None
    header = json.dumps(dict(day=day, auth=auth, bytes=len(master))).encode() + b"\n"
    # Under contention the UI can wait. Keep the market feed's priority intact.
    flags = getattr(subprocess, "IDLE_PRIORITY_CLASS", 0) | getattr(subprocess, "CREATE_NO_WINDOW", 0)
    proc = subprocess.Popen([sys.executable, "-B", "-m", "apex.breadth_live"],
                            stdin=subprocess.PIPE, creationflags=flags, cwd=config.ROOT)

    try:
        proc.stdin.write(header)
        proc.stdin.write(master)
        proc.stdin.flush()
        del master, auth, header
        while not stop.wait(2):
            if proc.poll() is not None:
                raise RuntimeError("Breadth child exited")
    finally:
        try:
            proc.stdin.close()
        except OSError:
            pass
        try:
            proc.wait(timeout=3)
        except subprocess.TimeoutExpired:
            proc.terminate()
            proc.wait(timeout=2)


def parent_open(pipe):
    # Avoid holding the Windows CRT stdin lock across imports (NumPy and some
    # TLS libraries need it at startup). EOF is the only shutdown signal.
    if os.name == "nt":
        import ctypes
        import msvcrt
        handle = ctypes.c_void_p(msvcrt.get_osfhandle(pipe.fileno()))
        return bool(ctypes.windll.kernel32.PeekNamedPipe(handle, None, 0, None, None, None))
    import select
    return not select.select([pipe], [], [], 0)[0]


def main(pipe):
    # One thread is sufficient for copying the fixed-size quote table.
    os.environ["OPENBLAS_NUM_THREADS"] = "1"
    os.environ["OMP_NUM_THREADS"] = "1"
    header = json.loads(pipe.readline(8192))
    n = header["bytes"]
    if not 0 < n <= 32 * 1024 * 1024:
        return
    master = pipe.read(n)
    if len(master) != n:
        return
    weights = roster()
    rooms, aliases = resolve(weights, master)
    del master
    basket = Basket(header["day"], weights, rooms, aliases)
    stop = threading.Event()

    if rooms:
        reader = threading.Thread(target=listen, args=(basket, header["auth"], stop), daemon=True)
        reader.start()
    else:
        basket.reset("No unambiguous NSE symbols")
    suffix = "" if config.PORT == 8780 else f"_{config.PORT}"
    out = Path(config.STATIC_DIR) / "live" / ("nifty_breadth" + suffix + ".json")
    out.parent.mkdir(exist_ok=True)
    table = helper = current = None
    due = 0.
    try:
        while parent_open(pipe) and config.now_ist().date().isoformat() == basket.day:
            if rooms and not reader.is_alive():
                raise RuntimeError("Candle reader exited")
            # One read per observer publication. Target a fixed phase of the
            # wall clock so file writes cannot accumulate into skipped seconds.
            tick = time.time()
            if time.monotonic() >= due:
                try:
                    if helper is None:
                        from .dashboard_anchors import Anchors
                        helper = Anchors(basket.day)
                    if table is None:
                        from .table import Table
                        table = Table()
                    current = helper.sample(table)
                    due = 0.
                except Exception:
                    current = None
                    due = time.monotonic()+10
            try:
                payload = basket.snapshot(time.time())
                payload["anchors"] = current
                data = json.dumps(payload, separators=(",", ":"), allow_nan=False)
                fsutil.write_text(str(out), data, budget_s=.05, must=False, tmp=f"{out}.{os.getpid()}.tmp")
            except (ValueError, OSError):
                pass  # an old file expires independently in the browser
            wake = int(tick) + 1.8
            stop.wait(max(.05, min(1.8, wake-time.time())))
    finally:
        stop.set()
        if table is not None:
            table.close()


if __name__ == "__main__":
    try:
        main(sys.stdin.buffer)
    except Exception:
        print("Nifty candle observer unavailable", flush=True)

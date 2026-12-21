"""Stress the real recorder and shared table while an isolated engine sees a signal burst.

No broker, journal or replay for a live day. Feed packets go to spare rows. The engine
instruments are deterministic so an identical state can be supplied on both builds.
"""
import argparse
import gzip
import hashlib
import json
import multiprocessing as mp
import os
from pathlib import Path
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
DAY = "2026-12-21"
FIRST = 100
NROWS = 128


def packet(j):
    px = 100.0 + j % 121 * .05
    row = [0] * 23
    row[0], row[2] = f"4.1!{j % NROWS}", px
    row[6:10] = [px - .05, 1300, px + .05, 2600]
    row[12], row[14], row[21], row[22] = 20000, j+1, 1797827400 + j//1000, 99.
    return row


def feed(table_name, count, hz, channel, source):
    sys.path.insert(0, str(source))
    from apex import config
    assert Path(config.__file__).resolve().parents[1] == source
    config.TICKS_DIR = str(Path(config.DATA_DIR) / "synthetic_ticks")
    Path(config.TICKS_DIR).mkdir(exist_ok=True)
    from apex.feed_core import Recorder, apply_packet
    from apex.table import Table
    table = Table(name=table_name)
    tokens = {"fo": {str(j): FIRST + j for j in range(NROWS)}, "eq": {}}
    rec = Recorder(DAY, suffix="_burst")
    try:
        channel.send("ready")
        channel.recv()
        start = time.perf_counter()
        for j in range(count):
            # Short batches interleave with the reader at a controlled average rate.
            if j % 10 == 0:
                time.sleep(max(0., start + j/hz - time.perf_counter()))
            stamp = 1797827400000000000 + j*1000000
            p = packet(j)
            i = apply_packet(table, tokens, p, stamp)
            assert i == FIRST + j % NROWS
            rec.put("p", stamp, p)
        elapsed = time.perf_counter() - start
        rec.stop()
        assert not rec.th.is_alive()
        channel.send((rec.path, rec.dropped, elapsed))
    finally:
        table.close()
        channel.close()


def traded_option(rig, key, row):
    """Walk 100 batches of 100 prints on an active option through the real quote and snapshot paths."""
    from apex.engine import paper
    from apex.feed_core import Recorder, apply_packet
    b = paper.Book("audit", {}, DAY)
    rec = Recorder(DAY, suffix="_active")
    tokens = {"fo": {"42": row}, "eq": {}}
    expected = []
    start_ticks = int(rig.t.rows["ticks"][row])
    try:
        for j in range(100):
            rig.now += 0.1
            rig.write(25240.)
            for i in range(100):
                packet_id = 100*j + i
                stamp = int(rig.now * 1e9) - (99-i)*1_000_000
                raw = packet(packet_id)
                px = 97.0 + ((packet_id + 3) % 21) * .05
                raw[0], raw[2], raw[6], raw[8] = "4.1!42", px, px-.05, px+.05
                raw[14], raw[21] = 1000000 + packet_id, stamp / 1e9
                assert apply_packet(rig.t, tokens, raw, stamp) == row
                rec.put("p", stamp, raw)
                expected.append((stamp, raw))
            assert rig.eng.tick() and not rig.t.last_torn
            ctx = rig.eng.ctx
            quote = ctx["by_key"][key]
            assert quote["ltp"] == px and int(rig.eng.m.snap["ticks"][row]) == start_ticks + len(expected)
            if j == 20:
                paper.request_entry(b, ctx, quote, "active")
            if j == 21:
                fill, why = paper.try_fill_entry(b, ctx)
                assert fill and fill["entry"] == px, why
                observed, first = px, expected[-100][1][2]
                assert first != observed
    finally:
        rec.stop()
    assert not rec.dropped and not rec.th.is_alive() and not rig.eng._err_t and paper.save_flush()
    n = 0
    with gzip.open(rec.path, "rt", encoding="utf8") as f:
        for line in f:
            r = json.loads(line)
            if r["k"] == "p":
                assert (r["t"],r["d"]) == expected[n]
                n += 1
    assert n == len(expected)
    return dict(verified_packets=n, recorded_drops=rec.dropped, latest_quote_checks=100,
                first_print_in_batch=first, last_print_in_batch=observed, fill=fill["entry"])


def run(args):
    import numpy as np
    from apex import config
    assert Path(config.__file__).resolve().parents[1] == (args.source or ROOT).resolve()
    config.TICKS_DIR = str(Path(config.DATA_DIR) / "synthetic_ticks")
    Path(config.TICKS_DIR).mkdir(exist_ok=True)
    from tests import test_wp2 as fixture
    os.environ["APEX_DATA"] = str(config.DATA_DIR)
    from apex.engine import paper, learning, indpanel
    from apex.engine_main import PUBLISH_EVERY_S
    config.FILL_NEXT_PRINT = True
    assert config.PAPER_ONLY and config.SUMMIT_LIVE_PARALLEL
    assert Path(config.DATA_DIR).resolve() != ROOT / "data"
    indpanel.LIVE_DIR = str(Path(config.DATA_DIR) / "ui")
    Path(indpanel.LIVE_DIR).mkdir()
    state = learning.load_state()
    state["champion"] = "conductor"
    learning.load_state = lambda: state
    fixture.EXP = "2026-12-22"
    fixture.STRIKES = tuple(range(24750, 25800, 50))
    rig = fixture.Rig("feed154", DAY)
    if args.profile:
        import cProfile, pstats
        prof = cProfile.Profile()
    proc = None
    try:
        # Rig uses the sim clock. Enable the live session's log ownership on
        # the first step, so the same startup and subsequent appends are timed.
        if hasattr(rig.eng, "_account_logs"):
            original_start = rig.eng.start_day
            def start_day(day):
                original_start(day)
                rig.eng._account_logs(True)
            rig.eng.start_day = start_day
        rig.warm(25240.)
        eng = rig.eng
        assert len(eng.items) < FIRST and FIRST + NROWS <= config.MAX_ROWS
        assert paper.save_flush()
        # Supply a controlled batch of entry signals on one step. Use normal request,
        # next-print, forecast, independent account, exit, saver and publish paths.
        candidates = [name for name, book in eng.books.items()
                      if name != "random_entry" and not (book.p.get("conductor") or book.p.get("council"))][:60]
        choose = eng._entry_choice
        key = "NIFTY|OPT|2026-12-22|25200|CE"
        def burst(b, ctx, gates):
            if j == 20 and b.name in candidates and not b.pos:
                return True, ctx["by_key"][key], "burst", ""
            return choose(b, ctx, gates)
        eng._entry_choice = burst
        parent, child = mp.Pipe()
        proc = mp.Process(target=feed, args=(rig.t.shm.name, args.count, args.hz, child, (args.source or ROOT).resolve()))
        proc.start()
        child.close()
        assert parent.poll(45) and parent.recv() == "ready"
        parent.send(True)
        ms, samples = [], []
        torn = 0
        t0 = time.perf_counter()
        for j in range(int(10*args.count/args.hz) + 1):
            wait = t0 + j/10 - time.perf_counter()
            if wait > 0:
                time.sleep(wait)
            rig.now += .1
            rig.write(25240. + .25 * np.sin(j/10))
            # Rig's default option last-trade time is deliberately 2 s old.
            rig.t.rows["ltt"][rig.opt[(25200, "CE")]] = rig.now
            # publish() writes peak_pts/best_prem to the champion. Exercise it at
            # the normal cadence on identical prints, even if wall times vary.
            if not args.wall_publish:
                eng.last_publish = -float("inf") if j % round(10*PUBLISH_EVERY_S) == 0 else float("inf")
            if args.profile and j == 21:
                prof.enable()
            start = time.perf_counter_ns()
            assert eng.tick()
            ms.append((time.perf_counter_ns() - start) / 1e6)
            if args.profile and j == 21:
                prof.disable()
                with args.output.with_suffix(".profile").open("w", encoding="utf8") as stream:
                    pstats.Stats(prof, stream=stream).strip_dirs().sort_stats("cumtime").print_stats(70)
            torn += rig.t.last_torn
            samples.append(int(eng.m.snap["ticks"][FIRST:FIRST+NROWS].sum()))
            if j == 20:
                pending = sum(bool(eng.books[n].ctl.get("pending_entry")) for n in candidates)
            if j == 21:
                filled = sum(bool(eng.books[n].pos) for n in candidates)
        assert parent.poll(30)
        path, drops, elapsed = parent.recv()
        proc.join(10)
        assert proc.exitcode == 0 and drops == 0
        assert samples == sorted(samples) and samples[-1] > 0 and torn == 0
        assert pending == filled == len(candidates), (pending, filled, len(candidates))
        assert paper.save_flush() and not eng._err_t, eng._err_t
        if hasattr(eng, "_account_logs"):
            eng._account_logs(False)
        logs = {p.name: p.read_bytes() for p in Path(config.PAPER_DIR).glob("*_" + DAY + ".jsonl")
                if p.stem[:-11] in {eng.conductor.name, *eng.shadow_conductors}}
        assert len(logs) == 1 + len(eng.shadow_conductors)
        log_hash = hashlib.sha256(b"".join(k.encode() + logs[k] for k in sorted(logs))).hexdigest()
        seen = int(rig.t.c("msgs"))
        assert seen == args.count
        for k in range(NROWS):
            i = FIRST + k
            assert int(rig.t.rows["ticks"][i]) == len(range(k, args.count, NROWS))
        n = 0
        with gzip.open(path, "rt", encoding="utf8") as stream:
            for line in stream:
                r = json.loads(line)
                if r["k"] == "p":
                    assert r["t"] == 1797827400000000000 + n*1000000 and r["d"] == packet(n)
                    n += 1
        assert r["k"] == "meta" and r["d"]["dropped"] == 0 and n == args.count
        ignore = {"save_pending_s", "save_last_ms", "save_ok_age_s", "save_lag_n"}
        def stable(x):
            if isinstance(x, dict):
                return {k: stable(v) for k,v in x.items() if k not in ignore}
            if isinstance(x, (list, tuple)):
                return [stable(v) for v in x]
            return x
        books = {k: stable(b.to_json()) for k,b in eng.books.items()}
        if args.dump:
            args.output.with_suffix(".books").write_text(json.dumps(books, sort_keys=True, default=str), "utf8")
        digest = hashlib.sha256(json.dumps(books, sort_keys=True, default=str).encode()).hexdigest()
        result = dict(packets=seen, verified_in_order=n, recorder_drops=drops,
                      publication="wall" if args.wall_publish else "clocked",
                      account_logs=len(logs), log_digest=log_hash,
                      rate=round(seen/elapsed, 1), snapshots=len(ms), torn=torn,
                      pending=pending, filled=filled, books=len(books), digest=digest,
                      trigger_ms=round(ms[20], 3), fill_ms=round(ms[21], 3),
                      max_ms=round(max(ms),3), p95_ms=round(float(np.percentile(ms,95)),3),
                      over100=sum(x>100 for x in ms))
        if args.active:
            result["active"] = traded_option(rig, key, rig.opt[(25200, "CE")])
        print(json.dumps(result))
        args.output.write_text(json.dumps(result, indent=2), "utf8")
    finally:
        if proc is not None and proc.is_alive():
            proc.join(15)
        if hasattr(rig.eng, "_account_logs"):
            rig.eng._account_logs(False)
        rig.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("output", type=Path)
    parser.add_argument("--count", type=int, default=15000)
    parser.add_argument("--hz", type=int, default=1000)
    parser.add_argument("--source", type=Path)
    parser.add_argument("--dump", action="store_true")
    parser.add_argument("--active", action="store_true", help="Follow with a deterministic burst on the traded row")
    parser.add_argument("--profile", action="store_true", help="Profile the fill step separately from timing runs")
    parser.add_argument("--wall-publish", action="store_true")
    args = parser.parse_args()
    for k in list(os.environ):
        if k.startswith("APEX_"):
            del os.environ[k]
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
        os.environ.update(APEX_DATA=folder, APEX_RESEARCH=folder, APEX_SUMMIT_DIR=folder,
                          APEX_PORT="32676", PYTEST_CURRENT_TEST="packet test", OMP_NUM_THREADS="1",
                          OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1")
        import run_apex
        run_apex.live_policy_defaults(os.environ)
        if args.source:
            sys.path.insert(0, str(args.source.resolve()))
        run(args)

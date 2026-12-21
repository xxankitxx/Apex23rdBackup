"""Offline contention test. Isolate actual entry and persistence calls from signal selection."""
import argparse
import collections
import cProfile
from datetime import timedelta
import hashlib
import json
import math
import os
from pathlib import Path
import pstats
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))


def run(args):
    import numpy as np
    from apex import config
    assert Path(config.__file__).resolve().parents[1] == (args.source or ROOT).resolve()
    from tests import test_wp2 as fixture
    os.environ["APEX_DATA"] = str(config.DATA_DIR)
    from apex.engine import learning, paper, indpanel
    config.FILL_NEXT_PRINT = True  # test_wp2 uses same-step fills. Restore the launcher default.
    assert config.PAPER_ONLY and config.SUMMIT_LIVE_PARALLEL
    assert Path(config.DATA_DIR).resolve() != ROOT / "data"
    indpanel.LIVE_DIR = str(Path(config.DATA_DIR) / "ui")
    Path(indpanel.LIVE_DIR).mkdir()
    state = learning.load_state()
    state["champion"] = "conductor"
    learning.load_state = lambda: state
    fixture.EXP = "2026-12-22"
    fixture.STRIKES = tuple(range(24750, 25800, 50))
    rig = fixture.Rig("burst154", "2026-12-21")
    eng = rig.eng
    # Group by the shared fill time on Friday. Use only names, directions, reasons and
    # completed history to size synthetic contention. No tape or signal selection.
    prior = json.loads((ROOT / "data/paper/2026-12-18.json").read_text("utf8"))
    groups = collections.defaultdict(list)
    for name, b in prior.items():
        for t in b["trades"]:
            groups[t["t_in"]].append((name, t))
    cases = [g for g in sorted(groups.values(), key=len, reverse=True) if len(g) >= 13]
    totals = collections.defaultdict(list)
    fingerprint = hashlib.sha256()
    def digest(data):
        fingerprint.update(json.dumps(data, default=str, sort_keys=True).encode())
    def measure(label, fn, timed):
        start = time.perf_counter_ns()
        result = fn()
        if timed:
            totals[label].append((time.perf_counter_ns() - start) / 1e6)
        return result
    def describe(xs):
        p50, p95, mx = np.percentile(xs, [50, 95, 100])
        return dict(n=len(xs), median=round(p50, 3), p95=round(p95, 3), maximum=round(mx, 3))
    try:
        rig.warm(25240.)
        assert paper.save_flush()
        ctx = rig.eng.ctx
        # Exercise both sides and several strikes, with non-zero forward volatility.
        ctx["quant"] = dict(ctx.get("quant") or {}, kv=.02, sig=.9)
        ctx["edge"] = dict(ctx.get("edge") or {}, v_min30=80.)
        start = ctx["now_dt"].replace(hour=13, minute=6, second=0)
        books = {k: paper.Book(k, v["p"], eng.day) for k, v in prior.items()}
        for k, b in books.items():
            b.trades = [paper.ClosedTrade(t) for t in prior[k]["trades"] if t["time_out"] < "12:20:00"]
        paper._books_chunks(books, eng.day)
        prof = cProfile.Profile()
        # Timing fields change between runs and are not inputs to trading decisions.
        ignore = {"save_pending_s", "save_last_ms", "save_ok_age_s", "save_lag_n"}
        for rep in range(args.repeat + 1):
            if args.profile and rep == 1:
                prof.enable()
            for case_idx, group in enumerate(cases):
                j = rep * len(cases) + case_idx
                now = start + timedelta(seconds=2*j)
                c = dict(ctx, now_dt=now, now_s=now.timestamp(), _books=books, fires={"prev": {}, "cur": {}})
                c["_step_cache"] = {}
                legs = {}
                targets = []
                strikes = sorted(set(t["strike"] for _, t in group))
                for name, tr in group:
                    b = books[name]
                    b.pos = None
                    b.ctl.clear()
                    k = 25200 + 50 * strikes.index(tr["strike"])
                    key = f"NIFTY|OPT|{fixture.EXP}|{k}|{tr['rr']}"
                    opt = legs.setdefault(key, dict(c["by_key"][key], age=0.01))
                    targets.append((b, opt, tr["why"]))
                c["by_key"] = dict(c["by_key"], **legs)
                def trigger():
                    for b, o, why in targets:
                        paper.request_entry(b, c, o, why)
                measure("trigger", trigger, rep)
                f = dict(c, now_s=c["now_s"]+.1, now_dt=now+timedelta(seconds=.1), _step_cache={})
                def fills():
                    for b, _, _ in targets:
                        p, why = paper.try_fill_entry(b, f)
                        assert p, (b.name, why)
                measure("fill", fills, rep)
                pieces = measure("save", lambda: paper._books_chunks(books, eng.day), rep)
                if rep:
                    totals["trigger+fill+save"].append(sum(totals[k][-1] for k in ("trigger","fill","save")))
                for b, _, _ in targets:
                    pos = dict(b.pos)
                    wx = pos.pop("weather_trig")
                    assert wx and len(wx) > 120 and not wx.get("v3_error") and pos.get("conviction")
                    digest([b.name, pos, {k: v for k,v in wx.items() if k not in ignore}])
                    b.pos = None
                digest(c["fires"])
        if args.profile:
            prof.disable()
            with args.output.with_suffix(".profile").open("w", encoding="utf8") as stream:
                pstats.Stats(prof, stream=stream).strip_dirs().sort_stats("cumtime").print_stats(65).sort_stats("time").print_stats(30)
        result = dict(groups=[len(g) for g in cases], repeat=args.repeat,
                      digest=fingerprint.hexdigest(), timings_ms={k:describe(v) for k,v in totals.items()},
                      sample_chars=sum(map(len, pieces)), samples_ms=totals)
        print(result["digest"], result["groups"], result["timings_ms"])
        args.output.write_text(json.dumps(result, indent=2), "utf8")
    finally:
        for obj in ("eplog", "watch", "ideas", "ledger", "missed"):
            close = getattr(getattr(eng, obj, None), "close", None)
            if close:
                close()
        rig.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("output", type=Path)
    parser.add_argument("--repeat", type=int, default=4)
    parser.add_argument("--profile", action="store_true")
    parser.add_argument("--source", type=Path, help="Earlier project root containing apex/")
    args = parser.parse_args()
    for key in list(os.environ):
        if key.startswith("APEX_"):
            del os.environ[key]
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
        os.environ.update(APEX_DATA=folder, APEX_RESEARCH=folder, APEX_SUMMIT_DIR=folder,
                          APEX_PORT="32676", PYTEST_CURRENT_TEST="burst", OMP_NUM_THREADS="1",
                          OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1")
        import run_apex
        run_apex.live_policy_defaults(os.environ)
        if args.source:
            sys.path.insert(0, str(args.source.resolve()))
        run(args)

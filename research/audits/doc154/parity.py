"""Compare peer metrics, position independence and a whole panel write to an earlier source tree."""
import argparse
import copy
import hashlib
import importlib.util
import json
import os
from pathlib import Path
from statistics import median
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))


def previous(root, name):
    spec = importlib.util.spec_from_file_location("apex.engine._prior_" + name,
                                                  root / "apex" / "engine" / (name + ".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def run(args, folder):
    from apex.engine import conductor, indpanel, paper, weather4
    old = previous(args.source, "weather4")
    writer = previous(args.source, "indpanel")
    ledger = json.loads((ROOT / "data/paper/2026-12-18.json").read_bytes())
    books = {k: paper.Book.from_json(v) for k, v in ledger.items()}
    panel = indpanel._clean(indpanel.shadow_view(books, "conductor", {}, now_s=1.))
    path = Path(folder) / "panel.json"
    results = {"before": [], "after": []}
    payload = None
    for n in range(16):
        for label, mod in [("before", writer), ("after", indpanel)][::(-1 if n % 2 else 1)]:
            start = time.perf_counter_ns()
            assert mod.write_json(str(path), panel)
            ms = (time.perf_counter_ns() - start) / 1e6
            if n:
                results[label].append(round(ms, 4))
            raw = path.read_bytes()
            if payload is None:
                payload = raw
            assert raw == payload
    copied = checks = 0
    ctx = {"_books": books, "_step_cache": {}, "by_key": {}}
    for i, b in enumerate(books.values()):
        b.pos = None
        for tr in b.trades:
            if tr.get("weather_trig"):
                new = conductor._copy_position(tr)
                assert new == copy.deepcopy(tr) and new["weather_trig"] is not tr["weather_trig"]
                copied += 1
        if b.trades and i % 3 == 0:
            b.pos = b.trades.pop()
            ctx["by_key"][b.pos["key"]] = dict(ltp=b.pos["entry"] + (1 if i % 2 else -1))
    def compare():
        nonlocal checks
        for side in (1, -1):
            for b in books.values():
                x, y = {}, {}
                for target, mod in [(x, old), (y, weather4)]:
                    mod._p_books(target, ctx, side, {}, b, {}, {}, 25000, 1798000000.)
                assert x == y, (side, b.name, x, y)
                checks += 1
    compare()
    for b in books.values():
        if b.pos:
            b.trades.append(b.pos)
            b.pos = None
    compare()
    res = dict(peer_checks=checks, independent_copies=copied, panel_rows=len(panel["rows"]),
               panel_bytes=len(payload), panel_sha256=hashlib.sha256(payload).hexdigest(),
               panel_median_ms={k: median(v) for k,v in results.items()}, samples_ms=results)
    args.output.write_text(json.dumps(res, indent=2), "utf8")
    print({k:v for k,v in res.items() if k != "samples_ms"})


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("output", type=Path)
    parser.add_argument("--source", type=Path, required=True)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
        os.environ.update(APEX_DATA=folder, APEX_RESEARCH=folder, APEX_SUMMIT_DIR=folder)
        run(args, folder)

"""Compare the market and flow modules against a trusted, pre-change pair of files."""
import importlib.util
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from apex.engine import flow, market
from apex.table import ROW_DTYPE


def saved(directory, name):
    path = directory / (name + ".py")
    spec = importlib.util.spec_from_file_location("apex.engine._prior_" + name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def compare(directory):
    before, after = saved(directory, "market").Market(), market.Market()
    before.mid_rows = after.mid_rows = (0, 4)
    old = saved(directory, "flow").Flow(before.n)
    new = flow.Flow(after.n)
    rng = np.random.default_rng(153)
    rows = np.zeros(before.n, ROW_DTYPE)
    now = 1797805000.0
    horizons = (0, .05, .15, 1, 5, 10, 60, 300)
    steps = 740

    for j in range(steps):
        dt = float(rng.choice([.04, .1, .13, .21, 1.3]))
        now += dt
        rows["ltp"] = rng.normal(120., 5, before.n)
        rows["bid"] = rows["ltp"] - 1
        rows["ask"] = rows["ltp"] + 1.2
        rows["bid"][0] = 0 if j % 3 == 0 else 118.
        rows["ask"][4] = 180 if j % 5 == 0 else 123.
        rows["ttq"] += rng.integers(0, 40, before.n)
        rows["ltp"][2] = np.nan
        for field in ("tbq", "tsq", "bqty", "aqty", "aq", "bq", "ao", "bo"):
            rows[field] = rng.integers(0, 1000, rows[field].shape)
        rows["depth_ns"] = (now - rng.choice([.5, 1, 3, 4], before.n)) * 1e9
        rows["depth_ns"][::11] = 0
        rows["bq"][3::7, 0] = np.nan

        before.push(rows, now)
        after.push(rows, now)
        old.update(before, dt)
        new.update(after, dt)
        assert after.snap.tobytes() == before.snap.tobytes(), j
        for seconds in horizons:
            assert before.ago(seconds) == after.ago(seconds), (j, seconds)
        for name, value in vars(old).items():
            if isinstance(value, np.ndarray):
                same = np.array_equal(value, vars(new)[name], equal_nan=value.dtype.kind == "f")
                assert same, (j, name)

    for name, value in vars(before).items():
        if isinstance(value, np.ndarray) and value.dtype.kind == "f":
            assert np.array_equal(value, vars(after)[name], equal_nan=True), name
    count = sum(isinstance(v, np.ndarray) for v in vars(old).values())
    print(f"Matched {steps} steps, {before.n} instruments, {count} flow arrays, "
          f"ring wrap and {steps * len(horizons)} lookbacks")


if __name__ == "__main__":
    compare(Path(sys.argv[1]))

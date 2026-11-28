"""the finalists chosen by the four-year evidence, through arena.evaluate once each (found, judged, window)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pandas as pd
import port, arena

if __name__ == "__main__":
    for spec in sys.argv[1:]:
        name, path, types = spec.split("=")
        dt = tuple(types.split("+"))
        R = arena.evaluate(path, name=name, splits=("found", "judged", "window"), day_types=dt,
                           save=os.path.join(port.HERE, f"final_trades_{name}.parquet"))
        arena.report(R)
        arena.record(port.THEME, f"final_{name}", R, note="finalist chosen on the pre-holdout four-year port; unchanged generator; evaluated once")
        R.to_csv(os.path.join(port.HERE, f"final_{name}.csv"), index=False)
        print(flush=True)

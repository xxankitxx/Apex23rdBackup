"""Independent ledger reconciliation and paired Brier differences, by whole session."""
import csv
from collections import defaultdict
import json
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
MODEL = HERE.parents[2]/"apex/engine/summit_odds.json"


def read(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def paired(rows):
    trades = defaultdict(list)
    for r in rows:
        y, old, new = (float(r[k]) for k in ("y","old","p"))
        trades[r["id"]].append([(old-y)**2, (new-y)**2])
    daily = defaultdict(lambda: np.zeros(3))
    for key, marks in trades.items():
        daily[key.split("/")[0]] += np.r_[np.mean(marks,axis=0),1.]
    a = np.array(list(daily.values()))
    rng = np.random.default_rng(152)
    sample = a[rng.integers(0,len(a),size=(10000,len(a)))].sum(axis=1)
    delta = (sample[:,1]-sample[:,0])/sample[:,2]
    old,new,n = a.sum(axis=0)
    return dict(trades=len(trades),days=len(daily),marks=len(rows),
                old=round(old/n,5),new=round(new/n,5),change=round((new-old)/n,5),
                paired_90pct=np.round(np.percentile(delta,[5,95]),5).tolist())


if __name__=="__main__":
    table=json.loads(MODEL.read_bytes())
    ledger={r["day"]+"/"+r["n"]:r for r in read(HERE.parent/"doc150/results/trades.csv")
            if r["account"]=="trial_plan_pressure" and r["status"]=="scored"}
    assert len(ledger)==table["n"]==237
    for t in ledger.values():
        pnl=(float(t["touch_exit"])-float(t["touch_entry"]))*int(t["touch_qty"])-float(t["touch_charges"])
        assert abs(pnl-float(t["touch_pnl"]))<.02
        assert abs(float(t["touch_entry"])-float(t["ask"]))<.001
    rows=read(HERE/"walk_forward.csv")
    seen=set()
    for r in rows:
        t=ledger[r["id"]]
        assert int(r["y"])==(float(t["touch_pnl"])>0)
        assert t["source"]==r["src"] and t["day"]==r["day"]
        assert 60<=int(r["sec"])<=1800 and float(t["tin"])+int(r["sec"])<float(t["tout"])
        assert (r["id"],r["sec"]) not in seen
        seen.add((r["id"],r["sec"]))
    common=[r for r in rows if r["old"]]
    result=dict(common=paired(common),at_60s=paired([r for r in common if r["sec"]=="60"]),
                december=paired([r for r in common if r["day"]>="2026-12-01"]))
    assert result["common"]["new"]==table["proof"]["new_common"]
    assert result["common"]["old"]==table["proof"]["old_common"]
    print(json.dumps(result,indent=2))
    (HERE/"paired.json").write_text(json.dumps(result,indent=2),"utf8")

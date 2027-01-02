"""Fixed-seed stress cases for the after-close estimator. No market input."""
from pathlib import Path
import json
from hashlib import sha256
from random import Random
from collections import Counter
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from apex.conductor import evolution_model257 as model


def run():
    seed=257
    random=Random(seed)
    out=ROOT/"docs"/"evidence257"
    result=dict(command="py -3.13 -B tests/learning_checks257.py",seed=seed,
                policySHA256=sha256((out/"learning-policy.md").read_bytes()).hexdigest(),
                explanation="Generated observations only. Simulated coverage assumes independent Normal day means with SD 4 percentage points. Decisions use the fixed production screens. No market inference.",
                critical={},stress={})
    for days in (5,15,30):
        hits=0
        for _ in range(1000):
            # Two identical values do not create a second independent day.
            sample=[dict(ret=x,day=str(i).zfill(2),complete=True,high=max(x,0),low=min(x,0))
                    for i in range(days) for x in [random.gauss(2,4)] for j in range(3)]
            fit=model.fit(sample)
            hits+=int(fit["lower"]<=2<=fit["upper"])
        result["critical"][days]=dict(t=model.critical(days),containsTruth=hits,draws=1000)
    for mean in (-5,0,5):
        for label in ("all marks","one mark missing per path","28 marks out of 36",
                      "one missing endpoint","four missing endpoints","adverse tail missing"):
            count=Counter()
            for _ in range(300):
                rows=[]
                for i in range(20):
                    v=random.gauss(mean,2)
                    for j in range(2):
                        r=v+random.gauss(0,1)
                        rows.append(dict(ret=r,day=str(i).zfill(2),marks=36,complete=True,
                                         high=max(0,r),low=min(0,r)))
                if label=="one mark missing per path":
                    for s in rows:s.update(complete=False,marks=35)
                elif label=="28 marks out of 36":
                    for s in rows:s.update(complete=False,marks=28)
                elif label.endswith(("endpoint","endpoints","missing")):
                    omit=sorted(rows,key=lambda s:s["ret"])[:4] if label.startswith("adverse") else rows[:1 if label.startswith("one") else 4]
                    for s in omit:s.update(ret=None,high=None,low=None,complete=False,marks=35)
                count[model.fit(rows)["action"]]+=1
            result["stress"][str(mean)+" / "+label]=dict(count)
    print(json.dumps(result["critical"]))
    print(json.dumps(result["stress"]))
    (out/"learning-checks.json").write_text(json.dumps(result,indent=2,allow_nan=False)+"\n",encoding="utf8")


if __name__=="__main__":
    run()

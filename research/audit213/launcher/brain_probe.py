"""Audit 213 (launcher): does the Forecast Lab's saved model (fitted by the system Python on 24 Dec) load and give the
same numbers under the .venv? Read-only on data/forecast_lab/brain.joblib."""
import json, os, sys, warnings
sys.path.insert(0, r"D:\ApexOptions")
import numpy as np
out = {"python": sys.executable}
warnings.simplefilter("always")
with warnings.catch_warnings(record=True) as w:
    warnings.simplefilter("always")
    import joblib, sklearn
    out["versions"] = {"numpy": np.__version__, "sklearn": sklearn.__version__, "joblib": joblib.__version__}
    from apex.forecast_lab import brain as B
    b = B.Brain(r"D:\ApexOptions\data\forecast_lab\brain.joblib")
    out["ok"], out["why"] = b.ok, b.why
    if b.ok:
        rng = np.random.default_rng(7)
        xs = rng.normal(size=(200, len(B.FEATS)))
        res = []
        for i in range(200):
            x = b.med + xs[i] * b.sd
            try:
                d = b.drift(x)
                res.append([np.asarray(p, float).tolist() for p in d] + [np.asarray(b.vol(x, 1.0), float).tolist()])
            except Exception as e:
                res.append(f"{type(e).__name__}: {e}")
        out["res"] = res
out["warnings"] = sorted({f"{x.category.__name__}: {str(x.message)[:230]}" for x in w})
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), sys.argv[1]), "w"), indent=0)
print(out["python"], out["versions"], "ok", out["ok"], out["why"], "| warnings:", len(out["warnings"]))
for x in out["warnings"][:6]:
    print("   ", x)

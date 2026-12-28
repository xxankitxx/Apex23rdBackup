"""launcher_v: load the Forecast Lab's saved model under the running Python and print the warnings. Read-only."""
import os, sys, warnings
os.environ.update(APEX_PORT="9497", APEX_DATA=os.path.join(os.path.dirname(os.path.abspath(__file__)), "data_tmp"), APEX_LAUNCH_MODE="check")
sys.path.insert(0, r"D:\ApexOptions")
with warnings.catch_warnings(record=True) as w:
    warnings.simplefilter("always")
    import joblib, sklearn
    obj = joblib.load(r"D:\ApexOptions\data\forecast_lab\brain.joblib")
print(sys.executable.replace(os.environ.get("USERNAME", "\0"), "x"), "scikit-learn", sklearn.__version__, type(obj).__name__, "warnings:", len(w))
for x in sorted({f"{i.category.__name__}: {str(i.message)[:140]}" for i in w}):
    print("   ", x)

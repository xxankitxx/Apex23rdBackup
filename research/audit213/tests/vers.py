import importlib.metadata as m, sys
names = ["numpy","scipy","pandas","scikit-learn","joblib","fastapi","uvicorn","starlette","breeze-connect","python-engineio","python-socketio","websockets","websocket-client","requests","orjson","psutil","pydantic","pygame","lightgbm","xgboost","numba","pytest"]
out = {}
for n in names:
    try: out[n] = m.version(n)
    except Exception: out[n] = "-"
print(sys.version.split()[0], "|".join(f"{k}={v}" for k, v in out.items()))

import importlib.metadata as m, sys
names = ["numpy","scipy","pandas","scikit-learn","python-engineio","python-socketio","websockets","fastapi","uvicorn","orjson","psutil","pytest","httpx"]
out = []
for n in names:
    try: out.append(f"{n} {m.version(n)}")
    except Exception: out.append(f"{n} -")
print(sys.version.split()[0], "|", "; ".join(out))

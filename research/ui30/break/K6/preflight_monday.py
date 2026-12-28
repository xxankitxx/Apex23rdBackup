"""K6 part 2: the offline half of Monday's preflight, for 28, 29 and 31 December, on a COPY of data/learning and the last
paper days. Reads no credential, opens no feed and starts no engine: config.validate, summit_preflight, summit_preflight_shape,
dashboard_check. Usage: preflight_monday.py SCRATCH"""
import os, pathlib, shutil, sys
SP = pathlib.Path(sys.argv[1]) / "k6/preflight"; R = pathlib.Path("D:/ApexOptions")
for d in ("learning", "paper", "logs"): (SP / d).mkdir(parents=True, exist_ok=True)
for f in (R / "data/learning").glob("*.json"): shutil.copy2(f, SP / "learning" / f.name)
for d in ("2026-12-23", "2026-12-24"): shutil.copy2(R / f"data/paper/{d}.json", SP / "paper" / f"{d}.json")
for f in list((R / "data/paper").glob("*.json")):
    if not f.name[:2] == "20" and f.stat().st_size < 5e6: shutil.copy2(f, SP / "paper" / f.name)
for n in ("instruments.json", "chain_latest.json"):
    if (R / "data" / n).exists(): shutil.copy2(R / "data" / n, SP / n)
if (R / "data/summit").is_dir(): shutil.copytree(R / "data/summit", SP / "summit", dirs_exist_ok=True)
os.environ.update(APEX_DATA=str(SP), APEX_PORT="9466", APEX_SUMMIT_LIVE="entry_plan_pressure"); sys.path.insert(0, str(R)); os.chdir(R)   # APEX_SUMMIT_LIVE as run_apex.py sets it
import run_apex
from apex import config
print("data folder", config.DATA_DIR)
print("validate:", list(config.validate()))
print("dashboard_check:", run_apex.dashboard_check(config, runtime=False))
for day in ("2026-12-28", "2026-12-29", "2026-12-31"):
    for name in ("summit_preflight", "summit_preflight_shape"):
        try: getattr(run_apex, name)(day); print(day, name, "PASS")
        except Exception as e: print(day, name, "FAIL", type(e).__name__, e)
    print("   ", day, "trading day", config.is_trading_day(__import__("datetime").date.fromisoformat(day)), "live books", config.live_books(day), "live fixes", config.live_fixes(day))

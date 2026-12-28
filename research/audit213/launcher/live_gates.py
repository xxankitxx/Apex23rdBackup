"""Audit 213 (launcher): the checks `run_apex.py live` makes BEFORE it starts any process, run exactly as main() does,
and nothing after them (supervise() is never called). Read-only."""
import os, sys
ROOT = r"D:\ApexOptions"
sys.path.insert(0, ROOT)
os.chdir(ROOT)
import run_apex as R
R.live_policy_defaults(os.environ)
os.environ["APEX_DATA"] = R.data_dir_for("live")
print("python:", sys.executable)
print("live_policy_gate ->", R.live_policy_gate(os.environ))
print("config_gate ->", R.config_gate())
from apex import config
print("dashboard_check(runtime=False) ->", R.dashboard_check(config, runtime=False))
print("dashboard_check(runtime=True) ->", R.dashboard_check(config))
print("trading day:", config.is_trading_day(config.now_ist().date()), "| port in this probe:", config.PORT)
from apex import companions as C
now = config.now_ist().replace(hour=9, minute=0, second=0, microsecond=0)
close_at = C.close_time(config, now.date())
print("start at 09:00 -> auto close armed:", C.auto_close_wanted("live", False) and now < close_at, "| close", close_at.strftime("%H:%M"),
      "| launcher ends", (close_at.timestamp() + C.AUTO_CLOSE_AFTER_S - close_at.timestamp()) / 60, "min later | helpers wanted:", C.wanted("live", None))
print("spawn flags: feed", R.spawn_flags("apex.feed_breeze", "live"), "engine", R.spawn_flags("apex.engine_main", "live"), "gateway", R.spawn_flags("apex.gateway", "live"))
env = R.child_env("live")
print("child env:", {k: env.get(k) for k in ("APEX_SUMMIT_LIVE", "APEX_LAUNCH_MODE", "APEX_DATA", "OMP_NUM_THREADS", "PYTHONUTF8", "PYTHONNOUSERSITE", "APEX_SHADOW24", "APEX_THREAD_BOOST", "APEX_HELPERS", "APEX_AUTO_CLOSE", "APEX_PORT")})

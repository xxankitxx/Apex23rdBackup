"""Audit 213 (launcher): what happens to a child started through the .venv python.exe (a redirector that starts the
real interpreter) on Ctrl+C and on terminate(), against the system interpreter. Runs in its OWN hidden console, so the
Ctrl+C reaches only this script and the children it started. Every child ends by itself within 12 s."""
import ctypes, json, os, subprocess, sys, time
import psutil
HERE = os.path.dirname(os.path.abspath(__file__))
exe, tag = sys.argv[1], sys.argv[2]
k = ctypes.windll.kernel32
k.SetConsoleCtrlHandler(None, False)                 # make sure Ctrl+C is not switched off for this console group
hb = os.path.join(HERE, f"ctrlc_{tag}_child.txt")
pr = os.path.join(HERE, f"ctrlc_{tag}_prio.txt")
for f in (hb, pr):
    if os.path.exists(f):
        os.remove(f)
child = ("import signal, time, os\n"
         "signal.signal(signal.SIGINT, signal.SIG_IGN)\n"      # as apex.engine_main and apex.feed_breeze do
         f"p = r'{hb}'\n"
         "t0 = time.time()\n"
         "while time.time() - t0 < 12:\n"
         "    open(p, 'w').write(f'{os.getpid()} {time.time()}')\n"
         "    time.sleep(0.2)\n")
res = {"exe": exe}
try:
    q = subprocess.Popen([exe, "-c", f"import psutil,os; open(r'{pr}','w').write(f'{{os.getpid()}} {{psutil.Process().nice()!r}}')"],
                         creationflags=subprocess.ABOVE_NORMAL_PRIORITY_CLASS)
    time.sleep(0.3)
    try:
        res["popen_priority_with_ABOVE_NORMAL_flag"] = repr(psutil.Process(q.pid).nice())
    except Exception as e:
        res["popen_priority_with_ABOVE_NORMAL_flag"] = type(e).__name__
    q.wait(timeout=20)
    pid_s, prio = open(pr).read().split(" ", 1)
    res["real_interpreter_priority"] = prio
    res["real_interpreter_is_popen_pid"] = int(pid_s) == q.pid
except Exception as e:
    res["priority_probe_error"] = f"{type(e).__name__}: {e}"
p = subprocess.Popen([exe, "-c", child])
time.sleep(3)
res["popen_pid"] = p.pid
res["popen_name"] = psutil.Process(p.pid).name()
res["children_of_popen"] = [(c.pid, c.name(), c.exe()) for c in psutil.Process(p.pid).children(recursive=True)]
got = False
try:
    k.GenerateConsoleCtrlEvent(0, 0)                 # CTRL_C_EVENT to every process attached to THIS console
    time.sleep(3)
except KeyboardInterrupt:
    got = True
    try:
        time.sleep(3)
    except KeyboardInterrupt:
        pass
res["driver_got_ctrl_c"] = got
res["popen_alive_after_ctrl_c"] = p.poll() is None
res["popen_returncode_after_ctrl_c"] = p.poll()
real_pid, stamp = open(hb).read().split()
real_pid = int(real_pid)
res["real_pid"] = real_pid
res["real_alive_after_ctrl_c"] = psutil.pid_exists(real_pid)
res["real_heartbeat_age_s_after_ctrl_c"] = round(time.time() - float(stamp), 2)
p.terminate()                                        # what the supervisor does to a hung engine and to the gateway
time.sleep(2)
res["popen_alive_after_terminate"] = p.poll() is None
res["real_alive_after_terminate"] = psutil.pid_exists(real_pid)
json.dump(res, open(os.path.join(HERE, f"ctrlc_{tag}.json"), "w"), indent=1)

import os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
si = subprocess.STARTUPINFO(); si.dwFlags |= subprocess.STARTF_USESHOWWINDOW; si.wShowWindow = 0
for exe, tag in ((sys.executable, "system"), (r"D:\ApexOptions\.venv\Scripts\python.exe", "venv")):
    p = subprocess.Popen([sys.executable, "-B", os.path.join(HERE, "ctrlc_driver.py"), exe, tag],
                         creationflags=subprocess.CREATE_NEW_CONSOLE, startupinfo=si, cwd=HERE)
    try:
        print(tag, "driver exit", p.wait(timeout=60))
    except subprocess.TimeoutExpired:
        p.kill(); print(tag, "driver timed out, killed")
    f = os.path.join(HERE, f"ctrlc_{tag}.json")
    print(open(f).read() if os.path.exists(f) else "no result file")

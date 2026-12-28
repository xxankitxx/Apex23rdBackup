"""Audit 213 (launcher): the engine hands work to apex.engine.indworker and apex.breadth_live through a stdin pipe.
Does a pipe reach the real interpreter behind the .venv redirector, and does the child see the end of the pipe when
the parent closes it (their "parent has gone" signal)?"""
import os, pickle, subprocess, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
for tag, exe in (("system", sys.executable), ("venv", r"D:\ApexOptions\.venv\Scripts\python.exe")):
    out = os.path.join(HERE, f"pipe_{tag}.txt")
    if os.path.exists(out):
        os.remove(out)
    code = ("import sys, pickle, os, time\n"
            "n = 0\n"
            "while True:\n"
            "    head = sys.stdin.buffer.read(4)\n"
            "    if len(head) < 4: break\n"
            "    job = pickle.loads(sys.stdin.buffer.read(int.from_bytes(head, 'little')))\n"
            "    n += len(job)\n"
            f"open(r'{out}', 'w').write(f'{{os.getpid()}} jobs_bytes={{n}} saw_end_of_pipe')\n")
    p = subprocess.Popen([exe, "-c", code], stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                         creationflags=subprocess.CREATE_NO_WINDOW | subprocess.BELOW_NORMAL_PRIORITY_CLASS)
    total = 0
    for i in range(50):
        blob = pickle.dumps(bytes(200000), protocol=pickle.HIGHEST_PROTOCOL)
        p.stdin.write(len(blob).to_bytes(4, "little") + blob); p.stdin.flush(); total += 200000
    p.stdin.close()
    try:
        rc = p.wait(timeout=20)
    except subprocess.TimeoutExpired:
        p.kill(); rc = "killed after 20 s: the child never saw the end of the pipe"
    print(tag, "| exit", rc, "| sent", total, "|", open(out).read() if os.path.exists(out) else "no result file")

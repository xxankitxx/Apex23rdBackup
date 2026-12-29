"""Generated entries under two concurrent CPU-only threads. No real market sources."""
from pathlib import Path
import sys
import threading
import zlib
import psutil
from entry243 import run


def load(done):
    block=bytes(range(256))*4096
    while not done.is_set():
        zlib.crc32(block)


if __name__=='__main__':
    if not __debug__:raise SystemExit("Enable assertions")
    psutil.Process().nice(psutil.BELOW_NORMAL_PRIORITY_CLASS)
    stop=threading.Event()
    workers=[threading.Thread(target=load,args=(stop,)) for _ in range(2)]
    try:
        for t in workers:t.start()
        run(Path(sys.argv[1]).resolve(),Path(sys.argv[2]),8,['before','after'],True)
    finally:
        stop.set()
        for t in workers:
            if t.ident is not None:t.join()

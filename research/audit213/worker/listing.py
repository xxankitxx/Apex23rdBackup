"""Listing of data/ and logs/ (names, sizes, mtimes). Read-only. usage: listing.py out.tsv"""
import os, sys, time
ROOT = r"D:\ApexOptions"
out = sys.argv[1]
n = 0
t0 = time.time()
with open(out, "w", encoding="utf-8") as f:
    for top in ("data", "logs"):
        for base, dirs, files in os.walk(os.path.join(ROOT, top)):
            rel = os.path.relpath(base, ROOT).replace("\\", "/")
            f.write(f"D\t{rel}\t0\t0\n")
            for name in files:
                p = os.path.join(base, name)
                try:
                    st = os.stat(p)
                    f.write(f"F\t{rel}/{name}\t{st.st_size}\t{st.st_mtime_ns}\n")
                except OSError as e:
                    f.write(f"E\t{rel}/{name}\t{e}\t0\n")
                n += 1
print(n, "files", round(time.time() - t0, 1), "s wall")

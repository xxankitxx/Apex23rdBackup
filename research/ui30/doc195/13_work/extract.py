"""One pass over a day's saved record: the few fields my part needs, one short line a row.
   py -3.13 extract.py 23        writes ex_23.csv.gz beside this file"""
import os
os.environ.update(OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1")
import ctypes
ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)
import csv, gzip, json, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
dd = sys.argv[1]
t0 = time.time()
V = "fut watch_s gaps candidates sup_level sup_held sup_failed sup_stalled sup_strength sup_found sup_last res_level res_held res_failed res_stalled res_strength res_found res_last balance balance_30s balance_5m room_status room_level premiums_tested tests covered".split()
head = ["at", "received", "bytes", "held", "halted", "guard", "q", "points", "votes", *V, "rec_hard", "rec_soft", "rec_why", "reconnects", "fgaps", "backlog", "dropped", "perr", "state",
        "s_t", "s_sup", "s_res", "skipped", "gaps_seen", "age_rejected", "reordered", "worker"]
n = 0
with open(f"D:/ApexOptions/data/evidence/2026-12-{dd}.jsonl", "rb") as f, gzip.open(os.path.join(HERE, f"ex_{dd}.csv.gz"), "wt", newline="") as g:
    w = csv.writer(g)
    w.writerow(head)
    for line in f:
        r = json.loads(line)
        n += 1
        d = r["detail"][4]
        vs = r.get("votes")
        v = (vs[4] if vs else None) or {}
        rc = r.get("recovery") or {}
        st = r.get("stream") or [None, None, None]
        rr = r.get("recorder") or {}
        lv = r.get("levels") or [None, None, None]
        w.writerow([r["at"], r.get("received"), len(line), int(bool(r.get("trade"))), int(bool(r.get("halted"))), r.get("guard"), d[1], d[3], int(bool(vs)),
                    *[v.get(k) for k in V], rc.get("hard"), rc.get("soft"), rc.get("why"), st[0], st[1], rr.get("backlog"), rr.get("dropped"), rr.get("packetErrors"), rr.get("state"),
                    lv[0], lv[1] if len(lv) > 1 else None, lv[2] if len(lv) > 2 else None, r.get("skipped"), r.get("gaps"), r.get("ageRejected"), r.get("reordered"), r.get("worker")])
print(dd, n, "rows", round(time.time() - t0, 1), "s")

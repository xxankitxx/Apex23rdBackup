"""How far ahead of the laptop's clock was the exchange second of each futures trade at the moment its packet arrived?
   (The half-second grid of ahead.py is too coarse to say 'under 2 s'.)   py -3.13 -B lead.py FOLDER_OF_PACKET_EXTRACTS"""
import json, os, sys
from datetime import datetime
for dd in ("23", "24"):
    h, best, over, n, first, ahead = None, -9.0, 0, 0, None, 0
    for line in open(os.path.join(sys.argv[1], f"fut_2026-12-{dd}.jsonl"), encoding="utf-8"):
        if line[:4] != '["p"': continue
        r = json.loads(line); got, stamp = r[1], float(r[6])
        if stamp % 86400 < 3.75 * 3600: continue              # before 09:15
        n += 1; lead = stamp - got; ahead += lead > 0
        if lead > best: best, when = lead, got
        if lead > 2: over += 1; first = first or got
    t = lambda x: datetime.fromtimestamp(x).strftime("%H:%M:%S")
    print(dd, "Dec: packets", n, "| stamped ahead of the laptop", ahead, "| furthest ahead", round(best, 3), "s at", t(when), "| more than 2 s ahead", over, "first", first and t(first))

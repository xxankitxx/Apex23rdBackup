"""Independent count of futures chart restarts from the half-second prices alone (no chart code): is 1,881 a coincidence?"""
import json, sys
for dd in ("23", "24"):
    at = json.load(open(f"fut_{dd}.json"))["at"]
    for step in (2, 1):
        rows = [(k, at[k]) for k in range(0, len(at), step) if at[k]]
        silent = late = fresh_runs = unread = 0; chart = None; hold = False; ahead = 0
        base = 33300
        for k, g in rows:
            pub = base + k / 2 + .25
            ago, age = g[5], g[6]
            stamp = round(pub - ago)                 # the exchange second, as published
            ok = 0 <= age <= 5 and 0 <= ago <= 5 and pub - stamp >= 0 and pub - stamp <= 5
            if not ok:
                unread += 1; ahead += pub < stamp or ago < 0
                if chart is not None: hold = True
                continue
            now = int(pub) - (int(pub) - stamp)      # observe() is called with the trade's own second
            if chart is not None and now < chart: late += 1; chart = now; hold = False; continue
            if chart is not None and (hold or now - chart > 5): silent += 1; hold = False; chart = max(now, chart); continue
            chart = now if chart is None else max(chart, now)
        print(dd, "Dec, one publication every", step / 2, "s:", len(rows), "publications | no usable futures price", unread, "(stamp ahead", ahead, ") | erased by a late print", late, "| started again after a silence", silent)

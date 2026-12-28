"""Why was there no tested level on the futures chart at a given moment? Answered from the saved day's record alone.
     py -3.13 -B why_no_level.py data/evidence/2026-12-29.jsonl 11:06:58 [more times]
Needs a record written with doc195_13.patch; on an older file it says what is missing. Reads only."""
import json, sys
from datetime import datetime, timedelta, timezone
IST = timezone(timedelta(hours=5, minutes=30))
hms = lambda t: datetime.fromtimestamp(t, IST).strftime("%H:%M:%S")
WORDS = {"late print": "a price stamped {by} s earlier than the last one arrived and wiped the chart",
         "no trade": "no futures trade for {by} s", "stamp ahead": "the exchange's time was {by} s ahead of the laptop's clock",
         "quote silent": "no futures quote for {by} s", "no quote age": "the futures quote came without an age (one landed while the engine was reading its table, or none had come yet)",
         "recorder started": "the recorder had just started",
         "new session": "a new session began", "expiry changed": "the expiry changed", "reconnect": "the feed reconnected",
         "no publication": "the engine published nothing for a while", "paused": "the scores were paused",
         "clock went back": "the laptop's clock went back", "market shut or data late": "the data was late or the market shut"}
def words(e):
    by = e.get("by"); s = WORDS.get(e["why"], e["why"])
    s = s.replace("{by} s ", "" if by is None else f"{by:g} s ").replace("{by} s", "some seconds" if by is None else f"{by:g} s")
    return s + (f" ({e['cause']})" if e.get("cause") else "")
def answer(file, times):
    left = sorted(times); events, sums, seen, out, told = [], {}, None, [], False
    def close(at):                                  # the last breakdown at or before the moment
        o = [f"{at}  "]
        if not seen: return o[0] + "no reading saved up to then."
        t, v = seen; e = events[-1] if events else None
        if v.get("fut") is None: o.append("No usable futures price. ")
        elif v.get("sup_level") or v.get("res_level"):
            return o[0] + f"There was one: support {v.get('sup_level')}, resistance {v.get('res_level')}, chart watched {v['watch_s']:g} s."
        else: o.append(f"No tested level: the chart had been watched for {v['watch_s']:g} s, with {v.get('candidates', 0):g} untested levels in sight. ")
        if e is None: return "".join(o) + ("The file does not say why (written before this record existed)." if not told else "Nothing had happened to it.")
        how = {"erased": "It lost everything", "restarted": "Its open visits were dropped", "started": "It began"}[e["kind"]]
        o.append(f"{how} at {hms(e['new'][0])}: {words(e)}")
        if e["kind"] != "started": o.append(f", after {e['watched']:g} s of watching; tested levels lost {e['lost']}, kept {e.get('kept', 0)}")
        m = sums.get(at[:5])
        o.append(". ")
        if m: o.append("In that minute: " + ", ".join(f"{n} x {k}" for k, n in (m.get("FUT") or {"no loss": 0}).items()) +
                       f"; {sum((m.get('noFuture') or {}).values())} of {m['publications']} publications had no usable futures price.")
        return "".join(o)
    rows = []
    for line in open(file, encoding="utf-8"):
        if '"votes"' not in line and '"resets"' not in line and '"resetSums"' not in line: continue
        r = json.loads(line); told = told or "rules" in r and "resets" in r
        rows.append((hms(r["at"]), [e for e in r.get("resets", []) if e["chart"] == "FUT"], r["votes"][4] if r.get("votes") else None, r["at"]))
        for m in r.get("resetSums", []): sums[m["minute"]] = m
    for at in left:
        events.clear(); seen = None
        for h, es, v, t in rows:
            if h > at: break
            events.extend(es)
            if v is not None and "watch_s" in v or v is not None and v.get("fut") is None and "scope" in v: seen = (t, v)
        print(close(at))
if __name__ == "__main__":
    answer(sys.argv[1], [x if len(x) == 8 else x + ":59" for x in sys.argv[2:]])

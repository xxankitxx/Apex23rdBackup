# voice.mode, headline and the two book rows in my recorded publications (24 Dec, 15:24 to 15:46) and the rig's afternoon
import gzip, json, glob, re, sys
base = sys.argv[1]; last = None; state = {}
def merge(a, b):                       # the tape's difference form: dict = change, list [0, x] = whole
    return b
for f in sorted(glob.glob(base + "/*.gz")):
    for l in gzip.open(f, "rt", encoding="utf-8"):
        if '"voice"' not in l: continue
        try: o = json.loads(l)
        except ValueError: continue
        s = o.get("s"); s = s[1] if isinstance(s, list) and len(s) > 1 else s
        if not isinstance(s, dict): continue
        v = s.get("voice")
        if isinstance(v, list) and len(v) > 1: v = v[1]
        if not isinstance(v, dict): continue
        state.update({k: x for k, x in v.items()})
        books = state.get("books")
        row = "%s | %s | books %s | waits %s | until %s" % (state.get("mode"), state.get("headline"),
              json.dumps([(b.get("book"), b.get("state"), (b.get("text") or "")[:60]) for b in books]) if isinstance(books, list) else type(books).__name__, len(state.get("waits") or []) if isinstance(state.get("waits"), list) else state.get("waits"), state.get("buys_until"))
        k = re.sub(r"\d[\d.,]*", "#", row)
        if k != last: print(f[-7:-3], s.get("now") or "", row[:420]); last = k

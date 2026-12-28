"""Makes the edits of engine_main.py from the ORIGINAL each time, in two separate copies, so each can be taken alone:
  new/engine_main.py            A: one write a step, and the file that says what became of each break
  new_restart/engine_main.py    A + B: a restart inside the day keeps every option's own levels
Bytes are used so the file's own line ends stay."""
import os
def sub(b, a, c):
    a, c = a.replace("\n", "\r\n").encode(), c.replace("\n", "\r\n").encode()
    assert b.count(a) == 1, (b.count(a), a[:80]); return b.replace(a, c)
b = open("orig/engine_main.py", "rb").read()
# A1: a helper beside _append_jsonl, which is left as it is (three tests put a two-argument stand-in in its place)
b = sub(b, '''def _pos_finite(x):
''', '''def _append_rows(path, recs):
    """Append several JSON lines in ONE write; never raises (25 Dec: each open and close is on the trading thread)."""
    try:
        with open(path, "a", encoding="utf-8") as f:
            f.write("".join(json.dumps(clean(r), default=str) + "\\n" for r in recs))
    except Exception:
        pass


def _pos_finite(x):
''')
# A2: collect the step's records, follow each written break, write once
b = sub(b, '''        for o in ctx["options"]:
            if not o.get("ltp") or o.get("age", 9e9) > 5.0:
                continue
            for e in self.strike_lv.add(''', '''        rows = []                                    # 25 Dec (docs/195 5.1): one write a step, it was one for each break
        for o in ctx["options"]:
            if not o.get("ltp") or o.get("age", 9e9) > 5.0:
                continue
            for e in self.strike_lv.add(''')
b = sub(b, '''                    _append_jsonl(os.path.join(config.PAPER_DIR, f"strikes_{self.day}.jsonl"), rec)
''', '''                    rows.append(rec)
                    self.strike_lv.follow(e)         # did it stay beyond the level, or come back?
''')
b = sub(b, '''                        br.append([rec["time"], e["dir"], e["label"], e["level"]])
''', '''                        br.append([rec["time"], e["dir"], e["label"], e["level"]])
        after = [dict(a, time=self.now_dt.strftime("%H:%M:%S")) for a in self.strike_lv.take_after()]
        for name, rs in (("strikes", rows), ("breaks_after", after)):
            if rs:
                _append_rows(os.path.join(config.PAPER_DIR, f"{name}_{self.day}.jsonl"), rs)
''')
os.makedirs("new", exist_ok=True); open("new/engine_main.py", "wb").write(b)
# B: the warm file
b = sub(b, '''                  "day_state": self.day_state.dump() if self.day_state is not None else None}
''', '''                  "day_state": self.day_state.dump() if self.day_state is not None else None,
                  "strike_lv": self.strike_lv.dump() if getattr(self, "strike_lv", None) is not None else None}
''')
b = sub(b, '''            self._day_hi, self._day_lo = st.get("day_hi"), st.get("day_lo")
            self._hist_cols = None
            self.ev("SYSTEM",''', '''            self._day_hi, self._day_lo = st.get("day_hi"), st.get("day_lo")
            self._hist_cols = None
            if getattr(self, "strike_lv", None) is not None:   # 25 Dec (docs/195 5.1): a restart emptied every option's day
                self._safe("strike levels restore", lambda: self.strike_lv.load(st.get("strike_lv")))   # high and low
            self.ev("SYSTEM",''')
os.makedirs("new_restart", exist_ok=True); open("new_restart/engine_main.py", "wb").write(b)
for p in ("orig/engine_main.py", "new/engine_main.py", "new_restart/engine_main.py"):
    x = open(p, "rb").read(); compile(x, p, "exec"); print(p, len(x), "CRLF", x.count(b"\r\n"), "bare LF", x.count(b"\n") - x.count(b"\r\n"))

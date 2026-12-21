"""15 Dec: after a full-engine replay with summit as the account, does the ENGINE's account equal the offline twin run on
the replay's own book trades?  py -3.13 research/summit16dec/replay_check.py <run folder> <day>   Read-only."""
import copy, json, os, sys, time, glob
ROOT = r"D:\ApexOptions"; RUN, DAY = sys.argv[1], sys.argv[2]; sys.argv = sys.argv[:1]
os.environ["APEX_SUMMIT_DIR"] = os.path.join(ROOT, "research", "summit16dec", "ranges")
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "research", "best15dec"))
import akit as AK, rebuild3 as R3
from apex.engine import conductor as cond, summit as SM
BK = AK.BK; SM._grid = lambda d: AK.tape(d)
hm = lambda t: time.strftime("%H:%M:%S", time.gmtime(float(t) + 19800))
J = json.load(open(os.path.join(RUN, "paper", DAY + ".json"), encoding="utf-8")); books = {}
for b, x in J.items():
    if isinstance(x, dict) and "trades" in x:
        books[b] = sorted([dict(t) for t in x["trades"] if t.get("exit") is not None and t.get("rr") in ("CE", "PE") and t.get("t_in") and not t.get("adjustment")], key=lambda t: t["t_in"])
print("books in the replay:", len(books), {b: len(books.get(b, [])) for b in SM.BOOKS}, "| open at the end:", [b for b, x in J.items() if isinstance(x, dict) and x.get("pos")][:8])
key = lambda t: (t.get("src") or t.get("book"), t["rr"], float(t["strike"]), round(float(t["t_in"])))
row = lambda t: f"{hm(t['t_in'])}-{hm(t['t_out'])} {(t.get('src') or '?'):11s} {t['rr']} {float(t['strike']):.0f} {float(t['entry']):8.2f} -> {float(t['exit']):8.2f} {100 * (float(t['exit']) / float(t['entry']) - 1):+6.1f} %  {str(t.get('reason'))[:38]}"
ALL = True
for acc, pol, names in (("conductor", "summit", list(SM.BOOKS)), ("conductor_alpha", "alpha", list(SM.BOOKS)), ("conductor_four", "four", list(SM.BOOKS[:4]))):
    eng = books.get(acc, [])
    bk = {n: {"trades": copy.deepcopy(books.get(n, []))} for n in names}
    if pol == "summit":
        xf = R3.late_take(); bk = {n: {"trades": [xf(DAY, n, t) for t in v["trades"]]} for n, v in bk.items()}
    admit = cond._offline_summit(pol, all_books=lambda d: books) if pol in SM.POLICIES else cond.offline_admit(pol)
    off = BK.SR.AS.simulate_day(DAY, bk, [{"book": n, "tier": 1} for n in names], {n: i for i, n in enumerate(names)}, reg=BK.SR.REG, admit=admit)
    tw = off["trades"]; same = [key(t) for t in eng] == [key(t) for t in tw]
    px = same and all(abs(float(a["exit"]) - float(b["exit"])) < 0.005 for a, b in zip(eng, tw))
    pe = sum(float(t["pnl_rs"]) for t in eng); ALL &= same
    print(f"\n== {acc}: engine {len(eng)} trades (lost {sum(float(t['pnl_rs']) <= 0 for t in eng)}), day Rs {pe:+,.0f} | twin {len(tw)} trades | same trades: {same} | same exit prices: {px}")
    ek, tk = {key(t): t for t in eng}, {key(t): t for t in tw}
    for k in sorted(set(ek) | set(tk), key=lambda k: k[3]):
        a, b = ek.get(k), tk.get(k)
        tag = "both  " if a and b else ("ENGINE" if a else "TWIN  ")
        note = "" if not (a and b) or abs(float(a["exit"]) - float(b["exit"])) < 0.005 else f"   [twin exit {float(b['exit']):.2f} at {hm(b['t_out'])}]"
        print("  ", tag, row(a or b) + note)
    if not same:
        for x in off["log"]:
            if x["event"] == "rule_block": print("     twin refused", hm(x["t"]), x["book"], str(x.get("why"))[:90])
# the engine's own log of the summit account
rows = [json.loads(x) for p in glob.glob(os.path.join(RUN, "paper", f"conductor_{DAY}*.jsonl")) for x in open(p, encoding="utf-8")]
ev = {}; [ev.__setitem__(r["event"], ev.get(r["event"], 0) + 1) for r in rows]
print("\nengine log of the account:", {k: v for k, v in ev.items() if k != "flat"})
for r in rows:
    if r["event"] == "rule_block": print("   refused", r.get("time"), r.get("book"), str(r.get("why"))[:110])
miss = {}; src = {}
for r in rows:
    if r["event"] == "summit":
        for m in r.get("missing") or []: miss[m] = miss.get(m, 0) + 1
        if "iv_src" in r: src[r["iv_src"]] = src.get(r["iv_src"], 0) + 1
print("rules skipped for want of a reading:", miss, "| volatility read:", src, "| checks that could not be run:", sum("could not be run" in str(r.get("why")) for r in rows))
print("ENGINE = TWIN on all three accounts" if ALL else "DIFFERENCES: see above")

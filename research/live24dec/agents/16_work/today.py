import sqlite3,json,time
c=sqlite3.connect("file:D:/ClaudeCodeImproved/mythos/data/mythos.db?mode=ro",uri=True); D="2026-12-24"
T0=time.mktime((2026,12,24,9,15,0,0,0,0))
def g(t):
    r=c.execute("select ts,frame from frames where day=? and ts<=? order by ts desc limit 1",(D,t)).fetchone()
    if not r: return None
    f=json.loads(r[1]); return round(t-r[0],1),f["idx"].get("BANKNIFTY"),f["idx_age"].get("BANKNIFTY"),f.get("spot") or f["idx"].get("NIFTY")
print("09:15..",[g(T0+k) for k in (0,2,5,10,60)])
j=json.load(open("D:/ApexOptions/data/paper/2026-12-24.json",encoding="utf-8"))
for b in("apex_edge","spot_orb45"):
    for t in j[b]["trades"]:
        w=t["weather_trig"]; print(b,t["time_in"],t["key"][-8:],t["ret_pct"],"bn60",w["bn60"],"bn300",w["bn300"],(t.get("advisors") or {}).get("bank"))
        for n in (0,300,900): print("   -%ds"%n,g(t["trigger_t"]-n))
        print("   out",t["time_out"],g(t["t_out"]))

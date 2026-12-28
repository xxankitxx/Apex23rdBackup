# asks the page's own waiting words (decision_commentary.pair_waiting) at recorded moments of 24 Dec; no engine, private data folder
import os,sys,tempfile,pickle,datetime as D,types
os.environ["APEX_DATA"]=tempfile.mkdtemp(prefix="a18_"); os.environ["APEX_PORT"]="8818"; sys.path.insert(0,"D:/ApexOptions"); sys.dont_write_bytecode=True
from apex import config
from apex.engine import paper,decision_commentary as dc
from apex.engine.impulse import ImpulseWindow
from apex.engine.daystate import DayState
Q,ch=pickle.load(open("tape24.pkl","rb")); q=Q["NIFTY|SPOT"]; day="2026-12-24"
ep=lambda s:int(D.datetime.fromisoformat(day+"T"+s).replace(tzinfo=config.IST).timestamp())
w=ImpulseWindow(2700); ds=DayState(day)
bk={n:paper.Book(n,config.VARIANTS[n],day) for n in("apex_edge","spot_orb45")}
bk["spot_orb45"].ctl["orb_done"]=[-1]
want={ep(x+":00"):x for x in("09:20","09:50","10:45","11:30","11:44","12:20","13:45","14:30","14:50","15:20")}
import inspect
for s in range(ep("09:15:00"),ep("15:25:00")):
    if s in q and q[s][0]:
        sp=float(q[s][0]); nd=D.datetime.fromtimestamp(s,config.IST); w.add(s,sp); ds.add(s,sp,config.hm(nd))
    if s in want:
        nd=D.datetime.fromtimestamp(s,config.IST)
        v=dict(or_hi=ds.or_hi,or_lo=ds.or_lo,or_done=s>ep("10:00:00"),range_on=ds.range_on,range_since=ds.range_since,or_late=False)
        ctx=dict(domino={},episode=None,regime={},now_s=s,now_dt=nd,spot=sp,spot_age=0,pb=w.view(),day=v,w0="2026-12-29",fut=sp,blackout={"on":False},options=[],spot_hi=None,spot_lo=None)
        if s<ep("10:00:00"): bk["spot_orb45"].ctl["orb_done"]=[]
        else: bk["spot_orb45"].ctl["orb_done"]=[-1]
        print(want[s],sp); 
        for n in bk:
            print("   ",dc.pair_waiting(n,bk[n],ctx)); 
            try: print("       rule:",paper.evaluate_entry(types.SimpleNamespace(name=n,p=bk[n].p,pos=None,ctl=dict(bk[n].ctl),trades=[],capital=1e5,last_exit_s=None,blocked="",fired_episodes=()),ctx,())[1])
            except Exception as e: print("       rule error",repr(e))

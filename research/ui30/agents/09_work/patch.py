f='D:/ApexOptions/research/ui30/agents/09_work/srv.py'; t=open(f,encoding='utf8').read()
t=t.replace("on_spot=True,stop_spot=25452.0,stop_pts=34.0,max_hold_s=1800,time_exit=\"15:15\"","on_spot=False,stop_spot=None,target_spot=None,premium_stop_pct=10.0,premium_target_pct=20.0,d_star=None,stop_pts=None,max_hold_s=1800,time_exit=\"15:00\"")
t=t.replace("    ks=[25300","""    if MODE["m"]=="orb":
        p.update(src="spot_orb45",source_instance="spot_orb45",premium_stop_pct=None,premium_target_pct=None,stop_spot=25452.0,target_spot=25350.0,on_spot=True,d_star=12.0,hard_stop_pct=10.0,max_hold_s=None,why="ORB",ep_type="ORB")
    ks=[25300""").replace('held=MODE["m"]=="held"','held=MODE["m"] in ("held","orb")')
t=t.replace("    s[\"_rig\"]","""    if MODE["m"]=="orb":
        c["alignment"].update(src="spot_orb45",source_instance="spot_orb45",expected=["apex_edge"],rows=[dict(book="apex_edge",instance="apex_edge",state="for",rr="PE",strike=25500,pending=False)]); c["src"]="spot_orb45"
    s["_rig"]""")
open(f,'w',encoding='utf8').write(t)
m='D:/ApexOptions/research/ui30/agents/09_work/measure.js'; t=open(m,encoding='utf8').read()
t=t.replace("out={cut:[]","out={pw:0,pn:0,cut:[]").replace(" const s=getComputedStyle(e),fs="," out.pw+=tx.split(/\\s+/).filter(x=>/[A-Za-z]/.test(x)).length;out.pn+=(tx.match(/[\\d][\\d,.]*/g)||[]).length;\n const s=getComputedStyle(e),fs=",1)
open(m,'w',encoding='utf8').write(t)

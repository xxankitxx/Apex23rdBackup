from fast import *
for d in P["days"]:
    F=P['data'][d]['facts']; print(d[5:],"EXP" if F['expiry'] else "eve" if F['eve'] else "", F['weekday'],F['gap'])
    for r in P["data"][d]["rows"]:
        if r[1] in("apex_edge","spot_orb45"):
            x=r[3];f=r[5]; print("  ",r[1][:4],r[2],r[0]//60,(r[4][0]-r[0])//60,"|"," ".join("%+.0f"%x[i] for i in(0,2,4,6,14,13,20)),"|",*[f.get(k) for k in('rv15_spot','vix','range_vs_norm','mv300','agree_same','agree_other')])

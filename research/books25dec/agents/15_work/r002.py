import json,glob,os,collections
par={'spot_dc12_t12':'spot_dc12_t12_r002','spot_pb45':'spot_pb45_r002','spot_orb45':'spot_orb45_r002','m1.5_s0.4':'m1.5_s0.4_r002','gap3_s0.4':'gap3_s0.4_r002','fade_switch':'fade_switch_r002','c20_9x':'c20_9x_r002'}
par3={'spot_dc12_t12_first':'spot_dc12_t12_first_r003','spot_orb45':'spot_orb45_r003','m1.5_s0.4':'m1.5_s0.4_r003','gap3_s0.4':'gap3_s0.4_r003'}
C=collections.defaultdict(collections.Counter); ex=collections.defaultdict(list); E=collections.defaultdict(lambda:[0,0,0]); one=0
for p in sorted(glob.glob('D:/ApexOptions/data/paper/2026-*.json')):
    d=os.path.basename(p)[:10]
    if d<'2026-11-09': continue
    j=json.load(open(p,encoding='utf-8'))
    for a,r in list(par.items())+list(par3.items()):
        A=j[a]['trades']; R=j[r]['trades']; rs={(t['rr'],t['strike'],round((t.get('trigger_t') or t['t_in'])/3)) for t in R}
        ent=lambda t:any((t['rr'],t['strike'],round((t.get('trigger_t') or t['t_in'])/3)+q) in rs for q in(-1,0,1))
        for t in A:
            w=t.get('weather_trig') or {}
            if not one: print({k:w[k] for k in list(w)[:14]}); one=1
            x=t.get('expiry')==d
            if x: E[r][0]+=1; E[r][1]+=ent(t); continue
            if r.endswith('r002'):
                er,dr,mo=w.get('er60'),w.get('dir60'),w.get('mins_open')
                k='no photo' if not w else 'before 10:15' if (mo is not None and mo<60) else 'trend unknown' if er is None or dr is None else 'against' if dr!=1 else 'weak' if er<.35 else 'PASS'
            else:
                b=w.get('breadth_dir'); k='unknown' if b is None else 'PASS' if b>=.6 else 'breadth low'
            C[r][k+(' & taken' if ent(t) else '')]+=1
            if k=='PASS' and not ent(t): ex[r].append((d,t.get('trigger_time') or t.get('time_in'),t['rr'],t['strike']))
for r in C: print(r,'normal-day parent trades:',dict(C[r]),'| expiry days parent',E[r][0],'also in twin',E[r][1],'| passed but not taken',ex[r][:6])

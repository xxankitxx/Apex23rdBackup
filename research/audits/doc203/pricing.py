"""Causal, standalone calculations for Doc 203. Indian rupees, all-in quantities.
Never read source exits to make a purchase decision. Only uses the tape frames
from frames.py and signed information from the trigger, never a later regime.
"""
from pathlib import Path
from collections import defaultdict,Counter
import sys,math,json,os,datetime,statistics as stats,csv,gzip,random,hashlib,orjson
from frames import R,B,F,CORE,atomic,ns,read,number
PULL='apex_edge';ORB='spot_orb45';LEAD='ts_c20_9y';BRK='noise_brk'
PAIR=[PULL,ORB];FOUR=PAIR+[LEAD,BRK]
SOURCES=['archived','recorded']
A=['conductor','conductor_pf','conductor_pp','conductor_pl','conductor_p4','conductor_y23','trial_summit','trial_plan_pressure','trial_entry']
CASH=100000;LOT=65
TREND={'DIRECTIONAL','BREAKOUT'}
def fees(q,g,buy,d):
    slice_size=3510 if '2026-10-05'<=d<'2026-11-02' else 1755
    return (20*math.ceil(q/slice_size)+.0003563*g)*1.18+(.00003 if buy else .0015)*g

def affordable(cash,price,day):
    if not price or price<=0 or cash<=0:return 0
    qty=math.floor(cash/(LOT*price))*LOT
    while qty>0 and qty*price+fees(qty,qty*price,True,day)>cash+1e-8:qty-=LOT
    return qty

def spread(q):
    return 100*(q['ask']/q['bid']-1)

def quote(frame):
    if not frame:return None
    t,key,ts,q,td,d,spot,fut=frame
    if q is None or not 0<=t-ts<=5_000_000_000:return None
    bid,ask=number(q[1]),number(q[3])
    if not bid or not ask or not 0<bid<=ask:return None
    return dict(t=t,ts=ts,td=td,book=d,bid=bid,ask=ask,bqty=number(q[2]),aqty=number(q[4]),last=number(q[0]),key=key)
def sweep(q,size,buy,trigger=None):
    if not q or not q['book'] or not 0<=q['t']-q['td']<=5000000000 or size<=0:return None
    if trigger is not None and min(q['td'],q['ts'])<ns(trigger):return None
    rem=size;value=0.;last=None
    for depth in q['book'][:5]:
        px,n=map(number,depth[2:4] if buy else depth[:2])
        if not px or px<=0 or not n or n<=0 or n!=int(n):return None
        if last is None:
            if abs(px-q['ask' if buy else 'bid'])>.011:return None
            limit=q['aqty' if buy else 'bqty']
            if not limit or limit<=0 or limit!=int(limit):return None
            n=min(n,limit)
        elif (buy and px<=last) or (not buy and px>=last):return None
        take=min(rem,int(n));rem-=take;value+=px*take;last=px
        if not rem:return value/size
    return None

def order(cash,q,day,trigger,stress=0):
    if not q:return None
    p=q['ask'];size=affordable(cash,p*(1+stress),day)
    if not size:return None
    # No size reduction to fit the displayed liquidity. Only a binding cash limit can reduce size.
    avg=sweep(q,size,True,trigger) if trigger else None
    if avg is None:return size,p*(1+stress),'touch'
    while size:
        basis=avg*(1+stress)
        if size*basis+fees(size,size*basis,True,day)<=cash+1e-8:return size,basis,'sweep'
        size-=LOT
        if size:avg=sweep(q,size,True,trigger)
    return None

def proceeds(q,size,opened,day,exit_t=None,stress=0):
    if not q:return None
    avg=sweep(q,size,False,exit_t if exit_t else opened)
    if not avg and q['last'] and q['bid']<.5*q['last']:return None
    return (avg or q['bid'])*(1-stress),'sweep' if avg else 'touch'

def net(q,px,bid,d):return round(q*(bid-px)-fees(q,q*px,True,d)-fees(q,q*bid,False,d),2)
def key(t):return (t['book'],t['key'],ns(t['t_in']))
def reg(t):
    f=t.get('signal_trig')or{}
    return f.get('regime')or 'MISSING'
def aligned(t):
    f=t.get('signal_trig')or{};direction=f.get('regime_dir')
    return direction*(1 if t['rr']=='CE' else -1) if direction in (1,-1) else 0
def level(t):return reg(t) in TREND and aligned(t)>0
def quiet(t):return reg(t) in ('RANGE','EXHAUSTION','COMPRESSION')
def at(t):return t.get('trigger_t') or t['t_in']
def change(q,old):
    if not q or not old or q['bid']<=0 or old['bid']<=0:return None
    return round(100*(q['bid']/old['bid']-1),5)
def opening(frame,t):
    if frame and frame[6]:
        ts,spot,op=frame[6]
        if op and spot and 0<=frame[0]-ts<=5e9 and min(op,spot)>0:
            return round((1 if t['rr']=='CE' else -1)*(spot/op-1)*100,3)
def future(frame):
    if frame and frame[7] and 0<=frame[0]-frame[7][0]<=5e9:return frame[7][1]
def features(row,frames):
    t,k=ns(at(row)),row['key'];frame=frames.get((t,k));buy=quote(frame)
    q30=quote(frames.get((t-30*10**9,k)))
    q60=quote(frames.get((t-60*10**9,k)))
    now=future(frame);then=future(frames.get((t-60*10**9,k)))
    rv=change(buy,q60)
    f60=(1 if row['rr']=='CE' else -1)*(now-then) if now and then else None
    return dict(regime=reg(row),agree=aligned(row),opening=opening(frame,row),spread=round(spread(buy),5)if buy else None,
       bid30=change(buy,q30),bid60=rv,fut60=round(f60,3)if f60 is not None else None,
       divergence=f60 is not None and f60>0 and rv is not None and rv<=0)
def load(day):
    orders=read(F/(day+'.orders.json'))
    frames={}
    with gzip.open(F/(day+'.frames.gz'),'rb')as z:
        for l in z:
            v=orjson.loads(l);assert v[2]<=v[0] and v[4]<=v[0]
            frames[(v[0],v[1])]=v
    for x in orders:
        if x['book'] in CORE:x['feature']=features(x,frames)
    return orders,frames

def path_stats(t,frames,q,px,d):
    s=ns(t['t_in']);k=t['key'];end=ns(t['t_out'])
    firsthigh=None;maximum=-1e100;low=1e100
    arm=None;floor=None;times={};peakstamp=None;seen=0;behind=0;anyhigh=None
    total=min(24000,(end-s)//10**9)
    for i in range(1,total+1):
        ts=s+i*10**9
        qp=quote(frames.get((ts,k)))
        if not qp:continue
        topnet=net(q,px,qp['bid'],d)
        anyhigh=topnet if anyhigh is None else max(topnet,anyhigh)
        v=sweep(qp,q,False,t['t_in'])
        if v is None:continue
        seen+=1
        n=net(q,px,v,d);r=n*100/(q*px)
        if n>maximum:maximum=n;peakstamp=i
        low=min(low,n)
        if n<=0:behind+=1
        if n>0 and firsthigh is None:firsthigh=i
        if r>=10 and arm is None:arm=i
        # A new quote AND a new depth frame after the decision are required to claim a fill.
        if arm and i>arm and r<=3 and floor is None:
            for j in range(i+1,min(total+1,i+6)):
                outgoing=quote(frames.get((s+j*10**9,k)))
                if not outgoing or min(outgoing['td'],outgoing['ts'])<=ts:continue
                sold=sweep(outgoing,q,False,ts/1e9)
                if sold:
                    floor=[j,sold];break
            if floor is None:floor=False
        if i in (30,60,120,300,600,900):times[str(i)]=round(r,3)
    return dict(seconds=total,visible=seen,below=behind,firstGreen=firsthigh,arm=arm,guard=floor,
                topPeak=anyhigh,peak=maximum if seen else None,peakAt=peakstamp,low=low if seen else None,checkpoints=times)

def sale(t,frames,cash,d,stress=0,stats_cache=None):
    k=t['key'];i=quote(frames.get((ns(t['t_in']),k)));o=quote(frames.get((ns(t['t_out']),k)))
    purchase=order(cash,i,d,t.get('trigger_t'),stress)
    if not purchase:return None,'missing buy' if not i else 'unaffordable'
    q,px,bin_=purchase
    leave=proceeds(o,q,t['t_in'],d,t.get('exit_trigger_t'),stress)
    if not leave:return None,'missing sell'
    bp,bout=leave
    data=dict(buy=round(px,7),sell=round(bp,7),units=q,net=net(q,px,bp,d),basis=bin_+'/'+bout,
              gross=round(q*(bp-px),2),paid=round(q*px,3),returnPct=round(100*net(q,px,bp,d)/(q*px),4),
              tOut=t['t_out'],askError=round(i['ask']-t['entry_ask'],3) if t.get('entry_ask') else None,
              bidError=round(o['bid']-t['exit_bid'],3) if t.get('exit_bid') else None)
    if stats_cache is not None:
        unique=(key(t),t['t_out'],q,px)
        if unique not in stats_cache:stats_cache[unique]=path_stats(t,frames,q,px,d)
        data['path']=stats_cache[unique]
    return data,None


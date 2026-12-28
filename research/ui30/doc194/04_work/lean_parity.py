"""The numeric lean reader and the forecaster's own sentence give the same answer on a grid (and today's word parser too)."""
import sys, json, subprocess, os, re
sys.path.insert(0,'D:/ApexOptions'); os.environ['APEX_PORT']='8824'
from apex.forecast_lab import core
P=[]
for sd in (3.17,8.4,12.05,20.0):
    for k in range(-60,61):
        for h in (120,60):
            p=dict(ok=True,F=25000.0,path=[dict(h=h,mu=round(sd*k/100,2),sd=sd)])
            w=next(r['text'] for r in core._plain_rows(p)['rows'] if r['k']=='way')
            g=re.search(r'(no lean|(slight|clear) lean (up|down))',w,re.I)
            p['want']=0 if not g[2] else (1 if g[2].lower()=='clear' else .5)*(1 if g[3]=='up' else -1); P.append(p)
js='''global.window={evidenceObserver:true};for(const n of ['levels','stocks','flows','model'])require(process.argv[1]+'/insight-'+n+'.js');
let b=0;const P=JSON.parse(require('fs').readFileSync(0));for(const p of P){const v=window.ApexEvidence.callTotal({mode:'live',now:'2026-12-24 10:40:00'},{side:'CE'},{lab:p}).rows.find(r=>r.id==='lab').x;if(v!==p.want){b++;if(b<4)console.log(p,v)}}console.log(P.length,'cases',b,'differ');'''
r=subprocess.run(['node','-e',js,'D:/ApexOptions/research/ui30/doc194/04_work/copy/apex/static'],input=json.dumps(P),text=True,capture_output=True); print(r.stdout,r.stderr[:500])

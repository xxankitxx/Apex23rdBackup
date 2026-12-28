"""Browser component checks using only static assets and artificial quote fixtures."""
import os,re,subprocess,tempfile,json,html as html_lib
from pathlib import Path
here=Path(__file__).resolve().parent
static=here.parents[2]/'apex/static'
browser=next(p for p in [Path(os.environ['ProgramFiles'])/'Google/Chrome/Application/chrome.exe',Path(os.environ['ProgramFiles(x86)'])/'Microsoft/Edge/Application/msedge.exe'] if p.exists())
page=(static/'index.html').read_text('utf8')
head='<!doctype html><html><meta charset="utf-8"><meta http-equiv="Content-Security-Policy" content="default-src \'none\'; style-src \'unsafe-inline\';script-src \'unsafe-inline\'">'
css=''.join('<style>'+p.read_text('utf8')+'</style>' for p in [static/name for name in re.findall('href="/static/([^"]+.css)"',page)])
part=page[page.index('<details class="fold" id="fold-evidence">'):page.index('<div id="insHistory"></div>')+len('<div id="insHistory"></div>')]
part=part.replace('id="fold-evidence">','id="fold-evidence" open>')
html=head+css+'<body><div style="padding:12px 24px;color:#abcde0;font:14px sans-serif">TEST FIXTURE · Illustrative prices only</div><div hidden><select id="liveJump" hidden></select></div><main>'+part+'</details></details></div></div></details></main><div hidden><details id="insWatch" hidden><div id="insAnchors"></div><div id="insPositioning"></div></details></div>'
js=lambda name:'<script>'+(static/name).read_text('utf8')+'</script>'
html+='<script>window.onerror=(m,f,l)=>document.title="ERROR "+m+" line "+l;</script>'
html+=js('insight-model.js')+js('insight-extremes.js')+js('insights.js')
html+=r"""<script>
const get=id=>document.getElementById(id), check=(r,label)=>{if(!r)throw new Error(label)};
const point=(v,quality=1)=>({value:v,quality,detail:'Constructed observation'});
let saved=null, r=30;
window.SessionPanel={dayExtremes:()=>saved,load(){},paint(){},clear(){}};
window.ApexStocks=()=>({...point(22,.9),scope:'44/50 scored'});
window.ApexLevels=(s,side)=>({anchor:{...point(60),pending:true,facts:{record:{sel_wait:'a 5m chart candle bounce after the 10:15 close'}}},structure:{...point(side==='PE'?-r:r,.3),remainingFor:5.25,remainingAgainst:5.25,facts:{gaps:{missing:0,untested:9,shallow:1.5}}}});
window.ApexFlows=(s,side,{strike,qty})=>({flow:{...point(45),strike,ready:true,bidQty:260,essential:true,sizeBasis:'sweep',exitVerdict:'sweep',sweepAvg:162.83},position:point(2),sellers:point(0)});
const at=h=>Date.parse('2026-12-28T'+h+'+05:30')/1000;
const make=(h,sp,f)=>({mode:'live',now:'2026-12-28 '+h.slice(0,8),published_s:at(h),spot:sp,spot_range:{age:0},fut_ltp:f,fut_age:.2,fut_trade_age_s:.2,
health:{lag_s:.1},feed:'LIVE',w0:'2026-12-29',champion:'conductor',atm:25450,book:{capital:120000},lot_size:65,
trades:[],conductor:{policy:'summit',features:[]},blackout:{on:false},heroes:['CE','PE'].map(rr=>({rr,strike:25450,ask:160,bid:159})),
pos:{src:'ts_c20_9y',rr:'PE',strike:25450,key:'NIFTY|OPT|2026-12-29|25450|PE',t_in:at('09:30:00'),trigger_t:at('09:29:59'),entry:165,qty:780}});
const update=window.ApexInsights.update;
const tick=(h,x,sp,f)=>{r=x;update(make(h,sp,f),true)};
const daily=()=>get('srDay').textContent;
tick('09:15:00.000',99,25555,25666);check(!daily().includes('Highest'),'opening bound');
tick('10:02:30.125',38.25,25490.25,25502.5);
tick('11:40:01.375',-44.5,25310.5,25325.15);
tick('14:59:59.999',-33.6,25352,25370);
const assertRecords=()=>{for(const s of ['+38.25','-44.5','10:02:30.125','11:40:01.375','25,490.25','25,502.50','25,310.50','25,325.15'])check(daily().includes(s),'missing '+s+' in '+daily())};
assertRecords();check(get('insSignal').textContent.includes('Favours this option'),'direction '+get('insSignal').textContent);
check(get('insSignal').textContent.includes('Full depth shown'),'exit');
get('insDetails').open=true;get('insStructure').open=true;
tick('14:59:59.999',-33.6,25352,25370);
check(get('insStructure').textContent.includes('put view, signs reversed'),'mirrored detail '+get('insStructure').innerText);
get('insDetails').open=false;get('insStructure').open=false;
// A complete background session must take precedence over this shorter tab.
const archive=window.ApexExtremes.create();
for(const [h,v,sp,f] of [['09:32:02.125',15,25450,25470],['10:02:30.125',38.25,25490.25,25502.5],['11:40:01.375',-44.5,25310.5,25325.15],['14:59:59.999',-33.6,25352,25370]]){
 const s=make(h,sp,f);archive.observe(s,{side:'PE',at:s.published_s,rows:[null,null,null,null,{id:'structure',budget:15,quality:.2,value:-v,points:-.03*v}]});
}
saved=archive.snapshot();
tick('15:00:00.000',100,25676,25688);assertRecords();check(daily().includes('Observer')&&daily().includes('09:32:02'),'observer restore');check(daily().includes('Frozen'),'cutoff');
if(CLOSED){update({...make('15:30:00',0,0),phase:'CLOSED',feed:'DONE'},true);assertRecords();check(!get('srDay').closest('[hidden]'),'hidden at close');check(!get('insSignal').textContent,'old signal');}
for (const sel of ['#srDay','#insSignal','.sr-event','.sr-event strong','#insSignal>div']){
 for(const el of document.querySelectorAll(sel))check(el.scrollWidth<=el.clientWidth+1,'overflow '+sel);
}
check(get('srDay').getBoundingClientRect().width>100,'day hidden');
check(!/NaN|undefined/.test(daily()+get('insSignal').textContent),'bad fields');
check(get('srDay').getBoundingClientRect().right<=VIEW_WIDTH && Math.abs(innerWidth-VIEW_WIDTH)<2,'viewport '+innerWidth+' card '+get('srDay').getBoundingClientRect().right);document.title='LAYOUT_OK';
</script></body></html>"""
runs=[(1440,840,False),(1024,820,False),(768,900,False),(390,1060,False),(390,760,True)]
with tempfile.TemporaryDirectory(prefix='dashboard-199-') as tmp:
    path=Path(tmp)/'probe.html'
    for i,(w,h,closed) in enumerate(runs):
        body=html.replace('if(CLOSED)','if('+json.dumps(closed)+')').replace('VIEW_WIDTH',str(w))
        # Give the component an exact CSS viewport even where desktop Chrome limits minimum window width.
        path.write_text('<!doctype html><meta charset="utf-8"><body style="margin:0"><iframe style="border:0;display:block" width="'+str(w)+'" height="'+str(h)+'" onload="document.title=this.contentDocument.title" srcdoc="'+html_lib.escape(body,quote=True)+'"></iframe>',encoding='utf8')
        pic=here/f"layout-{w}{'-closed' if closed else ''}.png"
        args=[str(browser),'--headless','--disable-background-networking','--disable-extensions','--disable-sync','--no-first-run','--disable-gpu','--no-default-browser-check','--disable-component-update','--no-proxy-server','--host-resolver-rules=MAP * ~NOTFOUND','--user-data-dir='+tmp+'/profile','--force-device-scale-factor=1',f'--window-size={max(w,500)},{h}','--dump-dom','--screenshot='+str(pic),path.as_uri()]

        args[args.index(f'--window-size={max(w,500)},{h}')]=f'--window-size={w},{h}'
        p=subprocess.run(args,capture_output=True,timeout=25,creationflags=subprocess.CREATE_NO_WINDOW)
        content=p.stdout.decode('utf8','replace')
        title=re.search('<title>(.*?)</title>',content,re.S)
        if not title or title[1]!='LAYOUT_OK':
            raise RuntimeError((title[1][:600] if title else 'no title')+' '+p.stderr.decode('utf8','replace')[-250:])
        assert pic.exists()
        print(pic.name,'PASS',flush=True)
        f=os.getenv('CODEX_ACTIVITY_FILE')
        if f:
            t=Path(f+'.tmp');t.write_text(json.dumps(dict(completed=i+1,total=len(runs),stage='Checking browser viewports')));t.replace(f)

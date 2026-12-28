"""Doc 197. Inspect the installed page with the existing K5 isolated browser and clock."""
import json, pathlib, sys, subprocess, socket
here=pathlib.Path(__file__).resolve().parent
src=here.parent/'break/mend_card2'
tag=sys.argv[1]
assert tag.isalnum()
out=here/tag
out.mkdir(exist_ok=True)
driver=(src/'drive.mjs').read_text('utf8')
driver=driver.replace("path.join(HERE, 'sim.mjs')",json.dumps((src/'sim.mjs').as_posix())).replace("path.resolve(HERE, '../../../../apex/static')",json.dumps((here.parents[2]/'apex/static').as_posix()))
for f in ['vclock.js','look.js']:
    driver=driver.replace("path.join(HERE, '"+f+"')",json.dumps((src/f).as_posix()))
driver=driver.replace("stdio: ", "windowsHide:true,stdio: ").replace("up = pid => { try { os.setPriority(pid, os.constants.priority.PRIORITY_ABOVE_NORMAL); } catch {} }","up = ()=>{}")
driver=driver.replace("await send('Page.addScriptToEvaluateOnNewDocument'", "const inject=await send('Page.addScriptToEvaluateOnNewDocument'")
driver=driver.replace("if (a.js)", """if (a.reload) {
 const clock=await js('window.__vt.now');
 const script=VCLOCK.replaceAll('__SID__',sid).replaceAll('__START__',String(clock)).replaceAll('__OFF__',String(off)).replaceAll('__NET__','up').replaceAll('__REFUSED__','2000');
 await send('Page.removeScriptToEvaluateOnNewDocument',{identifier:inject.identifier},S);
 await send('Page.addScriptToEvaluateOnNewDocument',{source:script},S);
 await send('Page.reload',{},S);
 await sleep(300);for(let i=0;i<100;i++){if(await js('document.readyState==="complete"&&window.__vt?.now>='+clock))break;await sleep(100);}
 await js(LOOK);await run(at+1.4);
}
if (a.js)""")
driver=driver.replace("const left = [...JOBS];","let done=0;const left = [...JOBS];").replace('await one(left.shift());',"""{
await one(left.shift()); const f=process.env.CODEX_ACTIVITY_FILE;
if(f){fs.writeFileSync(f+'.tmp',JSON.stringify({stage:'Browser scenarios',completed:++done,total:JOBS.length}));fs.renameSync(f+'.tmp',f);}
}""")
(out/'driver.mjs').write_text(driver,'utf8')
sizes=['1536x830','1280x720','1366x768','1920x1080']
watch="""(()=>{window.ob=[];let old='';setInterval(()=>{const c=document.querySelector('#liveCard .lc'),a=[c?.dataset.status,c?.dataset.shows,c?.getBoundingClientRect().height,document.querySelectorAll('#liveTiles li').length,...['liveCard','liveSmall','liveTiles','clock','folds'].map(id=>document.getElementById(id)?.getClientRects().length)];if(''+a!==old)ob.push([window.__vt.now,a]);old=''+a},250);return true})()"""
read="""(()=>({card:document.querySelector('#liveCard').innerText,small:document.querySelector('#liveSmall')?.innerText,words:document.body.innerText.slice(0,5000),changes:window.ob,warning:document.querySelector('#liveProof')?.dataset.warning,health:document.querySelector('#proofStatus')?.textContent,peer:document.querySelector('#peerBooks')?.textContent,view:(()=>{const v=ApexInsights.view();return [v.state,v.at,v.shown,v.answered,v.rows.map(x=>x.points),v.queue]})()}))()"""
fold="""(()=>{window.__openAll(true);window.ms=[];const next=()=>{const t=__vt.real;let t0=t.now();t.st(()=>{ms.push(t.now()-t0);if(ms.length<1500)next()},10)};next();return true})()"""
codes="""(()=>({codes:__codes(),bad:document.body.innerText.split('\\n').filter(x=>/\\b(CE|PE|RAW|rule price|account paid|top quote|\\w+\\.json)\\b/i.test(x)).slice(0,120),marks:ms.length,counts:[document.querySelectorAll('details[open]').length,document.querySelectorAll('#insDetails table').length],timing:ms.slice().sort((a,b)=>a-b).filter((x,i)=>[0,Math.floor(ms.length*.95),ms.length-1].includes(i))}))()"""
def look(t,k,sz=sizes,js=read,**kw):return dict(at=t,tag=k,sizes=sz,js=js,log=False,**kw)
def job(name,sc,t,at=None,warm=80,op=-40,extra=None):
    return dict(name=name,scenario=sc,q={'warm':warm,**({'at':at} if at else {})},open=op,looks=[look(t-1,'watch',[],watch),look(t,'main'),look(t+5,'mid',['700x830','900x830','1100x830']),look(t+60,'end'),*(extra or [])])
jobs=[]
for name,sc,t,start,warm,op in [('pre','open',8,'09:09:40',0,0),('held','held_win',8,None,360,-60),('flat','flat',9,None,360,-60),('sold','sale',42,None,120,-35),('closed','close',8,'15:34:00',25,-20)]:
    jobs.append(job(name,sc,t,start,warm,op))
jobs += [dict(name='early',scenario='open',q={'at':'09:14:52'},open=0,looks=[look(27,'early'),look(150,'first')]),
dict(name='loss',scenario='full_loss',open=-60,looks=[look(20,'flat'),look(145,'stop'),look(269,'sold')]),
dict(name='lock',scenario='sale',q={'at':'10:25:40'},open=0,looks=[look(40,'lock')]),
dict(name='pause',scenario='flat',plan={'gap':[[12,32]]},open=-65,looks=[look(10,'live',sizes[:1]),look(23,'pause',sizes[:1]),look(25,'reload',sizes[:1],reload=True),look(52,'resume',sizes[:1]),look(90,'again',sizes[:1])]),
dict(name='fold',scenario='held_lose',open=-60,looks=[look(6,'open',[],fold),look(13,'codes',sizes[:1],codes,full=True),look(25,'all',sizes[:1],codes,full=True)]),
dict(name='auction',scenario='close',q={'at':'15:29:53'},open=-18,looks=[look(5,'before',sizes[:1]),look(13,'after',sizes[:1])])]
jobs += [dict(name='stale',scenario='held_win',q={'warm':10,'observer':0},plan={'gap':[[16,32]]},open=-6,looks=[look(14,'before',sizes[:1]),look(35,'during',sizes[:1])])]
if tag=='stability':
    # Each viewport remains unchanged for the whole minute. Observe structure at 250 ms.
    extended=[]
    for j in jobs[:5]:
        for size in sizes:
            start={'pre':18,'held':7,'flat':7,'sold':42,'closed':5}[j['name']]
            name=j['name']+size.split('x')[0]
            # The closed fixture has the exchange timestamp shifted to after 15:45.
            sc='closed' if j['name']=='closed' else j['scenario']
            opts=dict(j['q'],warm=12)
            if sc=='closed': opts.pop('at',None)
            extended.append(dict(name=name,scenario=sc,q=opts,open=-10,size=size,looks=[
                look(start,'watch',[],watch),look(start+60,'end',[size],read,shot=False)]))
    jobs=extended
elif (here/'extra.json').exists():jobs+=json.loads((here/'extra.json').read_text('utf8'))
if tag=='reverse': jobs.reverse()
for port in [8871,9871]:
    with socket.socket() as s:s.bind(('127.0.0.1',port))
(out/'cases.json').write_text(json.dumps(jobs),'utf8')
sys.exit(subprocess.run(['node',str(out/'driver.mjs'),str(out/'cases.json'),*sys.argv[2:]]).returncode)
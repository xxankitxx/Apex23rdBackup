import sys
B='research/ui30/doc194/11_work/new/apex/'
def ed(f,subs):
    s=open('apex/'+f,encoding='utf8',newline='').read()
    for a,b in subs:
        assert s.count(a)==1,(s.count(a),a[:80]); s=s.replace(a,b)
    open(B+f,'w',encoding='utf8',newline='').write(s)
a=open('apex/static/insight-research.js',encoding='utf8').read()
i=a.index('  function pauseReason(s,a){'); j=a.index('  // Engine buyer and seller initiated volume rates')
new='''  // Every cause that holds at this publication, the one shown on the screen first. The day's record keeps
  // the whole list (session_evidence.cjs): one cause can hide another.
  function pauseCauses(s,a){
    const out=[],p=s.pos;
    if(!positive(s.published_s)||!positive(s.atm))out.push('Market clock or ATM unavailable');
    if(s.blackout?.on)out.push('Data guard · '+(window.ApexEvidence?.guardCause?.(s.blackout.why)||'waiting for clean inputs'));
    if(s.feed!=='LIVE')out.push('Feed interrupted');
    if(!ok(s.health?.lag_s)||s.health.lag_s< -5||s.health.lag_s>5)out.push('Feed delay outside range');
    if(s.conductor?.inputs?.paused)out.push('Conductor inputs paused');
    if(p?.unresolved)out.push('Held instrument unresolved');
    if(p?.mark_stale||p?.adjustment)out.push('Current holding unavailable');
    // Without a reading the last two say nothing new when a cause above already explains it.
    if(!isReading(a)||a.at!==s.published_s){if(!out.length)out.push('Current evidence incomplete');}
    else if(p&&(p.rr!==a.side||p.strike!==a.strike||p.qty!==a.qty||
       !rights.includes(p.rr)||p.key!==contract(s,p)||
       p.expiry!=null&&p.expiry!==s.w0||!positive(p.t_in)||p.t_in>s.published_s||
       p.trigger_t!=null&&(!positive(p.trigger_t)||p.trigger_t>p.t_in)))
      out.push('Held reading does not match current fill');
    return out;
  }
  const pauseReason=(s,a)=>pauseCauses(s,a)[0]??null;
'''
import re
exp=re.search(r'window\.ApexResearch=[^\n]*',a).group(0); print(exp[:300])
ed('static/insight-research.js',[(a[i:j],new),(exp,exp.replace('{','{pauseCauses,',1))])

NEW=open('research/ui30/doc194/11_work/record.js.txt',encoding='utf8').read()
ed('session_evidence.cjs',[
("  let panelAt=null,lab=null,labAt=0;\n","  let panelAt=null,lab=null,labAt=0,panelWhy={};\n"),
("""    if(!p){win.apexPanelData=undefined;panelAt=null;lab=null;return;}
    const mark=sec+'/'+p.key+'/'+p.t_in;
    if(panelAt===mark)return;
""","""    // Flat: the page's modules are given nothing, as before. The record below gets the two files
    // that say something about a contract nobody holds yet.
    if(!p)win.apexPanelData=undefined;
    const mark=sec+'/'+(p?p.key+'/'+p.t_in:'flat');
    if(panelAt===mark)return;
"""),
("t=s.published_s,day=s.now.slice(0,10),book=p.src||s.champion;","t=s.published_s,day=s.now.slice(0,10),book=p?.src||s.champion;"),
("""    const take=(name,test)=>{const v=side(name);try{return v?.ok===true&&test(v)?v:null;}catch{return null;}};
""","""    // Why a file was not used is kept for the day's record: never a silent blank.
    panelWhy={};
    const take=(name,test)=>{
      const v=side(name);let good=false;
      try{good=v?.ok===true&&test(v);}catch{}
      if(good)return v;
      panelWhy[name]=!v?'no file':v.ok!==true?'file says not ready':'file is old or of another trade';
      return null;
    };
"""),
("""    win.apexPanelData={side:win.apexSideWatch,
      hold:take('premium_hold',v=>v.day===day&&Math.abs(minute(s.now.slice(11,16))-minute(v.t))<=3),
""","""    const hold=take('premium_hold',v=>v.day===day&&Math.abs(minute(s.now.slice(11,16))-minute(v.t))<=3);
    if(!p){flatPanel={side:win.apexSideWatch,hold,lab:lab&&fresh(lab.t,10)?lab:null};return;}
    win.apexPanelData={side:win.apexSideWatch,
      hold,
"""),
("  // The snapshot's bytes. encoder() copies","  let flatPanel={};\n  const record=recorder(win,()=>panelWhy);\n  // The snapshot's bytes. encoder() copies"),
("    session=day;stageSeen.clear();owed=false;lastAnalysis=null;\n","    session=day;stageSeen.clear();owed=false;lastAnalysis=null;record.reset();\n"),
("""      const f=calc.next(s,'CE',null,seq,worker,repeat);
""","""      const f=calc.next(s,'CE',null,seq,worker,repeat);
      // Memory only, and never a reason to lose the row or the snapshot.
      try{record.note(s,f,s.pos?win.apexPanelData:flatPanel,seq,now,calc.recovery?.());}catch(e){recordFault(e);}
"""),
("writtenRevision===revision && !owed))return;","writtenRevision===revision && !owed && !record.owed()))return;"),
("      const observed={at:t,","      let kept={};\n      try{kept=record.row(s,f,analysis,b,sec);}catch(e){recordFault(e);}\n      const observed={at:t,"),
("entry:f.reviews.find(r=>r.held)?.entry?.at};\n","entry:f.reviews.find(r=>r.held)?.entry?.at,...kept};\n"),
("remember(stageRows);owed=false;disk+=length;","remember(stageRows);record.written();owed=false;disk+=length;"),
("else{capped=true;owed=false;}","else{capped=true;owed=false;record.written();}"),
("  let failures=0, skipped=0, previousSeq=0,","  let recordFaults=0;\n  const recordFault=e=>{if(++recordFaults<=3)note('stage record · '+where(e));};\n  let failures=0, skipped=0, previousSeq=0,"),
("function identity(s){\n",NEW+"function identity(s){\n"),
("module.exports={identity,main,encoder};","module.exports={identity,main,encoder,recorder};"),
])

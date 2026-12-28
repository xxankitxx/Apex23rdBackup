'use strict';
// One consumer of the public dashboard stream. No engine import, network or broker.
// stdin EOF is the lifetime boundary, including when the gateway exits abruptly.
const fs=require('node:fs'), path=require('node:path');
// 23 Dec: `timers` is given only by the real process (never by a test double): {set,clear,every}.
// With it a refused snapshot swap is retried between publications instead of blocking this one.
function main(dir,live,suffix='',timers=null) {
  if(suffix!=='' && (!/^_[1-9]\d{0,4}$/.test(suffix) || Number(suffix.slice(1))>65535))
    throw Error('Invalid dashboard port suffix');
  // The gateway appends this process's stderr to worker.log in the evidence folder.
  // One line each: IST time, what happened. Never a publication's contents.
  const sink=process.stderr&&typeof process.stderr.write==='function'?process.stderr:null;
  const stamp=()=>new Date(Date.now()+19800000).toISOString().slice(0,23).replace('T',' ');
  const note=text=>{try{sink?.write(stamp()+' observer '+text+'\n');}catch{}};
  const mono=typeof process.hrtime?.bigint==='function'?()=>Number(process.hrtime.bigint())/1e6:()=>Date.now();
  const heap=()=>{try{const m=process.memoryUsage();return ' · heap '+Math.round(m.heapUsed/1048576)+' MB of '+Math.round(m.rss/1048576)+' MB';}catch{return '';}};
  const where=e=>{
    const at=typeof e?.stack==='string'?e.stack.split('\n').find(l=>/^\s+at /.test(l)):null;
    // File names only, never the folders above them.
    const short=x=>x.replace(/[A-Za-z]:[\\/][^'"()\n]*[\\/]/g,'');
    return String(e?.name||'Error')+': '+short(String(e?.message??e)).replace(/\s+/g,' ').slice(0,160)+
      (at?' · '+short(at.trim()).slice(0,120):'');
  };
  const began=mono();
  // What the last quarter of an hour cost, per stage, in milliseconds of this thread.
  const stageNames=['parse','files','calc','sample','row','snapshot'];
  let slowLogged=0,slowHeld=0,slowNext=0,slowEnd=0,served=0;
  const usage=()=>{try{return process.cpuUsage();}catch{return null;}};
  const freshTally=()=>({since:mono(),n:0,rows:0,total:0,worst:0,stage:stageNames.map(()=>0),cpu:usage()});
  let tally=freshTally();
  function summary(){
    const t=tally,secs=Math.max(1,(mono()-t.since)/1000);
    let cpu='';
    try{if(t.cpu){const c=process.cpuUsage(t.cpu);cpu=' · whole process '+((c.user+c.system)/1000/secs).toFixed(0)+' ms';}}catch{}
    if(t.n)note('work over '+Math.round(secs)+' s: '+t.n+' publications, '+t.rows+' rows · processor ms a second: '+
      stageNames.map((k,i)=>k+' '+(t.stage[i]/secs).toFixed(1)).join(', ')+', all '+(t.total/secs).toFixed(1)+cpu+
      ' · slowest publication '+t.worst.toFixed(0)+' ms'+heap());
    tally=freshTally();
  }
  // tm: [start, end of parse, files, calc, sample, row, snapshot]; 0 = stage not reached.
  function account(tm,line){
    const end=mono(),total=end-tm[0];
    let prev=tm[0],parts='';
    for(let i=1;i<7;i++)if(tm[i]){
      tally.stage[i-1]+=tm[i]-prev;
      if(total>1000)parts+=(parts?', ':'')+stageNames[i-1]+' '+Math.round(tm[i]-prev);
      prev=tm[i];
    }
    tally.n++;tally.total+=total;served++;
    if(total>tally.worst)tally.worst=total;
    if(total<=1000)return;
    slowEnd=end;
    // Every one of the first ten, then one a minute with the number held back.
    if(slowLogged>=10&&end<slowNext){slowHeld++;return;}
    slowLogged++;slowNext=end+60000;
    const tab=line.indexOf('\t');
    note('slow publication '+Math.round(total)+' ms · '+(parts||'before parse')+' · sequence '+(tab>0?line.slice(0,Math.min(tab,16)):'?')+
      ' · '+Math.round(line.length/1024)+' KB'+(slowHeld?' · '+slowHeld+' more not listed':'')+heap());
    slowHeld=0;
  }
  // The day's record stays open: one write a second, not open + write + close on a file of tens of MB.
  let logFd=null,logName='',logChecked=0;
  function closeLog(){
    if(logFd!==null)try{fs.closeSync(logFd);}catch{}
    logFd=null;logName='';
  }
  function append(filename,text,data){
    if(typeof fs.openSync!=='function'){fs.appendFileSync(filename,text);return;}   // a test double
    if(logFd===null||logName!==filename){closeLog();logFd=fs.openSync(filename,'a');logName=filename;}
    try{for(let done=0;done<data.length;)done+=fs.writeSync(logFd,data,done,data.length-done);}
    catch(e){closeLog();throw e;}
  }
  // How often the whole snapshot is written while no trade is held and nothing about a trade
  // changed. The day's row is written every second whatever this is. One second unless the
  // gateway says otherwise: the dashboard calls a snapshot over 2.2 s old stale.
  const every=(n=>Number.isSafeInteger(n)&&n>=1&&n<=10?n:1)(Number(process.env?.APEX_OBSERVER_SNAPSHOT_S));
  let snapAt=0;
  // Windows refuses the swap while any other program has current.json open.
  // Three quick tries here (12 ms at most), then tries between publications,
  // so a reader can never hold up the next second. Refused for a whole
  // second, or refused for any other reason, is a failure and is counted.
  const locked=e=>['EPERM','EBUSY','EACCES'].includes(e?.code);
  let pending=null,refusedSince=null;
  function cancelSwap(){
    if(!pending)return;
    for(const h of pending.handles)try{timers.clear(h);}catch{}
    pending=null;
  }
  function place(commit){
    const tries=timers?3:5;
    let refusal;
    for(let attempt=0;attempt<tries;attempt++){
      try{fs.renameSync(tmp,current);refusedSince=null;return true;}
      catch(err){
        if(!locked(err))throw err;
        refusal=err;
        if(attempt<tries-1)Atomics.wait(new Int32Array(new SharedArrayBuffer(4)),0,0,4<<attempt);
      }
    }
    if(!timers)throw refusal;
    const t=mono();
    if(refusedSince===null)refusedSince=t;
    else if(t-refusedSince>=1000){refusedSince=t;throw refusal;}
    const job={handles:[]};
    pending=job;
    for(const ms of [40,120,280,600])job.handles.push(timers.set(()=>{
      if(pending!==job)return;
      try{fs.renameSync(tmp,current);}
      catch(err){
        if(ms<600&&locked(err))return;
        cancelSwap();refusedSince=null;failures++;snapshotFailures++;
        note('snapshot not placed · '+where(err));
        return;
      }
      cancelSwap();refusedSince=null;commit();
    },ms));
    return false;
  }
  const win=global.window={evidenceObserver:true};
  for(const name of ['levels','stocks','flows','model','research'])
    require(path.join(__dirname,'static','insight-'+name+'.js'));
  const calc=win.ApexEvidence.create(), history=win.ApexResearch.create();
  const current=path.join(dir,'current.json'), tmp=path.join(dir,'snapshot-'+process.pid+'.tmp');
  function get(p){
    try{ if(fs.statSync(p).size<=1500000)return JSON.parse(fs.readFileSync(p,'utf8')); }catch{}
    return null;
  }
  // A side file is read again only when it has changed. Missing or half-written is null, and
  // the next call tries again.
  const sideFiles=new Map();
  function side(name){
    const p=path.join(live,name+suffix+'.json');
    try{
      const {size,mtimeMs,ctimeMs}=fs.statSync(p),mark=size+'/'+mtimeMs+'/'+ctimeMs,had=sideFiles.get(name);
      if(Number.isFinite(mtimeMs)&&had?.mark===mark)return had.data;
      const data=size<=1500000?JSON.parse(fs.readFileSync(p,'utf8')):null;
      sideFiles.set(name,{mark,data});
      return data;
    }catch{sideFiles.delete(name);return null;}
  }
  // The page's side files, for the one call kept with a trade's stages (insight-model.js
  // callMark). Looked at once a second and only while a trade is held, so a flat session pays
  // nothing. The same tests as the page (panels.js matchesFill, app.js LAB_FRESH_S): another
  // fill's file, an old one or yesterday's is a missing reading, never a zero.
  let panelAt=null,lab=null,labAt=0;
  function panelData(s,sec){
    const p=s.pos;
    if(!p){win.apexPanelData=undefined;panelAt=null;lab=null;return;}
    const mark=sec+'/'+p.key+'/'+p.t_in;
    if(panelAt===mark)return;
    const opened=panelAt===null||panelAt.slice(panelAt.indexOf('/'))!==mark.slice(mark.indexOf('/'));
    panelAt=mark;
    const t=s.published_s,day=s.now.slice(0,10),book=p.src||s.champion;
    const fresh=(at,limit)=>Number.isFinite(at)&&t-at<=limit&&at-t<=1;
    const ours=(v,key,rr)=>key===p.key&&rr===p.rr&&v.trade.t_in===p.t_in&&v.trade.strike===p.strike&&
      v.trade.book===book&&v.made>=p.t_in;
    const minute=c=>/^\d\d:\d\d/.test(c)?60*c.slice(0,2)+Number(c.slice(3,5)):NaN;
    const take=(name,test)=>{const v=side(name);try{return v?.ok===true&&test(v)?v:null;}catch{return null;}};
    // The forecaster rewrites its file about once a second; its lean is for minutes ahead.
    if(opened||sec-labAt>=5||sec<labAt){
      labAt=sec;
      lab=take('forecast_lab',v=>v.date===day);
    }
    win.apexPanelData={side:win.apexSideWatch,
      hold:take('premium_hold',v=>v.day===day&&Math.abs(minute(s.now.slice(11,16))-minute(v.t))<=3),
      agree:take('agree',v=>v.day===day&&v.trade.open===true&&fresh(v.made,Infinity)&&ours(v,v.trade.key,v.trade.rr)),
      card:take('trade_card',v=>v.held===true&&fresh(v.made,12)&&ours(v,v.trade.name,v.trade.side)),
      lab:lab&&fresh(lab.t,10)?lab:null};
  }
  // The snapshot's bytes. encoder() copies what it has already written instead of printing it
  // again. The plain way checks it on the first snapshot and every ten minutes; one difference,
  // or any error, and this process stays with the plain way.
  const quick=encoder(win.ApexResearch.origin);
  let quickOn=true,quickCheck=0;
  function encode(pack,sec){
    if(quickOn)try{
      const bytes=quick(pack);
      if(sec<quickCheck)return bytes;
      const plain=Buffer.from(JSON.stringify(pack));
      if(plain.equals(bytes)){quickCheck=sec+600;return bytes;}
      quickOn=false;note('snapshot encoder differs from the plain way · plain way from now on');
      return plain;
    }catch(e){quickOn=false;note('snapshot encoder stopped · plain way from now on · '+where(e));}
    return Buffer.from(JSON.stringify(pack));
  }
  let restore=get(current), last=0, loaded=0, lastTx='', wrote=0, disk=null;
  note('started · process '+process.pid+(process.version?' · node '+process.version:'')+
    (restore?' · snapshot on disk for '+String(restore.day).slice(0,10):' · no usable snapshot on disk'));
  // Only a successful append acknowledges a stage. Compare immutable
  // stage references, never serialise the entire journal on a warm tick.
  const stageSeen=new Map(), kinds=['fill','first','decision','close'];
  let writtenRevision=0, lastAnalysis=null, owed=false, buildChanges=0;
  function remember(stages){
    for(const [id,st] of stages)stageSeen.set(id,kinds.map(k=>st[k]));
    while(stageSeen.size>64)stageSeen.delete(stageSeen.keys().next().value);
  }
  let failures=0, skipped=0, previousSeq=0, starts=1, capped=false;
  let ageRejected=0, gaps=0, reordered=0, session='', seqResets=0;
  let detailFailures=0,snapshotFailures=0,logged=0,loggedTx='';
  let restoreFailures=0,inputRejected=0,lastLagValid,loggedLagValid;
  const build='171.1'; // wire protocol, not a source identifier
  const tag=process.env?.APEX_GATEWAY_BUILD_ID;
  const gatewayBuild=typeof tag==='string' && /^[a-f0-9]{8}$/.test(tag)?tag:null;
  const worker=process.env?.APEX_OBSERVER_NS;
  const evidenceSchema=185;
  const budget=128*1024*1024;
  const ist=t=>new Date((t+19800)*1000).toISOString().slice(0,10);
  const count=x=>Number.isSafeInteger(x)&&x>=0?x:0;
  // A malformed recovered series can disable every future publication, or
  // produce a snapshot the dashboard must reject until the session ends.
  // Check once on recovery, including inactive flat epochs and the prior fill.
  function recoverable(a,day,at){
    const c=a?.counts,sec=a?.terminal===true&&a.paused===true?c?.last:Math.floor(at),open=Date.parse(day+'T09:15:00+05:30')/1000;
    const valid=x=>count(x)===x;
    if(!valid(sec)||sec>Math.floor(at))return false;
    function series(r){
      if(!r||!valid(r.n)||!valid(r.expected)||r.n>r.expected||r.n>c.n||
         !valid(r.paused)||r.paused>r.n||
         (r.n?(!valid(r.last)||r.last>sec||r.last<c.first+r.n-1):r.last!==null))return false;
      const active=r.n-r.paused;
      return [r.full,r.depth,r.complete,r.any].every(x=>valid(x)&&x<=active)&&r.full<=r.depth&&
        Array.isArray(r.factors)&&r.factors.length===6&&r.factors.every(x=>valid(x)&&x>=r.complete&&x<=active);
    }
    return c&&valid(c.first)&&c.first>=open-2&&c.open===open&&c.last===sec&&series(c)&&c.n>0&&
      c.expected===Math.max(c.n,sec-open+1)&&c.missing===c.expected-c.n&&
      ['CE','PE','held'].every(k=>series(c.byReference?.[k]))&&
      (c.fill==null||series(c.fill))&&
      (c.flatStrikes==null||Array.isArray(c.flatStrikes)&&c.flatStrikes.length<=12&&
        c.flatStrikes.every(r=>series(r?.CE)&&series(r.PE)))&&
      Array.isArray(a.series)&&a.series.length<=361&&a.series.every(r=>Array.isArray(r)&&Number.isFinite(r[0])&&r[0]<=at)&&
      Array.isArray(a.ledger)&&a.ledger.length<=24&&a.ledger.every(r=>typeof r?.id==='string'&&r.decision<=at)&&
      Array.isArray(a.markers)&&a.markers.length<=400&&a.markers.every(t=>Number.isFinite(t)&&t<=at)&&
      (a.peak==null||Array.isArray(a.peak.values)&&a.peak.values.length===6&&Number.isFinite(a.peak.netRs)&&a.peak.at<=at);
  }
  function startDay(day,now){
    session=day;stageSeen.clear();owed=false;lastAnalysis=null;
    // A regressive first delivery must not discard the recovered watermark.
    // Never restore an invalid, future, wrong-build or other-session snapshot.
    // docs/186 B4: another gateway build costs only the saved analysis, not the journal or health.
    const sameGateway=!gatewayBuild || !restore?.gatewayBuild || restore.gatewayBuild===gatewayBuild;
    const valid=restore?.version===1 && restore.build===build && restore.day===day &&
      Number.isFinite(restore.at)&&restore.at>0&&restore.at<=now+.25&&ist(restore.at)===day&&
      typeof restore.tx==='string'&&restore.health&&Array.isArray(restore.journal?.entries);
    const found=!restore?'':valid?'':restore.day!==day?'from '+String(restore.day).slice(0,10):'not valid for this session';
    if(!valid)restore=null;
    const h=restore?.health||{};
    previousSeq=count(h.sequence);skipped=count(h.skipped);starts=1+count(h.starts);
    failures=count(h.failures);ageRejected=count(h.ageRejected);gaps=count(h.gaps);
    reordered=count(h.reordered);seqResets=count(h.seqResets);
    detailFailures=count(h.detailFailures);snapshotFailures=count(h.snapshotFailures);
    restoreFailures=count(h.restoreFailures);inputRejected=count(h.inputRejected);
    buildChanges=count(h.buildChanges);
    last=restore?.at||0;disk=null;capped=!!h.capped;
    if(restore){
      if(h.detailLogged){
        logged=Math.floor(last);loggedTx=restore.tx;loggedLagValid=h.lagValid;
      }
      // Invalid reference counts can throw on every subsequent sample.
      // Keep the independently validated fill journal and sequence watermark.
      if(!sameGateway){restore.analysis=null;buildChanges++;}
      else if(!recoverable(restore.analysis,day,last)){
        restore.analysis=null;restoreFailures++;failures++;
      }
    }
    win.niftyBreadth=(win.niftyBreadth||[]).filter(b=>b?.day===day);
    closeLog();
    note('session '+day+' · '+(restore?'carried on from '+new Date((restore.at+19800)*1000).toISOString().slice(11,19)+
      ' · start '+starts+(restore.analysis?'':' · saved analysis not usable, counters and journal kept'):
      found?'clean start · the snapshot on disk is '+found:'clean start'));
  }
  function advance(seq,accepted){
    // Rejected lines still prove receipt. They cannot establish a new stream
    // or move the watermark backwards and cause the same gap to be counted twice.
    if(seq===previousSeq||seq<previousSeq&&!accepted)return false;
    if(seq<previousSeq)seqResets++;
    if(previousSeq && seq>previousSeq+2){
      const gap=(seq-previousSeq)/2-1;
      gaps+=gap;skipped+=gap;
    }
    previousSeq=seq;
    return true;
  }
  function rejectInput(seq){
    if(!session)return;
    if(Number.isSafeInteger(seq)&&seq>0&&seq%2===0)advance(seq,false);
    inputRejected++;skipped++;
  }
  const lines=require('node:readline').createInterface({input:process.stdin,crlfDelay:Infinity});
  lines.on('line',line=>{
    let publishing=false;
    const tm=[mono(),0,0,0,0,0,0];
    try {
      const tab=line.indexOf('\t');
      if(tab<1)return;
      const seq=Number(line.slice(0,tab));
      let s;
      try{s=JSON.parse(line.slice(tab+1));}
      catch{rejectInput(seq);return;}
      tm[1]=mono();
      if(line.startsWith('anchors\t')){
        if(s?.day===ist(Date.now()/1000)&&Number.isFinite(s.made))
          win.niftyBreadth=[s,...(win.niftyBreadth||[])].slice(0,3);
        return;
      }
      if(s?.mode!=='live'||typeof s.now!=='string'||!/^\d{4}-\d{2}-\d{2} \d{2}:[0-5]\d:[0-5]\d$/.test(s.now)||
          !Number.isSafeInteger(seq)||seq<=0||seq%2){rejectInput(seq);return;}
      const now=Date.now()/1000,t=s.published_s,day=s.now.slice(0,10),clock=s.now.slice(11,16);
      const close=s.fo_close??'15:45';
      if(day!==ist(now)||!/^([01]\d|2[0-3]):[0-5]\d$/.test(close)){rejectInput(seq);return;}
      const terminal=s.phase==='CLOSED'||s.feed==='DONE';
      if(clock<'09:15'||clock>=close&&!terminal)return;
      if(day!==session)startDay(day,now);
      if(seq===previousSeq && t===last)return;
      const stamp=Date.parse(s.now.replace(' ','T')+'+05:30')/1000;
      const invalid=!Number.isFinite(t)||!Number.isFinite(stamp)||Math.abs(stamp-t)>2||t<=last;
      const old=!invalid&&(now-t>3||now-t<-.25);
      if(!advance(seq,!invalid&&!old)||invalid){reordered++;skipped++;return;}
      if(old){ageRejected++;skipped++;return;}
      const sec=Math.floor(t);
      last=t;
      if(!terminal && loaded!==sec){
        loaded=sec;
        const fresh=get(path.join(live,'nifty_breadth'+suffix+'.json'));
        const old=win.niftyBreadth||[];
        win.niftyBreadth=fresh?[fresh,...old.filter(b=>b.made!==fresh.made)].sort((a,b)=>b.made-a.made).slice(0,3):old;
        win.apexSideWatch=side('side_watch');
      }
      tm[2]=mono();
      const recovered=restore?.analysis;
      if(restore){
        calc.merge(s,restore.journal);
        if(restore.health.detailLogged)remember(calc.journal().stages);
        lastAnalysis=restore.analysis;
        restore=null;
      }
      const tx=identity(s),lagValid=win.ApexEvidence.validLag(s);
      // This second is already written and nothing about a trade changed: the reading below
      // only carries the histories forward and is thrown away, so its tables are not built.
      const repeat=wrote===sec&&lastTx===tx&&lagValid===lastLagValid&&!terminal&&!s.pos&&
        writtenRevision===calc.stageRevision()&&calc.idle?.()===true;
      panelData(s,sec);
      const f=calc.next(s,'CE',null,seq,worker,repeat);
      tm[3]=mono();
      const revision=calc.stageRevision();
      if(wrote===sec && lastTx===tx && lagValid===lastLagValid && writtenRevision===revision)return;
      // A terminal publication can carry a final sale. Keep only its
      // journal delta. It is never an extra second of market coverage.
      // docs/186 B5: a stage whose append failed is still owed on a terminal publication.
      if(terminal && (!lastAnalysis || writtenRevision===revision && !owed))return;
      const b=win.niftyBreadth.find(x=>x.day===day&&x.made<=t);
      const analysis=terminal?{...lastAnalysis,terminal:true,paused:true,rows:[],reason:'Session closed'}:
        history.sample(s,f,b,recovered);
      lastAnalysis=analysis;
      tm[4]=mono();
      const journal=calc.journal(), a=f.current;
      const detail=a.rows.map(r=>[r.budget,r.quality,r.value,r.quality?r.points:null,r.quality?null:r.reason.slice(0,110)]);
      // docs/181 sections 7 and 8: the source facts behind each vote. Bounded:
      // every fifth second while flat, every second while a trade is held.
      const vote=r=>{
        const rec=r.facts?.record, out={scope:(r.scope||'').slice(0,60)};
        if(rec && typeof rec==='object')for(const k of Object.keys(rec).slice(0,40)){
          const v=rec[k];
          if(typeof v==='number'?Number.isFinite(v):typeof v==='boolean'||v===null)out[k]=v;
          else if(typeof v==='string')out[k]=v.slice(0,60);
        }
        return out;
      };
      const votes=s.pos||sec%5===0?a.rows.map(vote):undefined;
      let three;
      try{three=win.ApexEvidence.dials(a).map(d=>d.text);}catch{three=undefined;}
      // docs/183 C-01, C-03: which recovery the calculator last ran, and each
      // trade-stage record in full on the row where it was written or amended,
      // so the journal alone can rebuild them with build and sequence.
      const stageRows=journal.stages.filter(([id,st])=>{
        const prior=stageSeen.get(id);
        return !prior || kinds.some((k,i)=>st[k]!==prior[i]);
      });
      const observed={at:t,w0:s.w0,day,build,evidenceSchema,gatewayBuild,worker,sequence:seq,received:now,stream:[s.reconnects,s.blackout?.gaps_today,b?.stream],
        recovery:calc.recovery?.(),stages:stageRows.length?stageRows:undefined,
        controller:a.context?.controller?.plan,exitPending:a.context?.exitPending?.since,order:a.context?.order?.leg,
        gaps,ageRejected,reordered,seqResets,detailFailures,snapshotFailures,inputRejected,restoreFailures,
        recorder:{state:s.health?.rec_state,backlog:s.health?.rec_backlog,dropped:s.health?.rec_dropped,
          packetErrors:s.health?.packet_errors},
        contract:[a.strike,a.side,a.qty],trade:s.pos?[s.pos.key,s.pos.t_in,s.pos.trigger_t,s.pos.src]:null,
        reading:[a.net,a.coverage,a.score,a.grade,a.essential,a.pending],detail,votes,dials:three,
        peers:a.context?.peers,
        other:!s.pos && f.other ? {contract:[f.other.strike,f.other.side,f.other.qty],
          reading:[f.other.net,f.other.coverage,f.other.score,f.other.grade,f.other.essential,f.other.pending],
          detail:f.other.rows.map(r=>[r.budget,r.quality,r.value,r.quality?r.points:null,r.quality?null:r.reason.slice(0,110)])}:null,
        activity:s.conductor?.inputs?.activity,halted:!!analysis.paused,skipped,
        guard:s.blackout?.on ? win.ApexEvidence.guardCause(s.blackout.why) : undefined,
        // Legacy prices[4] contains score points. Keep rupee P&L and its
        // clocks separately so a score cannot be read as proceeds.
        prices:(analysis.rows||[]).map(r=>[r.k,r.q,r.buy,r.bid,r.net,r.coverage,r.base,r.adverse,r.why]),
        heldExit:s.pos&&analysis.rows?.length?((r)=>({contract:r.k,units:r.q,paperEntry:s.pos.entry,
          bidSweep:r.bid??null,netRs:r.netRs??null,quoteAt:r.quoteAt??null,depthAt:r.depthAt??null,
          validUntil:r.validUntil??null}))(analysis.rows[0]):undefined,
        supplemental:analysis.ledger?.at(-1)?.id,peak:analysis.peak?.price,levels:analysis.series?.at(-1),entry:f.reviews.find(r=>r.held)?.entry?.at};
      // Detail and atomic snapshot are separate writes. A failed replacement
      // may be retried in the same second without duplicating the detail row.
      let detailLogged=!stageRows.length&&logged===sec&&loggedTx===tx&&lagValid===loggedLagValid;
      // A newly started observer may reuse a confirmed same-second detail.
      // Recheck the file for this receipt without reusing recovered bytes
      // as the budget for the next append.
      let receiptBytes=null;
      if(detailLogged&&disk===null){
        try{
          receiptBytes=fs.statSync(path.join(dir,day+'.jsonl')).size;
          if(!receiptBytes)detailLogged=false;
        }catch(e){
          if(e.code==='ENOENT')detailLogged=false;
          else{failures++;detailFailures++;}
        }
      }
      if(!detailLogged)try{
        const filename=path.join(dir,day+'.jsonl');
        if(disk===null){
          try{disk=fs.statSync(filename).size;}
          catch(e){if(e.code!=='ENOENT')throw e;disk=0;}
        }
        // Once a minute: the open record is still the file of that name and no shorter than counted.
        if(logFd!==null&&sec-logChecked>=60){
          logChecked=sec;
          let size=-1;
          try{size=fs.statSync(filename).size;}catch{}
          if(size<disk){closeLog();disk=size<0?0:size;}
        }
        const log=JSON.stringify(observed)+'\n',data=Buffer.from(log),length=data.length;
        if(disk+length<=budget){
          append(filename,log,data);tally.rows++;remember(stageRows);owed=false;disk+=length;logged=sec;loggedTx=tx;
          detailLogged=true;loggedLagValid=lagValid;
        }
        else{capped=true;owed=false;}   // docs/186 B5: a full log is not retried
      }catch{closeLog();disk=null;failures++;detailFailures++;owed=owed||stageRows.length>0;}
      tm[5]=mono();
      if(every>1 && detailLogged && !terminal && !s.pos && !stageRows.length && !pending && wrote && tx===lastTx &&
          lagValid===lastLagValid && revision===writtenRevision && sec-snapAt<every){wrote=sec;return;}
      publishing=true;
      // The candidates already contain both ATM readings. Do not duplicate them.
      const pack={version:1,build,day,at:t,tx,journal,analysis,evidenceSchema,gatewayBuild,
        held:s.pos?a:null,candidates:f.candidates?[...f.candidates]:[],
        health:{failures,detailFailures,snapshotFailures,skipped,gaps,ageRejected,reordered,seqResets,
          inputRejected,restoreFailures,buildChanges,detailLogged:detailLogged&&(disk??receiptBytes)!=null,
          lagValid,starts,capped,bytes:disk??receiptBytes,sequence:seq}};
      // Forward dated public market inputs, never a grade for a later quote.
      // A browser can lose these charts when the cash file is offline and
      // the separate price sampler is fresher than its current tab history.
      const src=win.ApexLevels.source?.(s);
      if(src?.route==='backup' && src.a?.expiry===s.w0 && s.feed==='LIVE' &&
          !analysis.paused && !s.blackout?.on && Number.isSafeInteger(s.blackout?.gaps_today)){
        const {day,made,generation,expiry,previous,second,future,options,marks,swings}=src.a;
        pack.chartInput={gaps:s.blackout.gaps_today,day,made,generation,expiry,previous,second,future,options,marks,swings};
      }
      // Keep this generation marker last. The gateway checks both ends of
      // the envelope even when a stale file has a recent modification time.
      pack.worker=worker;
      // Encode once: the same bytes are measured and written.
      let bytes=encode(pack,sec);
      if(pack.chartInput && bytes.length>1500000){
        delete pack.chartInput;bytes=encode(pack,sec);
      }
      if(bytes.length>1500000)throw Error('snapshot limit');
      cancelSwap();
      fs.writeFileSync(tmp,bytes);
      // Windows can deny a rename while the gateway briefly has the old
      // snapshot open. Retry only here, in the isolated observer, never on
      // the engine or gateway. Keep the original market timestamp.
      const commit=()=>{
        wrote=snapAt=sec;lastTx=tx;lastLagValid=lagValid;
        if(!terminal || detailLogged || capped)writtenRevision=revision;
      };
      if(place(commit))commit();
      tm[6]=mono();
    }catch(e){
      if(publishing)snapshotFailures++;
      if(++failures<=3||failures%60===0){
        if(sink)note('failure '+failures+(publishing?' writing the snapshot':'')+' · '+where(e));
        else console.error('Observer failure',failures,e.name);
      }
    }finally{account(tm,line);}
  });
  lines.on('close',()=>{
    // A swap still waiting for a reader gets one last try: it may be the session's final snapshot.
    if(pending){cancelSwap();try{fs.renameSync(tmp,current);}catch{}}
    closeLog();
    try{fs.unlinkSync(tmp);}catch{}
    if(tally.n)summary();
    note('input closed by the gateway after '+served+' publications · up '+Math.round((mono()-began)/1000)+' s');
  });
  if(typeof process.on==='function'){
    process.on('exit',code=>note('stopped · exit code '+code));
    process.on('uncaughtException',e=>{note('uncaught error, stopping · '+where(e));closeLog();process.exit(1);});
    process.on('unhandledRejection',e=>note('unhandled rejection · '+where(e)));
  }
  if(timers?.every){
    // A second that arrives over two seconds late with no slow publication to explain it:
    // this process was not run (starved, suspended or held in a memory collection).
    let due=mono()+1000,late=0;
    timers.every(()=>{
      const t=mono(),over=t-due;
      due=t+1000;
      if(over>2000&&t-slowEnd>over+1500&&(late++<10||late%60===0))
        note('not run for '+Math.round(over)+' ms between publications'+heap());
    },1000);
    timers.every(summary,900000);
  }
}
function identity(s){
  const p=s.pos;
  return JSON.stringify([s.mode,s.now.slice(0,10),s.w0,s.atm,s.reconnects,s.blackout?.gaps_today,
    p?.key,p?.t_in,p?.trigger_t,p?.src,p?.qty,s.trades?.[0]?.t_in,s.book?.capital,s.feed,!!s.blackout?.on,
    p?.entry,s.book?.capital_exact,s.book?.funded_cash,!!p?.unresolved,!!s.conductor?.inputs?.paused,!!p?.mark_stale]);
}
// JSON.stringify(pack) as bytes, for the one shape the observer writes. A snapshot repeats
// itself: ten candidate strikes share their stock, wing, level and pair tables, a ladder event
// appears in up to four places, and closed trades and past chart points never change again.
// Whatever was already printed is copied. The bytes are the same as the plain way's, always:
// tests/observer187.cjs and tests/observer_24dec.cjs compare them.
function encoder(origin){
  let out=Buffer.allocUnsafe(1<<20),n=0,text='',seen=new Map();
  // What cannot change once made: ladder events, journal records, all chart points but the last.
  const lasting=new WeakMap();
  const room=k=>{
    if(n+k<=out.length)return;
    const more=Buffer.allocUnsafe(Math.max(out.length*2,n+k));
    out.copy(more,0,0,n);out=more;
  };
  const flush=()=>{if(text){room(text.length*3);n+=out.write(text,n,'utf8');text='';}};
  const plain=v=>{text+=JSON.stringify(v);};
  // The first time through `print`, after that a copy of those bytes. For this snapshot only.
  function once(o,print){
    const at=seen.get(o);
    flush();
    if(at){const size=at[1]-at[0];room(size);out.copyWithin(n,at[0],at[1]);n+=size;return;}
    const from=n;
    print(o);flush();
    seen.set(o,[from,n]);
  }
  function keep(o,make){
    let b=lasting.get(o);
    if(!b)lasting.set(o,b=Buffer.from(make(o)));
    flush();room(b.length);b.copy(out,n);n+=b.length;
  }
  // Own keys in order, undefined left out, as JSON.stringify does.
  function object(o,special){
    let sep='{';
    for(const k of Object.keys(o)){
      const v=o[k];
      if(v===undefined)continue;
      text+=sep+JSON.stringify(k)+':';sep=',';
      const own=v!==null&&typeof v==='object'?special[k]:undefined;
      if(own)own(v);else plain(v);
    }
    text+=sep==='{'?'{}':'}';
  }
  function list(a,item){
    text+='[';
    for(let i=0;i<a.length;i++){
      if(i)text+=',';
      const v=a[i];
      if(v!==null&&typeof v==='object')item(v,i,a);else plain(v===undefined?null:v);
    }
    text+=']';
  }
  const shared=o=>once(o,plain);
  const rowParts={breakdown:shared,levels:shared,reactions:shared,matrix:shared,facts:shared};
  const row=r=>once(r,x=>object(x,rowParts));
  const reading=r=>object(r,{rows:a=>list(a,row)});
  const pulse=p=>once(p,x=>{
    const e=origin?.(x);
    if(!e){plain(x);return;}
    keep(e,v=>JSON.stringify(v).slice(0,-1));
    const {response,age,state,now}=x;
    text+=','+JSON.stringify({response,age,state,now}).slice(1);
  });
  const pulses=a=>list(a,pulse);
  const book={pulses,pulse,strongest:pulse};
  const queue={events:pulses,strongest:pulse,strongestAny:pulse};
  const analysis={books:a=>list(a,b=>object(b,book)),queue:q=>object(q,queue),
    series:a=>list(a,(r,i)=>{if(i===a.length-1)plain(r);else{
      let s=lasting.get(r);
      if(!s)lasting.set(r,s=JSON.stringify(r));
      text+=s;
    }})};
  const record=r=>keep(r,JSON.stringify);
  const stages={fill:record,first:record,decision:record,close:record};
  const pair=print=>e=>list(e,print);
  const journal={entries:a=>list(a,pair(record)),stages:a=>list(a,pair(st=>object(st,stages)))};
  const top={journal:j=>object(j,journal),analysis:a=>object(a,analysis),held:reading,
    candidates:a=>list(a,pair(reading))};
  return pack=>{
    n=0;text='';seen=new Map();
    object(pack,top);flush();
    seen=new Map();
    return out.subarray(0,n);
  };
}
module.exports={identity,main,encoder};
if(require.main===module){
  const background=(fn,ms)=>{const h=setInterval(fn,ms);h.unref?.();return h;};
  main(process.argv[2],process.argv[3],process.argv[4],{set:(fn,ms)=>setTimeout(fn,ms),clear:h=>clearTimeout(h),every:background});
}

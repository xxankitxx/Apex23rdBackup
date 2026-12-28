'use strict';
// One consumer of the public dashboard stream. No engine import, network or broker.
// stdin EOF is the lifetime boundary, including when the gateway exits abruptly.
const fs=require('node:fs'), path=require('node:path');
function main(dir,live,suffix='') {
  if(suffix!=='' && (!/^_[1-9]\d{0,4}$/.test(suffix) || Number(suffix.slice(1))>65535))
    throw Error('Invalid dashboard port suffix');
  const win=global.window={evidenceObserver:true};
  for(const name of ['levels','stocks','flows','model','research'])
    require(path.join(__dirname,'static','insight-'+name+'.js'));
  const calc=win.ApexEvidence.create(), history=win.ApexResearch.create();
  const current=path.join(dir,'current.json'), tmp=path.join(dir,'snapshot-'+process.pid+'.tmp');
  function get(p){
    try{ if(fs.statSync(p).size<=1500000)return JSON.parse(fs.readFileSync(p,'utf8')); }catch{}
    return null;
  }
  let restore=get(current), last=0, loaded=0, lastTx='', wrote=0, disk=null;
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
    try {
      const tab=line.indexOf('\t');
      if(tab<1)return;
      const seq=Number(line.slice(0,tab));
      let s;
      try{s=JSON.parse(line.slice(tab+1));}
      catch{rejectInput(seq);return;}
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
        win.apexSideWatch=get(path.join(live,'side_watch'+suffix+'.json'));
      }
      const recovered=restore?.analysis;
      if(restore){
        calc.merge(s,restore.journal);
        if(restore.health.detailLogged)remember(calc.journal().stages);
        lastAnalysis=restore.analysis;
        restore=null;
      }
      const f=calc.next(s,'CE',null,seq,worker);
      const tx=identity(s),lagValid=win.ApexEvidence.validLag(s),revision=calc.stageRevision();
      if(wrote===sec && lastTx===tx && lagValid===lastLagValid && writtenRevision===revision)return;
      // A terminal publication can carry a final sale. Keep only its
      // journal delta. It is never an extra second of market coverage.
      // docs/186 B5: a stage whose append failed is still owed on a terminal publication.
      if(terminal && (!lastAnalysis || writtenRevision===revision && !owed))return;
      const b=win.niftyBreadth.find(x=>x.day===day&&x.made<=t);
      const analysis=terminal?{...lastAnalysis,terminal:true,paused:true,rows:[],reason:'Session closed'}:
        history.sample(s,f,b,recovered);
      lastAnalysis=analysis;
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
        const log=JSON.stringify(observed)+'\n',length=Buffer.byteLength(log);
        if(disk+length<=budget){
          fs.appendFileSync(filename,log);remember(stageRows);owed=false;disk+=length;logged=sec;loggedTx=tx;
          detailLogged=true;loggedLagValid=lagValid;
        }
        else{capped=true;owed=false;}   // docs/186 B5: a full log is not retried
      }catch{disk=null;failures++;detailFailures++;owed=owed||stageRows.length>0;}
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
      let str=JSON.stringify(pack);
      if(pack.chartInput && Buffer.byteLength(str)>1500000){
        delete pack.chartInput;str=JSON.stringify(pack);
      }
      if(Buffer.byteLength(str)>1500000)throw Error('snapshot limit');
      fs.writeFileSync(tmp,str);
    // Windows can deny a rename while the gateway briefly has the old
    // snapshot open. Retry only here, in the isolated observer, never on
    // the engine or gateway. Keep the original market timestamp.
    for(let attempt=0;;attempt++){
      try{fs.renameSync(tmp,current);break;}
      catch(err){
        if(attempt>=4 || !['EPERM','EBUSY','EACCES'].includes(err.code))throw err;
        Atomics.wait(new Int32Array(new SharedArrayBuffer(4)),0,0,4<<attempt);
      }
    }
      wrote=sec;lastTx=tx;lastLagValid=lagValid;
      if(!terminal || detailLogged || capped)writtenRevision=revision;
    }catch(e){
      if(publishing)snapshotFailures++;
      if(++failures<=3||failures%60===0)console.error('Observer failure',failures,e.name);
    }
  });
  lines.on('close',()=>{try{fs.unlinkSync(tmp);}catch{}});
}
function identity(s){
  const p=s.pos;
  return JSON.stringify([s.mode,s.now.slice(0,10),s.w0,s.atm,s.reconnects,s.blackout?.gaps_today,
    p?.key,p?.t_in,p?.trigger_t,p?.src,p?.qty,s.trades?.[0]?.t_in,s.book?.capital,s.feed,!!s.blackout?.on,
    p?.entry,s.book?.capital_exact,s.book?.funded_cash,!!p?.unresolved,!!s.conductor?.inputs?.paused,!!p?.mark_stale]);
}
module.exports={identity,main};
if(require.main===module)main(process.argv[2],process.argv[3],process.argv[4]);

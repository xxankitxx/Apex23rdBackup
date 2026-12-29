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
  // Stages show elapsed times including waits. Only process.cpuUsage()
  // measures processor time.
  const stageNames=['parse','files','calc','sample','row','snapshot'];
  let slowLogged=0,slowHeld=0,slowNext=0,slowEnd=0,served=0;
  const usage=()=>{try{return process.cpuUsage();}catch{return null;}};
  const freshTally=()=>({since:mono(),n:0,rows:0,total:0,worst:0,stage:stageNames.map(()=>0),cpu:usage(),
    steady:{worst:0},entry:{worst:0},wide:{worst:0},held:{worst:0},over20:0,over40:0,over200:0});
  let tally=freshTally(),firstState=true;
  let previousPosition=null;
  // Deliveries are asynchronous. Report only the collection time actually
  // observed *inside* the worst handler interval. Never force collection
  // or synchronously inspect the heap on the quote path.
  let collections=null;
  if(typeof process.on==='function')try{
    const {PerformanceObserver}=require('node:perf_hooks');
    collections=new PerformanceObserver(events=>{
      const entries=events.getEntries();
      overlap(tally,entries);
      overlap(tally.steady,entries);
      overlap(tally.entry,entries);
      overlap(tally.wide,entries);
      overlap(tally.held,entries);
    });
    collections.observe({entryTypes:['gc']});
  }catch{collections=null;}
  // A sub-second pause can cross a publication interval. Keep the timings
  // of that specific line, never the payload, until the normal summary.
  function peakParts(t){
    if(!t.peak)return '';
    let prev=t.peak[0];
    const ms=stageNames.map((_,i)=>{
      const end=t.peak[i+1];
      if(!end)return '-';
      const elapsed=end-prev;prev=end;
      return Math.round(elapsed);
    });
    let part=' · peak seq '+t.seq+' stages ms '+ms.join('/');
    if(t.peak.length===11)part+=' (encode/write/swap '+[8,9,10].map(i=>Math.round(t.peak[i]-t.peak[i-1])).join('/')+')';
    if(t.gcMs>0)part+=' · GC overlap '+t.gcMs.toFixed(1)+' ms';
    return part;
  }
  // Separate cold entry, continuing position and wide-chain peaks so a
  // larger startup callback cannot erase the phase evidence for a trade.
  function specificPeak(label,t){
    const a=t.peak;
    if(!a)return '';
    const parts=a.recordEnd==null?'':' scores/books/record '+[
      a.scoreEnd-a.scoreStart,a.booksEnd-a.scoreEnd,a.recordEnd-a.booksEnd
    ].map(v=>v.toFixed(2)).join('/');
    return ' · '+label+' '+t.worst.toFixed(2)+' ms ('+a.width+' rows)'+peakParts(t)+parts;
  }
  function summary(){
    const t=tally,secs=Math.max(1,(mono()-t.since)/1000);
    let cpu='';
    try{if(t.cpu){const c=process.cpuUsage(t.cpu);cpu=' · whole process CPU '+((c.user+c.system)/1000/secs).toFixed(0)+' ms';}}catch{}
    if(t.n)note('work over '+Math.round(secs)+' s: '+t.n+' publications, '+t.rows+' rows · elapsed ms a second: '+
      stageNames.map((k,i)=>k+' '+(t.stage[i]/secs).toFixed(1)).join(', ')+', all '+(t.total/secs).toFixed(1)+cpu+
      ' · slowest publication '+t.worst.toFixed(0)+' ms'+peakParts(t)+
      (t.steady.peak && t.steady.peak!==t.peak?
        ' · after first '+t.steady.worst.toFixed(1)+' ms'+peakParts(t.steady):'')+
      ' · states >=20/40/200 ms '+t.over20+'/'+t.over40+'/'+t.over200+heap()+
      specificPeak('first held',t.entry)+specificPeak('continuing',t.held)+specificPeak('wide',t.wide));
    tally=freshTally();
  }
  // tm: [start, end of parse, files, calc, sample, row, snapshot]; 0 = stage not reached.
  function retainPeak(target,tm,line,total){
    target.worst=total;target.peak=tm;
    if(collections){
      target.until=performance.now();target.from=target.until-total;target.gcMs=0;
    }
    const tab=line.indexOf('\t'),seq=tab>0&&tab<=16?Number(line.slice(0,tab)):NaN;
    target.seq=Number.isSafeInteger(seq)?seq:line.startsWith('anchors\t')?'anchors':'unknown';
  }
  function account(tm,line){
    const end=mono(),total=end-tm[0];
    let prev=tm[0],parts='';
    for(let i=1;i<7;i++)if(tm[i]){
      tally.stage[i-1]+=tm[i]-prev;
      if(total>1000)parts+=(parts?', ':'')+stageNames[i-1]+' '+Math.round(tm[i]-prev);
      prev=tm[i];
    }
    tally.n++;tally.total+=total;served++;
    // Anchors arrive on their own line. Only an accepted state reaches
    // the file phase. Keep cold module setup from masking a later stall.
    if(tm[2]){
      if(total>=20)tally.over20++;
      if(total>=40)tally.over40++;
      if(total>=200)tally.over200++;
      if(!firstState && total>tally.steady.worst)retainPeak(tally.steady,tm,line,total);
      if(tm.entry && total>tally.entry.worst)retainPeak(tally.entry,tm,line,total);
      if(tm.held && total>tally.held.worst)retainPeak(tally.held,tm,line,total);
      if(tm.width>=100 && total>tally.wide.worst)retainPeak(tally.wide,tm,line,total);
      firstState=false;
    }
    if(total>tally.worst)retainPeak(tally,tm,line,total);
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
    try{for(let done=0;done<data.length;){
      const n=fs.writeSync(logFd,data,done,data.length-done);
      if(!(n>0))throw Error('Day record write made no progress');
      done+=n;
    }}
    catch(e){closeLog();throw e;}
  }
  // How often the whole snapshot is written while no trade is held and nothing about a trade
  // changed. The day's row is written every second whatever this is. One second unless the
  // gateway says otherwise: the dashboard calls a snapshot over 2.2 s old stale.
  const every=(n=>Number.isSafeInteger(n)&&n>=1&&n<=10?n:1)(Number(process.env?.APEX_OBSERVER_SNAPSHOT_S));
  let snapAt=0;
  // Windows refuses the swap while any other program has current.json open.
  // Three immediate tries, then timed retries between publications,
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
      }
    }
    if(!timers)throw refusal;
    const t=mono();
    if(refusedSince===null)refusedSince=t;
    else if(t-refusedSince>=1000){refusedSince=t;throw refusal;}
    const job={handles:[]};
    pending=job;
    for(const ms of [4,12,40,120,280,600])job.handles.push(timers.set(()=>{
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
  for(const name of ['levels','stocks','flows','model','research','extremes'])
    require(path.join(__dirname,'static','insight-'+name+'.js'));
  require(path.join(__dirname,'static','sr-history.js'));
  // The rank pair, three level accounts and three premium accounts share the observer.
  // No extra market reader or score calculation. The browser never owns a book.
  const books=[];
  let premiumLab=null,labFile=null;
  // Separate diagnostics. Never borrow a book's journal or change the
  // transaction revision, snapshot cadence, or last accepted sequence.
  let researchSettings=null,forward=null,forwardFile=null,forwardView=null,ordinal=0,lastBreaks='';
  let paperDirty=false, rankCheckpoint=null, srObserver=null, paperGeneration=0, receiptDue=false;
  if(process.env?.APEX_SR_PAPER)try{
    require(path.join(__dirname,'static','sr-paper.js'));
    const settings=JSON.parse(process.env.APEX_SR_PAPER);
    for(const ranking of ['raw','weighted']){
      const raw=ranking==='raw';
      try{
        const account=win.ApexSRPaper.create({...settings,ranking});
        books.push({ranking,account,field:raw?'srPaper':'srPaperWeighted',prefix:raw?'sr-paper-':'sr-paper-weighted-'});
      }catch(e){note('S/R '+ranking+' unavailable · '+where(e));}
    }
    // Three level books (29 Dec). Each owns its cash and journal; a fault in one, or in
    // their file, leaves the score-record pair above and the evidence stream running.
    try{
      require(path.join(__dirname,'static','sr-level-books.js'));
      for(const k of Object.values(win.ApexSRLevelBooks.MODES)){
        try{
          const account=win.ApexSRLevelBooks.create({...settings,mode:k.mode});
          books.push({ranking:k.mode,level:true,account,field:k.field,prefix:k.prefix});
        }catch(e){note('S/R '+k.mode+' unavailable · '+where(e));}
      }
    }catch(e){note('S/R level books unavailable · '+where(e));}
    try{
      require(path.join(__dirname,'static','premium-lab.js'));
      premiumLab=win.ApexPremiumLab.create(settings);
      for(const ranking of win.ApexPremiumLab.modes)try{
        const account=win.ApexSRPaper.createResearch(settings,premiumLab.strategy(ranking));
        const field='lab'+ranking[0].toUpperCase()+ranking.slice(1);
        books.push({ranking,lab:true,account,field,prefix:'premium-'+ranking+'-'});
      }catch(e){note('Premium '+ranking+' unavailable · '+where(e));}
    }catch(e){note('Premium comparisons unavailable · '+where(e));}
    try{
      for(const name of ['discovery234','execution234','forward234'])
        require(path.join(__dirname,'static',name+'.js'));
      researchSettings=settings;
    }catch(e){note('Opportunity diagnostics unavailable · '+where(e));}
  }catch(e){note('S/R experiment unavailable · '+where(e));}
  function checkpoint(file){
    const size=fs.statSync(file).size, bytes=Buffer.alloc(Math.min(65536,size));
    const fd=fs.openSync(file,'r');
    try{
      if(fs.readSync(fd,bytes,0,bytes.length,size-bytes.length)!==bytes.length)throw Error('Short paper read');
    }finally{fs.closeSync(fd);}
    // A valid object with a missing last newline is still a torn journal.
    // Never concatenate the next observation onto an unterminated record.
    if(!bytes.length||bytes.at(-1)!==10)throw Error('Incomplete paper checkpoint');
    return JSON.parse(bytes.toString('utf8').split('\n').at(-2));
  }
  function stopForward(day,at,e){
    forward=null;forwardView={day,at,disabled:true,status:'Diagnostics unavailable · evidence withheld'};
    note('Opportunity diagnostics stopped · '+where(e));
  }
  function openForward(day,previous,now){
    forward=null;forwardView=null;ordinal=0;lastBreaks='';
    if(!researchSettings)return;
    try{
      forwardFile=path.join(dir,'opportunity-'+day+'.jsonl');
      if(fs.existsSync(forwardFile)){
        const tail=checkpoint(forwardFile);
        if(tail.day!==day||tail.v!==1||!Number.isFinite(tail.at)||tail.at>now+.25||
            !Number.isSafeInteger(tail.seq)||tail.seq<1)throw Error('Invalid diagnostic checkpoint');
        if(tail.kind==='finish'){
          forwardView={...tail.summary,ended:true,day,at:tail.at};return;
        }
        ordinal=tail.seq;
      }
      forward={lab:win.ApexForward234.create(researchSettings),starting:true,
        partial:!!(ordinal||previous?.srObserver)};
    }catch(e){stopForward(day,now,e);}
  }
  function forwardStep(s,f,terminal){
    if(!forward)return;
    const day=s.now.slice(0,10),at=s.published_s;
    try{
      const fault=[gaps,ageRejected,reordered,inputRejected,seqResets].join('/');
      const views={};
      for(const b of books)views[b.field]=b.account.snapshot();
      const br=premiumLab?.snapshot();
      const {rows,x}=forward.lab.step(s,f,views,terminal,!br?.disabled?br?.latest:null,
        !!lastBreaks&&lastBreaks!==fault,premiumLab?.publishedRows?.(s));
      lastBreaks=fault;
      if(forward.starting){
        rows.unshift({kind:'start',partial:forward.partial,build:gatewayBuild,cash:researchSettings.start,
          settings:researchSettings,close:s.fo_close??'15:45'});
        forward.starting=false;
      }
      if(forward.partial)x.partial=true;
      forwardView=x;
      if(terminal)rows.push({kind:'finish',summary:x,coverage:{gaps,ageRejected,reordered,inputRejected,seqResets}});
      if(rows.length){
        const lines=rows.map(row=>JSON.stringify({...row,day,at,v:1,seq:++ordinal})).join('\n')+'\n';
        if(Buffer.byteLength(lines)>131072)throw Error('Oversized diagnostic batch');
        fs.appendFileSync(forwardFile,lines);
      }
      if(terminal)forward=null;
    }catch(e){stopForward(day,at,e);}
  }
  function openPaper(day,previous,now){
    paperDirty=false;rankCheckpoint=null;srObserver=null;paperGeneration++;
    if(!books.length)return;
    receiptDue=true;
    openForward(day,previous,now);
    // A process may have been interrupted between appending a book event
    // and swapping the dashboard snapshot. Recover each ledger separately.
    function coverage(o,at){
      if(o&&o.lastAt===at&&Number.isFinite(at)&&at<=now+.25&&Number.isFinite(o.firstAt)&&
          o.firstAt>0&&o.firstAt<=at&&
          ist(o.firstAt)===day&&o.publications>0&&
          ['publications','gapCount','guardCount','restarts','publicationGaps'].every(k=>count(o[k])===o[k])&&
          (!srObserver||at>srObserver.lastAt))srObserver={...o};
    }
    coverage(previous?.srObserver,previous?.at);
    if(premiumLab)try{
      labFile=path.join(dir,'premium-decisions-'+day+'.jsonl');
      premiumLab.reset(day,previous?.premium);
      if(fs.existsSync(labFile)){
        const tail=checkpoint(labFile);
        if(tail.day!==day||tail.v!==1||!Number.isFinite(tail.at)||tail.at>now+.25||
            !['interval','break','mark','end'].includes(tail.kind))throw Error('Invalid premium checkpoint');
        // A terminal receipt can safely reach disk before current.json is replaced.
        if(tail.kind==='end'&&!previous?.premium?.ended)
          premiumLab.reset(day,{day,at:tail.at,ended:true,breaks:tail.breaks,seen:tail.seen,
            warning:'Session closed · dashboard restored from the journal'});
      }
    }catch(e){premiumLab.fail();note('Premium reset failed · '+where(e));}
    for(const b of books){
      const a=b.account;
      b.file=path.join(dir,b.prefix+day+'.jsonl');
      b.initial=false;
      try{
        let latest=previous?.[b.field];
        if(fs.existsSync(b.file)){
          const record=checkpoint(b.file);
          const row=record.account;
          if(!row||row.day!==day||!Number.isFinite(row.at)||row.at>now+.25||
              (b.level?row.book!==b.field:(row.ranking??'raw')!==b.ranking))throw Error('Invalid paper checkpoint');
          if(!latest||row.at>latest.at)latest=row;
          if(latest.revision!==row.revision)throw Error('Paper journal disagreement');
          a.reset(day,latest,latest===previous?.[b.field]?previous.at:row.at);
          if(!a.snapshot().disabled){
            coverage(record.observer,row.at);
            if(record.gatewayBuild===gatewayBuild && record.srHistory?.last<=row.at &&
                record.srHistory.last>Math.max(previous?.srHistory?.last||0,rankCheckpoint?.last||0))
              rankCheckpoint=record.srHistory;
          }
        }else{
          if(latest?.revision>0||latest?.ranking||latest?.book)throw Error('Paper journal missing');
          a.reset(day,latest,previous?.at);
          b.initial=true;
        }
      }catch(e){
        a.reset(day);a.fail('Account recovery failed · figures withheld');
        note('S/R '+b.ranking+' recovery · '+where(e));
      }
    }
    if(srObserver){
      srObserver.restarts++;
      // A new gateway only accepts this worker's tag. Reissue the closed
      // receipt on the first fresh terminal publication after a restart,
      // without appending another market sample or closing any book twice.
      paperDirty=true;
    }
  }
  function paperStep(s,terminal,f){
    if(!books.length)return;
    const t=s.published_s, ranks=recentSR.snapshot();
    if(srObserver&&t<=srObserver.lastAt)return;
    if(!srObserver)srObserver={firstAt:t,lastAt:t,publications:0,gapCount:0,guardCount:0,restarts:0,
      close:s.fo_close??'15:45',publicationGaps:0,rankReadings:0,lastRankAt:null};
    const obs=srObserver;
    if(obs.publications&&(t-obs.lastAt>4.5||s.reconnects!==obs.reconnects||
        s.blackout?.gaps_today!==obs.blackoutGaps))obs.gapCount++;
    const guard=!!(s.blackout?.on||s.conductor?.inputs?.paused);
    if(guard&&!obs.guard)obs.guardCount++;
    obs.guard=guard;obs.reconnects=s.reconnects;obs.blackoutGaps=s.blackout?.gaps_today;
    obs.lastAt=t;obs.publications++;
    obs.publicationGaps=Math.max(obs.publicationGaps,gaps);
    obs.rejected=Math.max(count(obs.rejected),ageRejected+reordered+inputRejected);
    if(recentSR.rankableAt(t)){
      obs.rankReadings=count(obs.rankReadings)+1;obs.lastRankAt=t;
    }
    if(premiumLab)try{premiumLab.advance(s,f,terminal);}
    catch(e){premiumLab.fail();note('Premium analysis failed · '+where(e));}
    // All books see the same publication before any journal I/O.
    for(const b of books){
      try{b.account.observe(s,ranks,terminal);}
      catch(e){stopBook(b,e);}
    }
    if(premiumLab&&premiumLab.events().length)try{
      const lines=premiumLab.events().map(e=>JSON.stringify(e)).join('\n')+'\n';
      fs.appendFileSync(labFile,lines);premiumLab.logged();
    }catch(e){premiumLab.fail();note('Premium journal failed · '+where(e));}
    // All accounts have finished observing this publication. Only the
    // account and events vary between journal lines of each family. Share
    // the remaining bytes locally, never across publications. Appends and
    // their success or failure are still handled independently.
    let rankedTail,labTail;
    for(const b of books){
      const a=b.account, events=a.events();
      if(!b.initial&&!events.length)continue;
      const account=a.snapshot();
      if(account?.disabled)continue;
      try{
        // An opening checkpoint distinguishes an idle account from a missing one.
        const head=JSON.stringify({account,events});
        const tail=b.lab?(labTail??=JSON.stringify({gatewayBuild,observer:obs}).slice(1)):
          (rankedTail??=JSON.stringify({gatewayBuild,srHistory:ranks,observer:obs}).slice(1));
        const line=head.slice(0,-1)+','+tail+'\n';
        if(Buffer.byteLength(line)>60000)throw Error('Oversized paper event');
        fs.appendFileSync(b.file,line);
        a.logged();b.initial=false;
        paperDirty=true;paperGeneration++;
      }catch(e){stopBook(b,e);}
    }
    forwardStep(s,f,terminal);
    if(receiptDue){
      // One receipt per startup, after journals are open and every account has
      // consumed its first publication. A process existing is insufficient.
      const names=books.filter(b=>{
        const row=b.account.snapshot();
        return row?.at===t&&!row.disabled&&!b.initial&&(!b.lab||!premiumLab.snapshot()?.disabled);
      }).map(b=>b.field);
      note('paper accounts '+names.length+'/8 verified at '+s.now.slice(11)+' · '+names.join(', '));
      receiptDue=false;
    }
  }
  function stopBook(b,e){
    b.account.logged();b.account.fail('Paper data or event write failed · figures withheld');
    b.initial=false;paperDirty=true;paperGeneration++;
    note('S/R '+b.ranking+' stopped · '+where(e));
  }
  const recentSR=win.ApexSRHistory.create();
  // Once per observer start. A dashboard template edit must not split identical score histories.
  let scoreBuild=null;
  try{
    const digest=require('node:crypto').createHash('sha256');
    for(const name of ['levels','stocks','flows','model','research']){
      const source=fs.readFileSync(path.join(__dirname,'static','insight-'+name+'.js'),'utf8');
      digest.update(name+'\0'+source.replace(/\r\n/g,'\n')+'\0');
    }
    scoreBuild=digest.digest('hex').slice(0,24);
  }catch(e){note('Score history version unavailable');}
  const calc=win.ApexEvidence.create(), history=win.ApexResearch.create(), extremes=win.ApexExtremes.create();
  const current=path.join(dir,'current.json'), tmp=path.join(dir,'snapshot-'+process.pid+'.tmp');
  function get(p){
    try{ if(fs.statSync(p,{throwIfNoEntry:false})?.size<=1500000)return JSON.parse(fs.readFileSync(p,'utf8')); }catch{}
    return null;
  }
  // A side file is read again only when it has changed. Missing or half-written is null, and
  // the next call tries again.
  const sideFiles=new Map();
  function side(name){
    const p=path.join(live,name+suffix+'.json');
    try{
      const stat=fs.statSync(p,{throwIfNoEntry:false});
      if(!stat){sideFiles.delete(name);return null;}
      const {size,mtimeMs,ctimeMs}=stat,mark=size+'/'+mtimeMs+'/'+ctimeMs,had=sideFiles.get(name);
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
  const LAB_DISK_S=22;
  let panelAt=null,lab=null,labAt=0,panelWhy={};
  function panelData(s,sec){
    const p=s.pos;
    // Flat: the page's modules are given nothing, as before. The record below gets the two files
    // that say something about a contract nobody holds yet.
    if(!p)win.apexPanelData=undefined;
    const mark=sec+'/'+(p?p.key+'/'+p.t_in:'flat');
    if(panelAt===mark)return;
    const opened=panelAt===null||panelAt.slice(panelAt.indexOf('/'))!==mark.slice(mark.indexOf('/'));
    panelAt=mark;
    const t=s.published_s,day=s.now.slice(0,10),book=p?.src||s.champion;
    const fresh=(at,limit)=>Number.isFinite(at)&&t-at<=limit&&at-t<=1;
    const ours=(v,key,rr)=>key===p.key&&rr===p.rr&&v.trade.t_in===p.t_in&&v.trade.strike===p.strike&&
      v.trade.book===book&&v.made>=p.t_in;
    const minute=c=>/^\d\d:\d\d/.test(c)?60*c.slice(0,2)+Number(c.slice(3,5)):NaN;
    // Why a file was not used is kept for the day's record: never a silent blank.
    panelWhy={};
    const take=(name,test)=>{
      const v=side(name);let good=false;
      try{good=v?.ok===true&&test(v);}catch{}
      if(good)return v;
      panelWhy[name]=!v?'no file':v.ok!==true?'file says not ready':'file is old or of another trade';
      return null;
    };
    // The page gets the forecaster every second from the gateway's memory; the copy on disk is renewed every 15 s
    // (forecast_lab/live.py DISK_EVERY_S). Read every 5 s, so up to LAB_DISK_S old here. Its lean is for minutes ahead.
    if(opened||sec-labAt>=5||sec<labAt){
      labAt=sec;
      lab=take('forecast_lab',v=>v.day===day);
    }
    const hold=take('premium_hold',v=>v.day===day&&Math.abs(minute(s.now.slice(11,16))-minute(v.t))<=3);
    if(!p){flatPanel={side:win.apexSideWatch,hold,lab:lab&&fresh(lab.t,LAB_DISK_S)?lab:null,labOld:LAB_DISK_S};return;}
    win.apexPanelData={side:win.apexSideWatch,
      hold,
      agree:take('agree',v=>v.day===day&&v.trade.open===true&&fresh(v.made,Infinity)&&ours(v,v.trade.key,v.trade.rr)),
      card:take('trade_card',v=>v.held===true&&fresh(v.made,12)&&ours(v,v.trade.name,v.trade.side)),
      lab:lab&&fresh(lab.t,LAB_DISK_S)?lab:null,labOld:LAB_DISK_S};
  }
  let flatPanel={};
  const record=recorder(win,()=>panelWhy);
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
  const stageSeen=new Map(), kinds=['fill','first','verified','decision','close'];
  let writtenRevision=0, lastAnalysis=null, owed=false, buildChanges=0;
  function remember(stages){
    for(const [id,st] of stages)stageSeen.set(id,kinds.map(k=>st[k]));
    while(stageSeen.size>64)stageSeen.delete(stageSeen.keys().next().value);
  }
  let recordFaults=0;
  const recordFault=e=>{if(++recordFaults<=3)note('stage record · '+where(e));};
  let failures=0, skipped=0, previousSeq=0, starts=1, capped=false;
  let ageRejected=0, gaps=0, reordered=0, session='', seqResets=0;
  let detailFailures=0,snapshotFailures=0,logged=0,loggedTx='';
  let restoreFailures=0,inputRejected=0,lastLagValid,loggedLagValid;
  const build='171.1'; // wire protocol, not a source identifier
  const tag=process.env?.APEX_GATEWAY_BUILD_ID;
  const gatewayBuild=typeof tag==='string' && /^[a-f0-9]{8}$/.test(tag)?tag:null;
  const worker=process.env?.APEX_OBSERVER_NS;
  const evidenceSchema=185;
  const budget=192*1024*1024;   // 28 Dec: a row is about 45 % bigger since 26 Dec; 128 MiB left 0 to 9 % of room on a full day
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
    firstState=true;
    previousPosition=null;
    session=day;extremes.reset();recentSR.reset();stageSeen.clear();owed=false;lastAnalysis=null;record.reset();
    // A regressive first delivery must not discard the recovered watermark.
    // Never restore an invalid, future, wrong-build or other-session snapshot.
    // docs/186 B4: another gateway build costs only the saved analysis, not the journal or health.
    const sameGateway=!gatewayBuild || !restore?.gatewayBuild || restore.gatewayBuild===gatewayBuild;
    const valid=restore?.version===1 && restore.build===build && restore.day===day &&
      Number.isFinite(restore.at)&&restore.at>0&&restore.at<=now+.25&&ist(restore.at)===day&&
      typeof restore.tx==='string'&&restore.health&&Array.isArray(restore.journal?.entries);
    const found=!restore?'':valid?'':restore.day!==day?'from '+String(restore.day).slice(0,10):'not valid for this session';
    if(!valid)restore=null;
    openPaper(day,restore,now);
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
      if(!sameGateway){restore.analysis=null;restore.extremes=null;restore.srHistory=null;buildChanges++;}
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
      const position=s.pos&&!s.pos.adjustment?s.pos:null;
      tm.width=Array.isArray(s.heroes)?s.heroes.length:0;
      tm.entry=!!position && (!previousPosition || position.t_in!==previousPosition.t_in ||
        position.key!==previousPosition.key || position.src!==previousPosition.src ||
        position.trigger_t!==previousPosition.trigger_t);
      tm.held=!!position && !tm.entry;
      previousPosition=position;
      const detailTiming=!!position || tm.width>=100;
      const recovered=restore?.analysis;
      if(restore){
        calc.merge(s,restore.journal);
        if(restore.health.detailLogged)remember(calc.journal().stages);
        lastAnalysis=restore.analysis;
        if(restore.extremes && restore.extremes.last<=restore.at && !extremes.restore(restore.extremes,s))restoreFailures++;
        if(restore.srHistory && (!(restore.srHistory.last<=restore.at)||!recentSR.restore(restore.srHistory,s)))restoreFailures++;
        restore=null;
      }
      if(rankCheckpoint&&rankCheckpoint.last<=t){
        if(!recentSR.restore(rankCheckpoint,s))restoreFailures++;
        rankCheckpoint=null;
      }
      const tx=identity(s),lagValid=win.ApexEvidence.validLag(s);
      // This second is already written and nothing about a trade changed: the reading below
      // only carries the histories forward and is thrown away, so its tables are not built.
      const repeat=wrote===sec&&lastTx===tx&&lagValid===lastLagValid&&!terminal&&!s.pos&&
        writtenRevision===calc.stageRevision()&&calc.idle?.()===true;
      panelData(s,sec);
      // Exactly one immutable publication. Share input validation between
      // consumers, never account decisions, quote sizes or execution prices.
      win.observerInputs={state:s,heroes:null,quotes:null,source:null,candidateRows:null,heldCall:null,
        deferHeldText:!!s.pos && wrote===sec};
      if(detailTiming)tm.scoreStart=performance.now();
      const f=calc.next(s,'CE',null,seq,worker,repeat);
      if(detailTiming)tm.scoreEnd=performance.now();
      // Every accepted publication, including a change between journal seconds.
      // Persist both summaries with the next ordinary snapshot.
      extremes.observe(s,f.current);
      try{recentSR.observe(s,f.current);}catch(e){recordFault(e);}
      paperStep(s,terminal,f);
      if(detailTiming)tm.booksEnd=performance.now();
      // Memory only, and never a reason to lose the row or the snapshot.
      try{record.note(s,f,s.pos?win.apexPanelData:flatPanel,seq,now,calc.recovery?.());}catch(e){recordFault(e);}
      if(detailTiming)tm.recordEnd=performance.now();
      tm[3]=mono();
      const revision=calc.stageRevision();
      // A committed paper event is visible even if an earlier publication in
      // this second already produced a market sample. detailLogged below still
      // prevents a duplicate detail record for the same trade and wall second.
      if(wrote===sec && lastTx===tx && lagValid===lastLagValid && writtenRevision===revision && !paperDirty)return;
      // A same-second fill, new stage or paper event still needs the full
      // paragraph. Scores, histories, marks and account steps above always run.
      if(win.observerInputs.deferHeldText && f.current.text===null)
        f.current.text=win.ApexEvidence.describe(f.current);
      // A terminal publication can carry a final sale. Keep only its
      // journal delta. It is never an extra second of market coverage.
      // docs/186 B5: a stage whose append failed is still owed on a terminal publication.
      // A final paper receipt must reach the dashboard even when the main
      // account had no closing event. It adds no market sample or detail row.
      const paperCloseOnly=terminal && writtenRevision===revision && !owed && !record.owed();
      if(terminal && (!lastAnalysis || paperCloseOnly && !paperDirty))return;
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
      let kept={};
      try{kept=record.row(s,f,analysis,b,sec);}catch(e){recordFault(e);}
      const proof=r=>{
      const sr=r.rows[4], f=sr.facts;
      return {v:1,gradeVersion:r.gradeVersion,strictGrade:r.strictGrade,support:r.support,
        range:[r.directionLo,r.directionHi],direction:r.direction,
        checks:win.ApexEvidence.gradeChecks(r),overlap:r.rows.map(v=>v.overlap),
        ratio:Math.max(r.p,r.n)-3*(Math.min(r.p,r.n)+100-r.coverage),
        confirmation:r.rows[0].confirmation??null,counter:r.counter,
        avwap:r.rows[0].setup??{v:1,state:'unavailable',qualified:false,why:r.rows[0].reason?.slice(0,100)},
        level:[sr.remainingFor??null,sr.remainingAgainst??null],gaps:f?.gaps,continuity:f?.continuity,
        exit:r.exitVerdict??null};
    };
    const srPoint=recentSR.snapshot()?.rows?.[0];
    const observed={at:t,w0:s.w0,day,build,evidenceSchema,gatewayBuild,scoreBuild,worker,sequence:seq,received:now,stream:[s.reconnects,s.blackout?.gaps_today,b?.stream],
        srMarket:srPoint?.at===t?[srPoint.spot,srPoint.fut]:undefined,
        recovery:calc.recovery?.(),stages:stageRows.length?stageRows:undefined,
        controller:a.context?.controller?.plan,exitPending:a.context?.exitPending?.since,order:a.context?.order?.leg,
        gaps,ageRejected,reordered,seqResets,detailFailures,snapshotFailures,inputRejected,restoreFailures,
        recorder:{state:s.health?.rec_state,backlog:s.health?.rec_backlog,dropped:s.health?.rec_dropped,
          packetErrors:s.health?.packet_errors},
        contract:[a.strike,a.side,a.qty],trade:s.pos?[s.pos.key,s.pos.t_in,s.pos.trigger_t,s.pos.src]:null,
        quoteClock:{lag:s.health?.lag_s??null,receivedAge:s.fut_age??null,print:s.fut_trade_stamp_s??null,
          printAge:s.fut_trade_age_s??null,guard:s.blackout?.on===true,feed:s.feed??null},
        gradeVersion:a.gradeVersion,reading:[a.net,a.coverage,a.score,a.grade,a.essential,a.pending],detail,votes,dials:three,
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
        supplemental:analysis.ledger?.at(-1)?.id,peak:analysis.peak?.price,levels:analysis.series?.at(-1),entry:f.reviews.find(r=>r.held)?.entry?.at,...kept,proof:proof(a),otherProof:!s.pos&&f.other?proof(f.other):undefined};
      // Detail and atomic snapshot are separate writes. A failed replacement
      // may be retried in the same second without duplicating the detail row.
      let detailLogged=!stageRows.length&&logged===sec&&loggedTx===tx&&lagValid===loggedLagValid;
      // A newly started observer may reuse a confirmed same-second detail.
      // Recheck the file for this receipt without reusing recovered bytes
      // as the budget for the next append.
      let receiptBytes=null;
      if((detailLogged||paperCloseOnly)&&disk===null){
        try{
          receiptBytes=fs.statSync(path.join(dir,day+'.jsonl')).size;
          if(!receiptBytes)detailLogged=false;
        }catch(e){
          if(e.code==='ENOENT')detailLogged=false;
          else{failures++;detailFailures++;}
        }
      }
      if(!detailLogged&&!paperCloseOnly)try{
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
          append(filename,log,data);tally.rows++;remember(stageRows);record.written();owed=false;disk+=length;logged=sec;loggedTx=tx;
          detailLogged=true;loggedLagValid=lagValid;
        }
        else{capped=true;owed=false;record.written();}   // docs/186 B5: a full log is not retried
      }catch{closeLog();disk=null;failures++;detailFailures++;owed=owed||stageRows.length>0;}
      tm[5]=mono();
      if(!paperDirty && every>1 && detailLogged && !terminal && !s.pos && !stageRows.length && !pending && wrote && tx===lastTx &&
          lagValid===lastLagValid && revision===writtenRevision && sec-snapAt<every){wrote=sec;return;}
      publishing=true;
      tm[7]=performance.now();
      // The candidates already contain both ATM readings. Do not duplicate them.
      const pack={version:1,build,day,at:t,tx,journal,analysis,evidenceSchema,gatewayBuild,
        extremes:extremes.snapshot(),srHistory:recentSR.snapshot(),held:s.pos?a:null,candidates:f.candidates?[...f.candidates]:[],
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
      if(books.length){
        for(const b of books)pack[b.field]=b.account.snapshot();
        if(premiumLab){
          const v=premiumLab.snapshot();
          // Do not restamp a stale market view as current. Only a status
          // without prices or the already closed summary may cross clocks.
          pack.premium=v?.disabled?{day,at:t,disabled:true,warning:v.warning}:
            terminal&&v?.ended&&v.at<t?{...v,closedAt:v.closedAt??v.at,at:t}:v;
        }
        pack.srObserver=srObserver;
        if(forwardView&&(forwardView.at===t||forwardView.ended||forwardView.disabled))
          pack.opportunity=forwardView;
      }
      // Keep this generation marker last. The gateway checks both ends of
      // the envelope even when a stale file has a recent modification time.
      pack.worker=worker;
      // Encode once: the same bytes are measured and written.
      let bytes=encode(pack,sec);
      if(pack.opportunity&&bytes.length>1500000){delete pack.opportunity;bytes=encode(pack,sec);}
      // Protect the existing charts and raw account under payload pressure.
      // Omitting a UI copy cannot affect either account or its event journal.
      if(premiumLab&&bytes.length>1500000){
        for(const b of books)if(b.lab)delete pack[b.field];
        delete pack.premium;bytes=encode(pack,sec);
      }
      for(const b of books)if(b.level && bytes.length>1500000 && pack[b.field]){delete pack[b.field];bytes=encode(pack,sec);}
      if(bytes.length>1500000 && pack.srPaperWeighted){
        delete pack.srPaperWeighted;delete pack.srObserver;bytes=encode(pack,sec);
      }
      if(pack.chartInput && bytes.length>1500000){
        delete pack.chartInput;bytes=encode(pack,sec);
      }
      // Keep the established dashboard available even if its optional
      // additions would exceed the gateway's payload limit.
      if(bytes.length>1500000 && pack.srPaper){delete pack.srPaper;bytes=encode(pack,sec);}
      if(bytes.length>1500000 && pack.srHistory){delete pack.srHistory;bytes=encode(pack,sec);}
      if(bytes.length>1500000)throw Error('snapshot limit');
      tm[8]=performance.now();
      cancelSwap();
      fs.writeFileSync(tmp,bytes);
      tm[9]=performance.now();
      // Windows can deny a rename while the gateway briefly has the old
      // snapshot open. Retry only here, in the isolated observer, never on
      // the engine or gateway. Keep the original market timestamp.
      const recorded=paperGeneration;
      const commit=()=>{
        if(recorded===paperGeneration)paperDirty=false;
        wrote=snapAt=sec;lastTx=tx;lastLagValid=lagValid;
        if(!terminal || detailLogged || capped)writtenRevision=revision;
      };
      if(place(commit))commit();
      tm[10]=performance.now();
      tm[6]=mono();
    }catch(e){
      if(publishing)snapshotFailures++;
      if(++failures<=3||failures%60===0){
        if(sink)note('failure '+failures+(publishing?' writing the snapshot':'')+' · '+where(e));
        else console.error('Observer failure',failures,e.name);
      }
    }finally{win.observerInputs=null;account(tm,line);}
  });
  lines.on('close',()=>{
    collections?.disconnect();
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
// docs/194 (25 Dec): what the call was made of, kept so that it can be checked later. DISPLAY RECORD ONLY: nothing
// here is read by the engine, the page or the snapshot. It lives in this process, beside the day's row.
//
//  every row    `rules`  the version of the call and the switches not at their standing side (insight-model.js SWITCH)
//  every row    `call`   [version, total, readings that answered, readings asked, value of each reading by CALL order]
//  a paused row `pause`  the cause on the screen
//  on a change  `input`  all causes, the feed delay, the age of every source, what last broke the stream and why
//  per trade    `vectors` one write-once record per stage, each in the row where it became known:
//    before   the last reading published AND delivered at or before the signal
//    signal   the first reading published at or after the signal and before the fill
//    fill     the first reading after the fill, within 2 s
//    first    the same when it came later than that. `fill` is then written as missing
//    late     one per reading that was empty at the fill, when it first answered. It never fills the hole in `fill`
//    sale     the last held reading at or before the sale
//  A stage nobody saw is written as {missing:true, why}. A later reading is never put in its place. After a restart
//  the new process can only add a `missing`; the earliest record of a stage in the file is the one that counts.
const VECTOR_SCHEMA=194;
function recorder(win,panelWhy=()=>({})){
  const BEFORE_AGE=2,FILL_LAG=2,SALE_AGE=5,KEEP_S=10,WAIT_S=900;
  const ok=x=>typeof x==='number'&&Number.isFinite(x);
  // Same decimal guard as the score journal. The fallback covers epoch
  // timestamps, ties and very large numbers. Keep the sign of small losses.
  const scale=[1,10,100,1000,10000];
  function near(x,d=3){
    if(!ok(x))return null;
    if(Number.isInteger(x))return x===0?0:x;
    const m=scale[d],r=x*m,n=Math.round(r);
    return Math.abs(r-n)<.4999 && Math.abs(n)<1e11?n/m:Number(x.toFixed(d));
  }
  const idOf=p=>JSON.stringify([p.key,p.t_in,p.src,p.trigger_t]);
  let frames=[],held=null,waiting=[],queue=[],done=new Set(),lastAt=null,stream='',counts='',broke=null,shown='',shownAt=0;
  function reset(){frames=[];held=null;waiting=[];queue=[];done=new Set();lastAt=null;stream='';counts='';broke=null;shown='';shownAt=0;}
  const E=()=>win.ApexEvidence;
  const causes=(s,a)=>win.ApexResearch.pauseCauses?.(s,a)??[];
  // What each source says about its own time. Seconds before the publication; negative = stamped ahead of the
  // laptop's clock. null = the source gave no time.
  function ages(s,x,b){
    const t=s.published_s,by=v=>ok(v)&&v>0?near(t-v,1):null;
    return {index:near(s.health?.lag_s,1),future:near(s.fut_age,1),futureTrade:near(s.fut_trade_age_s,1),
      greeks:near(s.greek_age_s,1),chain:by(s.chain_stamp_s),stocks:by(b?.made),forecast:by(s.forecast?.t),
      voice:by(s.voice?.t),side:by(x?.side?.made),lab:by(x?.lab?.t),agree:by(x?.agree?.made),card:by(x?.card?.made)};
  }
  // The reading's own raw input, its time, and for an empty one why it is empty. Raw on purpose: which forecast
  // row is used is the page's rule, so all rows of that side are kept with their strikes.
  // One dispatch for the cold entry path. Stop once the recorder's own
  // limit is reached. The page and its scores still use the complete inputs.
  // Parenthesized function expressions let V8 prepare first-fill code
  // at setup. No function is called and no market state is created here.
  const raw=(function raw(id,s,a,x,v){
    switch(id){
      case 'evidence': v.from={net:near(a?.net),cov:near(a?.coverage,1)};return a?.at;
      case 'winchance': v.from={p:s.pos?.win_chance?.p_show??s.pos?.win_chance?.p??null};return s.published_s;
      case 'reach':
        v.from={chips:(s.pos?.conviction?.chips_checked?.chips??s.pos?.conviction?.chips)?.slice?.(0,3).map(c=>c?.[1]??null)??null};
        return s.published_s;
      case 'forecast': {
        const rows=[];
        if(Array.isArray(s.forecast?.rows))for(const r of s.forecast.rows){
          if(r?.side!==a?.side)continue;
          rows.push([r.strike,r.tag,r.up,r.down]);
          if(rows.length===6)break;
        }
        v.from={rows};return s.forecast?.t;
      }
      case 'conditions': {
        const list=s.voice?.hold?.cond?.readings;
        v.from={dirs:Array.isArray(list)?list.slice(0,12).map(r=>r?.dir??null):null};return s.voice?.t;
      }
      case 'sidenow': v.from={side:s.voice?.now?.side??null,score:s.voice?.now?.score??null};return s.voice?.t;
      case 'books': {
        const b=x?.agree;
        if(!b){
          v.from={from:'conductor',rows:a?.context?.peers?.rows?.slice(0,12).map(r=>[r.book??r.name??null,r.state])??null};
          return s.published_s;
        }
        const held=[];
        for(const list of [b.agree,b.disagree]){
          if(!Array.isArray(list)){held.push(null);continue;}
          let count=0;
          for(const r of list)if(r?.held===true)count++;
          held.push(count);
        }
        v.from={from:'all books',agree:b.agree?.length??null,disagree:b.disagree?.length??null,held};
        return b.made;
      }
      case 'sidewatch':
        v.from={calls:x?.side?.calls??null,puts:x?.side?.puts??null,t:x?.side?.t??null,expiry:x?.side?.expiry??null};
        return x?.side?.made;
      case 'premium': {
        const list=x?.hold?.events,active=Array.isArray(list)?[]:null;
        if(active)for(const e of list){
          if(!e?.active)continue;
          active.push([e.side,e.strike]);
          if(active.length===8)break;
        }
        v.from={t:x?.hold?.t??null,expiry:x?.hold?.expiry??null,active};return null;
      }
      case 'desks': v.from={ready:x?.card?.ready??null};return x?.card?.made;
      case 'lab': {
        const path=[];
        if(Array.isArray(x?.lab?.path))for(const r of x.lab.path)
          if(r?.h===60||r?.h===120)path.push([r.h,near(r.mu),near(r.sd)]);
        v.from={path,stale:x?.lab?.stale??null,warm:x?.lab?.warm??null};return x?.lab?.t;
      }
    }
  });
  // Where the page's own age limit for a reading is kept (insight-model.js CALL.old).
  const LIMIT={forecast:'forecast',conditions:'voice',sidenow:'voice',sidewatch:'sidewatch',desks:'card',lab:'lab'};
  const FILE={sidewatch:'side',premium:'hold',desks:'card',lab:'lab'},NAME={hold:'premium_hold',card:'trade_card',lab:'forecast_lab',side:'side_watch'};
  function heldCall(s,a,x){
    const batch=win.observerInputs;
    const cached=s.pos && batch?.state===s ? batch.heldCall : null;
    return cached && cached.reading===a && cached.panel===x ? cached.value : null;
  }
  const vector=(function vector(m,call=null,a=m.a){
    const {s,x}=m,c=call??E().callTotal(s,a,x),out={};
    // Several inputs are stamped with this publication's epoch. Reuse its
    // rounded timestamp only on an exact match, never to decide eligibility.
    const stamp=near(s.published_s);
    for(const r of c.rows){
      const v=out[r.id]={v:near(r.x),at:null,age:null,from:null};
      let at;
      try{at=raw(r.id,s,a,x,v);}catch{v.from=null;}
      if(ok(at)){
        v.at=at===s.published_s?stamp:near(at);
        v.age=near(s.published_s-at,1);
      }
      if(r.weight!==1)v.weight=r.weight;
      if(r.x==null){const f=FILE[r.id],limit=r.id==='lab'&&x?.labOld||E().CALL.old[LIMIT[r.id]];v.why=f&&!x?.[f]?m.files[NAME[f]]||'no file':v.age>limit?'source is '+Math.round(v.age)+' s old':'source is there, it gives no reading';}
    }
    const h=(s.heroes||[]).find(r=>r?.rr===a.side&&r.strike===a.strike)??a.heldQuote;
    return {schema:VECTOR_SCHEMA,at:s.published_s,delivered:near(m.received),sequence:m.sequence,holding:!!s.pos,
      contract:[a.strike,a.side],call:{version:E().CALL.version,sw:E().turned(),total:near(c.total,1),n:c.n,of:c.of,state:c.bucket},readings:out,
      six:{net:near(a.net),coverage:near(a.coverage,1),score:near(a.score),grade:a.grade??null,gradeVersion:a.gradeVersion,strictGrade:a.strictGrade,essential:a.essential===true,pending:a.pending===true,
        rows:a.rows.map(r=>[r.id,r.budget,near(r.quality,4),r.quality?near(r.points):null,r.quality?null:String(r.reason||'').slice(0,110)])},
      size:{qty:a.qty??null,topBid:a.bidQty??null,test:a.sizeBasis??null,exit:a.exitVerdict??null},
      quote:h?{bid:h.bid??null,ask:h.ask??null,age:near(h.age_s),depthAge:near(h.depth_age_s)}:null,
      ages:ages(s,x,m.b),stockWeights:m.b?.asof??null};
  });
  const put=(function put(trade,stage,event,body,key=stage,age){
    const k=trade+'|'+key;
    if(done.has(k))return;
    done.add(k);while(done.size>800)done.delete(done.values().next().value);
    const item={trade,stage,event:ok(event)?event:null,...body};
    if(age!==undefined)item.age=age;
    queue.push(item);
  });
  const gap=(why,m)=>({schema:VECTOR_SCHEMA,missing:true,why,...(m?{nearest:m.s.published_s}:{})});
  const told=m=>'scores were paused: '+m.pause;
  const opened=(function opened(p,id,first){
    const t=p.trigger_t;
    if(!ok(t)||t<=0||t>p.t_in){put(id,'before',t,gap('the trade has no usable signal time'));put(id,'signal',t,gap('the trade has no usable signal time'));return;}
    // One step back only. An older reading behind a pause does not describe this signal.
    let before,signal;
    for(let i=frames.length-1;i>=0;i--){
      const m=frames[i];
      if(m.s.published_s<=t&&m.received<=t+.001){before=m;break;}
    }
    for(const m of frames){
      if(m.s.published_s>=t&&m.s.published_s<p.t_in){signal=m;break;}
    }
    // A single immutable publication may serve both stages. Each still
    // gets its own time checks, age, key and write-once queue entry.
    let captured;
    for(let i=0;i<2;i++){
      const m=i?signal:before,stage=i?'signal':'before';
      if(!m){
        put(id,stage,t,gap(first?'the recorder started after the signal':
          i?'bought before the next publication':'no reading in the 10 s before the signal'));
        continue;
      }
      const dt=t-m.s.published_s,a=m.all?.get(p.key);
      if(!i&&dt>BEFORE_AGE)put(id,stage,t,gap('the nearest reading was '+near(dt,1)+' s old',m));
      else if(m.pause)put(id,stage,t,gap(told(m),m));
      else if(!a)put(id,stage,t,gap('this contract was not among the candidates',m));
      else{
        if(!captured||before!==signal)captured=vector(m,a===m.a?m.flatCall:null,a);
        put(id,stage,t,captured,stage,near(Math.abs(dt)));
      }
    }
  });
  function note(s,f,x,sequence,received,recovery){
    const t=s.published_s,p=s.pos&&!s.pos.adjustment?s.pos:null,a=f?.current;
    const paused=s.pos?causes(s,a):f?.candidates?[]:causes(s,a);
    const b=(win.niftyBreadth||[]).find(v=>v?.made<=t)??null;
    // Which break the calculators last answered to, in words, with when it happened.
    const now=JSON.stringify([recovery?.hard,recovery?.soft]),key=(s.reconnects??0)+' reconnects, '+(s.blackout?.gaps_today??0)+' gaps';
    if(recovery&&now!==counts){
      if(counts||recovery.why!=='session')broke={at:t,why:recovery.why,kind:recovery.why==='session'||recovery.why==='expiry'||recovery.why==='clock'?'all cleared':'histories restarted',
        cause:recovery.why==='paused'?paused[0]??null:recovery.why==='gap'?'nothing arrived for '+near(t-lastAt,1)+' s':
          recovery.why==='stream'?stream+' became '+key:recovery.why};
      counts=now;
    }
    const first=lastAt===null;
    stream=key;lastAt=t;
    // A stage vector only uses the first raw match. Keep the exact flat
    // candidate prefix, or the held match anywhere in the original list.
    // The complete list has already been used for validation and execution.
    let heroes=s.heroes;
    if(Array.isArray(heroes)&&heroes.length>16){
      if(p&&a)heroes=[heroes.find(r=>r?.rr===a.side&&r.strike===a.strike)];
      else if(!s.pos && win.observerInputs?.state===s)heroes=win.observerInputs.candidateRows??heroes;
    }
    // Settlement reads the incoming trade list directly below. Historical
    // vectors only need the open position, never copies of every prior sale.
    const m={s:{published_s:t,now:s.now,mode:s.mode,w0:s.w0,pos:s.pos,health:s.health,forecast:s.forecast,voice:s.voice,heroes,
        fut_age:s.fut_age,fut_trade_age_s:s.fut_trade_age_s,greek_age_s:s.greek_age_s,chain_stamp_s:s.chain_stamp_s},
      a,all:f?.candidates,x,b:b?{made:b.made,asof:b.asof}:null,files:{...panelWhy()},pause:paused[0]??null,sequence,received};
    const id=p&&ok(p.t_in)?idOf(p):null;
    if(held&&held.id!==id){waiting.push({...held,left:t});held=null;while(waiting.length>4)waiting.shift();}
    if(id&&!held){
      const i=waiting.findIndex(w=>w.id===id);
      held=i<0?{id,seen:[],empty:null}:waiting.splice(i,1)[0];
      if(i<0)opened(p,id,first||!frames.length);
    }
    if(held){
      const good=!m.pause&&!a?.holdReason&&a?.at===t&&a.side===p.rr&&a.strike===p.strike;
      if(good&&!held.empty){
        const lag=near(t-p.t_in),on=lag<=FILL_LAG;
        const v=vector(m,heldCall(s,a,x));
        if(!on)put(id,'fill',p.t_in,gap('the first reading came '+near(lag,1)+' s after the fill',m));
        const stage=on?'fill':'first';
        put(id,stage,p.t_in,v,stage,lag);
        held.empty=Object.keys(v.readings).filter(k=>v.readings[k].v==null&&v.readings[k].weight!==0);
      }else if(good&&held.empty.length){
        const c=heldCall(s,a,x)??E().callTotal(s,a,x);
        if(held.empty.some(k=>c.rows.find(r=>r.id===k)?.x!=null)){
          const v=vector(m,c);
          held.empty=held.empty.filter(k=>{
            if(v.readings[k]?.v==null)return true;
            put(id,'late',p.t_in,{schema:VECTOR_SCHEMA,at:t,sequence,age:near(t-p.t_in,1),call:v.call,reading:k,...v.readings[k],age_of_source:v.readings[k].age,after:near(t-p.t_in,1)},'late '+k);
            return false;
          });
        }
      }
      held.seen.push({...m,good,why:m.pause||a?.holdReason||null});
      while(held.seen.length>1&&t-held.seen[0].s.published_s>KEEP_S)held.seen.shift();
      frames=[];
    }else{
      frames.push(m);
      while(frames.length&&t-frames[0].s.published_s>KEEP_S||frames.length>40)frames.shift();
    }
    waiting=waiting.filter(w=>{
      const q=(s.trades||[]).find(q=>q&&!q.adjustment&&idOf(q)===w.id);
      if(!q||!ok(q.t_out)||q.t_out>t){
        if(t-w.left<=WAIT_S)return true;
        put(w.id,'sale',null,gap('no closed trade appeared in 15 minutes'));return false;
      }
      const last=w.seen.findLast(v=>v.s.published_s<=q.t_out);
      const old=last?q.t_out-last.s.published_s:null;
      put(w.id,'sale',q.t_out,!last?gap('no held reading of this trade'):old>SALE_AGE?gap('the last held reading was '+near(old,1)+' s before the sale',last):
        !last.good?gap(last.why&&last.why!=='null'?'scores were paused: '+last.why:'the last held reading was not usable',last):
        {...vector(last),age:near(old),reason:typeof q.reason==='string'?q.reason.slice(0,80):null});
      return false;
    });
  }
  // What the day's row gets. Nothing is taken off the queue here: written() does that after the append.
  function row(s,f,analysis,b,sec){
    // Which rules made the numbers of this row: never mix rows whose `rules` differ.
    const out={rules:{v:E().CALL.version,sw:E().turned()}},a=f?.current,x=s.pos?win.apexPanelData:undefined,all=analysis?.paused?causes(s,a):[];
    if(analysis?.paused)out.pause=analysis.reason??all[0]??null;
    else{
      const m=held?held.seen.at(-1):frames.at(-1);
      if(m&&a?.at===s.published_s){
        const c=(m.a===a?heldCall(s,a,m.x):null)??E().callTotal(m.s,a,m.x);
        // Keep only the already-computed call for this exact immutable flat
        // reading. A different candidate or publication computes its own.
        if(!s.pos && m.a===a && m.all)m.flatCall=c;
        out.call=[E().CALL.version,near(c.total,1),c.n,c.of,...c.rows.map(r=>near(r.x,2))];
      }
    }
    const px=held?held.seen.at(-1)?.x:frames.at(-1)?.x??x,age=ages(s,px,b),files=panelWhy();
    // A source is written again when it goes missing, comes back or turns late, not when its age ticks.
    // The Lab's copy on disk is renewed every 15 s and read every 5 s: late only beyond the age up to which it was taken (labOld).
    const late=Object.entries(age).filter(([k,v])=>v===null||v<-1||v>(k==='chain'?180:k==='side'?E().CALL.old.sidewatch:k==='lab'&&px?.labOld>15?px.labOld:15)).map(([k])=>k);
    const mark=JSON.stringify([out.pause??null,all,broke?.at??null,late,files]);
    if(mark!==shown||sec-shownAt>=60||queue.length){
      out.input={causes:all,feed:s.feed??null,delay:near(s.health?.lag_s,1),battery:s.health?.on_battery??null,ages:age,late,files,broke};
      pending=[mark,sec];
    }else pending=null;
    if(queue.length)out.vectors=queue.slice();
    sent=queue.length;
    return out;
  }
  let pending=null,sent=0;
  function written(){if(pending)[shown,shownAt]=pending;pending=null;queue.splice(0,sent);sent=0;}
  return {note,row,written,reset,owed:()=>queue.length>0};
}
// GC events can overlap each other. Count their union, clipped to the
// handler, in delivery order. A later worst handler gets a fresh interval.
function overlap(t,entries){
  if(!t.peak||!Number.isFinite(t.until))return;
  for(const entry of entries){
    const start=Math.max(t.from,entry.startTime),end=Math.min(t.until,entry.startTime+entry.duration);
    if(end>start){t.gcMs+=end-start;t.from=end;}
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
  let out=Buffer.allocUnsafe(1<<20),n=0,text='';
  const seen=new Map();
  // What cannot change once made: ladder events, journal records, all chart points but the last.
  const lasting=new WeakMap();
  const room=k=>{
    if(n+k<=out.length)return;
    const more=Buffer.allocUnsafe(Math.max(out.length*2,n+k));
    out.copy(more,0,0,n);out=more;
  };
  const flush=()=>{if(text){room(text.length*3);n+=out.write(text,n,'utf8');text='';}};
  // Finite numbers have the same ECMAScript decimal representation in JSON
  // (including -0). Leave escaping and non-finite values to the standard writer.
  const plain=v=>{
    text+=v===null?'null':typeof v==='boolean'||Number.isFinite(v)?v:JSON.stringify(v);
  };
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
  // Intern only the small schema keys. Values, prices and symbol names are
  // never memoized here. Cap the map even if a future schema adds dynamic keys.
  const names=new Map();
  function key(k){
    const cached=names.get(k);
    if(cached!==undefined)return cached;
    const name=JSON.stringify(k)+':',value=[name,','+name];
    if(names.size<256 && k.length<=48)names.set(k,value);
    return value;
  }
  // Own keys in order, undefined left out, as JSON.stringify does.
  function object(o,special){
    let sep=0;
    text+='{';
    for(const k in o){
      if(!Object.hasOwn(o,k))continue;
      const v=o[k];
      if(v===undefined)continue;
      text+=key(k)[sep];sep=1;
      const own=v!==null&&typeof v==='object'&&Object.hasOwn(special,k)?special[k]:undefined;
      if(own)own(v);else plain(v);
    }
    text+='}';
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
  const fields=x=>object(x,rowParts);
  // Flow is contract-specific. Compact rows, including anchors, can
  // share references across strikes within this pack. Keep the original
  // sub-table handling for the larger, detailed rows.
  const row=r=>{
    if(r.id==='flow')plain(r);
    else once(r,r.facts&&r.id!=='anchor'?fields:plain);
  };
  const readingParts={rows:a=>list(a,row)};
  const reading=r=>object(r,readingParts);
  // The held reading is a single contract. Its two large shared fact tables
  // were already printed in analysis. Other rows need no per-field walk,
  // intermediate flush or offset map. Candidate lists still share full rows.
  const heldRow=r=>r.facts&&seen.has(r.facts)?fields(r):plain(r);
  const heldParts={rows:a=>list(a,heldRow)};
  const printPulse=x=>{
    const e=origin?.(x);
    if(!e){plain(x);return;}
    keep(e,v=>JSON.stringify(v).slice(0,-1));
    const {response,age,state,now}=x;
    text+=','+JSON.stringify({response,age,state,now}).slice(1);
  };
  const pulse=p=>once(p,printPulse);
  const pulses=a=>list(a,pulse);
  const book={pulses,pulse,strongest:pulse};
  const queue={events:pulses,strongest:pulse,strongestAny:pulse};
  // With no events there are no pulse bytes to reuse. Let V8 encode the
  // entire ladder array in one pass. A single active ladder uses the original
  // sharing path for the queue and books within this exact snapshot.
  const printBook=b=>object(b,book);
  const active=b=>b?.pulses?.length||b?.pulse||b?.strongest;
  const books=a=>a.some(active)?list(a,printBook):plain(a);
  const printQueue=q=>q.events?.length||q.strongest||q.strongestAny?object(q,queue):plain(q);
  const analysis={oiFacts:shared,sellerFacts:shared,books,queue:printQueue,
    series:a=>list(a,(r,i)=>{if(i===a.length-1)plain(r);else{
      let s=lasting.get(r);
      if(!s)lasting.set(r,s=JSON.stringify(r));
      text+=s;
    }})};
  const record=r=>keep(r,JSON.stringify);
  const stages={fill:record,first:record,verified:record,decision:record,close:record};
  const pair=print=>e=>list(e,print);
  const journal={entries:a=>list(a,pair(record)),stages:a=>list(a,pair(st=>object(st,stages)))};
  // sr-history.js freezes each rank list, its points and both nested levels.
  // A changed rank replaces the list. Never memoize the latest observation
  // or its clock. A restored, mutable input gets normal JSON treatment.
  const ranks=a=>{
    if(!Array.isArray(a)||!Object.isFrozen(a)||
       !lasting.has(a)&&!a.every(p=>p&&Object.isFrozen(p)&&Object.isFrozen(p.support)&&Object.isFrozen(p.resistance)))
      return plain(a);
    record(a);
  };
  const history={support:ranks,resistance:ranks,supportPoints:ranks,resistancePoints:ranks};
  const top={journal:j=>object(j,journal),analysis:a=>object(a,analysis),held:r=>object(r,heldParts),
    srHistory:h=>object(h,history),
    candidates:a=>list(a,pair(reading))};
  return pack=>{
    n=0;text='';
    try{object(pack,top);flush();}finally{seen.clear();}
    return out.subarray(0,n);
  };
}
module.exports={identity,main,encoder,recorder,overlap};
if(require.main===module){
  const background=(fn,ms)=>{const h=setInterval(fn,ms);h.unref?.();return h;};
  main(process.argv[2],process.argv[3],process.argv[4],{set:(fn,ms)=>setTimeout(fn,ms),clear:h=>clearTimeout(h),every:background});
}

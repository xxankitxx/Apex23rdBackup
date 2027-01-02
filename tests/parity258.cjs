'use strict';
// Compare a pristine copy of apex/ and tests/ supplied as a directory with this tree.
// Both workers consume generated packets and write only to private temporary folders.
const fs=require('node:fs'),path=require('node:path'),os=require('node:os');
const assert=require('node:assert/strict'),crypto=require('node:crypto');
const root=path.resolve(__dirname,'..');
assert.ok(process.argv[2],'Specify the earlier source tree (apex and tests folders)');
const before=path.resolve(process.argv[2]);
assert.notEqual(fs.realpathSync(before),fs.realpathSync(root),'Reference must be a separate directory');
const {base,day}=require('./observer187.cjs');
const {settings,input}=require('./premium232.cjs');
const books=['srPaper','srPaperWeighted','srLevel','srAgree','srTrap','labExpansion','labContinuation','labProtection'];
const sha=()=>crypto.createHash('sha256');
const money=v=>Math.round((v+Number.EPSILON)*100)/100;

// Recompute each permitted differing identity from source. Reject unknown versions.
function versions(dir){
  function hash(names,seed='',prefix='',suffix=''){
    const h=sha().update(seed);
    for(const k of names){
      const body=fs.readFileSync(path.join(dir,'apex','static',prefix+k+'.js'),'utf8');
      h.update(k+'\0'+body.replace(/\r\n/g,'\n')+'\0');
    }
    return h.update(suffix).digest('hex');
  }
  const scoreBuild=hash(['levels','stocks','flows','model','research'],'','insight-').slice(0,24);
  const study=hash(['entry253','exit253','studies253'],scoreBuild).slice(0,24);
  const worker=fs.readFileSync(path.join(dir,'apex/session_evidence.cjs'),'utf8');
  const suffix=dir===root||worker.includes("digest.update('session_evidence.cjs")
    ?'session_evidence.cjs\0'+worker.replace(/\r\n/g,'\n')+'\0':'';
  const lab=hash(['accounts254','learning254','sr-paper','sr-level-books','premium-lab','discovery234','forward234','execution234'],study,'',suffix);
  return {scoreBuild,study,lab};
}
function generated(width,rr,gap){
  const qty=975,dir=rr==='CE'?1:-1,entry=100.25,exit=94;
  const fee=(px,buy)=>1.18*(20+qty*px*.0003563)+qty*px*(buy?.00003:.0015);
  const p={key:'NIFTY|OPT|'+day+'|25000|'+rr,expiry:day,rr,strike:25000,src:'apex_edge',id:2,
    entry:98,entry_bid:100,entry_ask:entry,qty,lots:15,fill_entry:entry,buy_fee:money(fee(entry,true)),
    fill_in:'sweep',true_fill:true,t_in:base+6,trigger_t:base+5.3};
  const net=money((exit-entry)*qty-p.buy_fee-fee(exit,false));
  const sale={...p,t_out:base+22,exit_trigger_t:base+21.99,fill_exit:exit,fill_out:'sweep',
    fees_rs:money(p.buy_fee+fee(exit,false)),net_rs:net,capital_after:money(100000+net),unpriced:false};
  const eq=Array.from({length:50},(_,i)=>({sym:'S'+i,id:500+i,age_s:.3,wn:1,ltp:150+i}));
  const times=[0,.2,.4,.8,1,2,3,4,5,5.2,5.8,6,6.25,6.5,6.75,7,8,9,10,11,12,12.2,12.5,
    13,14,15,16,17,18,19,20,21,21.5,22,22.25,22.5,23,24,25,26,27,28,29,30,31];
  for(let t=33;t<=195;t+=2)times.push(t);
  return times.map((t,i)=>{
    const held=t>=6&&t<22,ended=i===times.length-1;
    const price=t>=22?exit:t>=18?107:t>=14?126:t>=10?112:100;
    const {s,packet}=input(t,{rr,price,f:t>=22?-4:t>=18?5:t>=14?25:t>=10?10:0,extra:{
      eq,champion:'conductor',book:{capital_exact:t>=22?sale.capital_after:100000},
      trades:t>=22?[sale]:[],pos:held?p:null,...(ended?{phase:'CLOSED',feed:'DONE'}:{})}});
    for(let j=1;j<width;j++){
      const side=j%2?(rr==='CE'?'PE':'CE'):rr,k=Math.floor(j/2),offset=k%2?(k+1)/2:-k/2;
      const bid=price+offset*dir*.2;
      s.heroes.push({id:j+2,strike:25000+50*offset,rr:side,bid,ask:bid+.25,ltp:bid,
        age_s:.1,bqty:4000,aqty:4000,depth_age_s:.1,depth_bid:bid,depth_bqty:4000});
    }
    if(width>16&&t===3)s.heroes.at(-1).id=s.heroes[0].id; // conflicting tail token
    if(width>16&&t===4)s.heroes.reverse();               // reordered candidate prefix
    return {s,packet,t,held,seq:2*(i+1+(gap&&t>=15?1:0))};
  });
}
function run(dir,packets,gap){
  const source=versions(dir),{rig}=require(path.join(dir,'tests','observer187.cjs'));
  const disk=fs.mkdtempSync(path.join(os.tmpdir(),'apex258-parity-'));
  let r;
  try{
    r=rig({disk,env:{APEX_SR_PAPER:JSON.stringify(settings)}});
    const snapshots=[],ledgers={},counts={},redactions={scoreBuild:0,study:0,lab:0};
    let sameSecond=0,held=0,maxCandidates=0,last=0;
    for(const e of packets){
      r.pipe.emit('line','anchors\t'+JSON.stringify(e.packet));
      r.send(e.seq,e.t,e.s);
      const raw=fs.readFileSync(r.snap);
      const z=JSON.parse(raw);
      const digest=sha().update(raw).digest('hex');
      // Compare both timing (input sequence when a new version appeared) and every byte.
      if(last!==z.at)snapshots.push([e.seq,digest]);
      else assert.equal(digest,snapshots.at(-1)[1]);
      assert.equal(z.health.failures,0);
      assert.equal(z.health.snapshotFailures,0);
      assert.ok(!z.health.capped);
      if(e.held){
        assert.equal(Math.floor(z.at),Math.floor(base+e.t));
        assert.equal(z.held.side,e.s.pos.rr);
        assert.equal(z.held.qty,975);
        held++;
        if(Math.floor(last)===Math.floor(z.at))sameSecond++;
      }
      maxCandidates=Math.max(maxCandidates,z.candidates.length);
      last=z.at;
    }
    const z=r.read();
    assert.equal(z.srObserver.publications,packets.length);
    assert.equal(z.health.skipped,+gap);
    assert.equal(z.health.gaps,+gap);
    assert.ok(sameSecond>=4&&maxCandidates>=8);
    assert.ok(snapshots.length>=new Set(packets.map(e=>Math.floor(e.t))).size);
    for(const k of [...books,'opportunity','studies'])assert.ok(z[k]?.ended&&!z[k].disabled,k);
    r.stop();
    assert.doesNotMatch(r.err.join('\n'),/snapshot encoder|stopped|failure|unavailable|verification failed/i);
    for(const file of fs.readdirSync(disk).sort()){
      if(file==='current.json')continue;
      assert.equal(path.extname(file),'.jsonl');
      const raw=fs.readFileSync(path.join(disk,file),'utf8');
      assert.ok(raw.endsWith('\n'),file);
      const rows=raw.trimEnd().split('\n').map(JSON.parse);
      counts[file]=rows.length;
      if(file==='evolution-'+day+'.jsonl'){
        assert.equal(rows[0].kind,'start');
        assert.equal(rows.at(-1).kind,'finish');
        assert.equal(rows.at(-1).publications,packets.length);
        assert.equal(rows.at(-1).breaks,+gap);
        rows.forEach((v,j)=>assert.equal(v.seq,j+1));
        for(const book of ['A0','B','C','D','apex_edge_base','apex_edge_test']){
          const buys=rows.filter(v=>v.kind==='account_buy'&&v.book===book);
          const sells=rows.filter(v=>v.kind==='account_sell'&&v.book===book);
          assert.equal(buys.length,1,book);
          assert.equal(buys[0].qty,975);
          assert.equal(sells.length,1,book);
        }
      }
      const normalized=raw.replace(/"(scoreBuild|method)":"([0-9a-f]+)"/g,(_,field,hash)=>{
        const name=field==='scoreBuild'?'scoreBuild':hash.length===24?'study':'lab';
        assert.equal(hash,source[name],file);
        redactions[name]++;
        return '"'+field+'":"'+name+'"';
      });
      ledgers[file]=sha().update(normalized).digest('hex');
    }
    assert.ok(redactions.scoreBuild>0&&redactions.study>0&&redactions.lab>0);
    return {snapshots,ledgers,counts,redactions,sameSecond,held,maxCandidates};
  }finally{
    if(r?.pipe)r.stop();
    fs.rmSync(disk,{recursive:true,force:true});
  }
}
const report=[];
for(const [width,side,gap] of [[8,'CE',false],[150,'CE',false],[150,'PE',true]]){
  const packets=generated(width,side,gap),old=run(before,packets,gap),now=run(root,packets,gap);
  assert.deepEqual(now,old);
  report.push({width,side,injectedGaps:+gap,publications:packets.length,held:now.held,
    sameSecondHeldInputs:now.sameSecond,maxCandidates:now.maxCandidates,
    identicalSnapshots:now.snapshots.length,identicalLedgers:Object.keys(now.ledgers).length,
    identicalLedgerRows:Object.values(now.counts).reduce((a,b)=>a+b,0),identityFields:now.redactions,
    combinedHash:sha().update(JSON.stringify(now)).digest('hex')});
}
console.log(JSON.stringify(report));

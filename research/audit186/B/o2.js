const say=(...a)=>console.log('   ',...a);
test('G1 a source change + gateway restart while a trade is open',()=>{
  send(2,0);send(4,.2,{pos});send(6,1.2,{pos});send(8,2.2,{pos});
  const before=read();say('before: starts',before.health.starts,'counts.n',before.analysis.counts.n,'held.n',before.analysis.counts.byReference.held.n,'stage kinds',Object.keys(before.journal.stages[0][1]),'sequence',before.health.sequence);
  const old=read();old.gatewayBuild='fedc4321';stored.set(snap,JSON.stringify(old));   // the saved snapshot came from the previous build
  start();send(10,40.2,{pos});
  const p=read();say('after : starts',p.health.starts,'counts.n',p.analysis.counts.n,'held.n',p.analysis.counts.byReference.held.n,'stage kinds',Object.keys(p.journal.stages[0][1]),'first.lag',p.journal.stages[0][1].first?.lag,'gaps',p.health.gaps,'skipped',p.health.skipped);
});
test('G2 a snapshot written before schema 185 (no gatewayBuild, no split) is restored with a contradictory grade',()=>{
  send(2,0);send(4,.2,{pos});send(6,1.2,{pos});
  const old=read();delete old.gatewayBuild;delete old.evidenceSchema;
  const f=old.journal.stages[0][1].fill;say('original fill',f.net,f.coverage,f.score,f.grade,f.essential);
  delete f.split;f.grade=f.score===null?'Insufficient evidence':'Poorly supported';f.clock='99:99:99';f.bidQty=123456;f.qty=1;
  stored.set(snap,JSON.stringify(old));
  start();send(8,2.2,{pos});
  const g=read().journal.stages[0][1].fill;say('restored fill accepted:',!!g,'clock',g?.clock,'bid/qty',g?.bidQty,g?.qty,'split present',g?.split!==undefined,'starts',read().health.starts);
});

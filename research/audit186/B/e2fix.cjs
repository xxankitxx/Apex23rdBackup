const {model,held,closedRow,flatWith,data,pos,run,first,brief}=require('./hfix.cjs');
const show=(n,m)=>console.log(n,JSON.stringify(brief(first(m))));
const close=(extra={})=>flatWith(105,[closedRow({t_out:104.6,exit_trigger_t:103.7,...extra})]);
// A: superseded pending then reload/merge
{const s=flatWith(105,[closedRow({t_out:104.6,exit_trigger_t:104.3,reason:'TRAIL y'})]);
 const m=run(held(102),held(103,{pending:{since:102.5,reason:'STOP x'}}),held(104),s);
 show('A source   ',m);
 const n=run();n.merge(s,structuredClone(m.journal()));show('A reloaded ',n);
 n.next(flatWith(106,s.trades),'CE');show('A after next',n);}
// B: legacy (split removed) with a contradictory grade and sign
{const s=close(),base=run(held(102),held(103.5),held(104),s).journal();
 let j=structuredClone(base);const f=j.stages[0][1].fill;delete f.split;f.grade='Poorly supported';
 let n=run();n.merge(s,j);show('B1 legacy fill, net +85 graded Poorly',n);
 j=structuredClone(base);const g=j.stages[0][1].fill;delete g.split;g.factors=g.factors.map(v=>v===null?null:-v);g.net=-g.net;g.score=-g.score;
 n=run();n.merge(s,j);show('B2 legacy fill, net -85 graded Well',n);
 // same with split present
 j=structuredClone(base);j.stages[0][1].fill.grade='Poorly supported';n=run();n.merge(s,j);show('B3 new-schema same lie',n);
 // C: legacy alternate beside a valid new original
 j=structuredClone(base);const a=j.stages[0][1].fill;delete a.split;a.capturedBy='observer';a.factors=a.factors.map(v=>v===null?null:-v);a.net=-a.net;a.score=-a.score;
 n=run(held(102),held(103.5),held(104),s);n.merge(s,j);const st=first(n);
 console.log('C alternate kept:',JSON.stringify(st.fill.also?.map(v=>[v.capturedBy,v.net,v.grade,v.split===undefined])));
 // D: legacy record replaces a gap
 const m2=run(held(102),held(103.5,{mark_stale:true}),s);show('D before',m2);
 j=structuredClone(base);const d=j.stages[0][1].decision;delete d.split;d.capturedBy='observer';d.grade='Poorly supported';
 m2.merge(s,{scope:m2.journal().scope,entries:[],stages:j.stages});show('D after legacy merge',m2);
 // E: junk ids evict real stages
 const m3=run(held(102),held(103.5),held(104),s);const junk=[];
 for(let i=0;i<32;i++)junk.push([JSON.stringify(['NIFTY|OPT|2026-12-24|'+(30000+i)+'|CE',101.2,'zz',101]),{fill:{...structuredClone(base.stages[0][1].fill)}}]);
 m3.merge(s,{scope:m3.journal().scope,entries:[],stages:junk});
 console.log('E real stage survives junk merge:',m3.journal().stages.some(x=>x[0]===base.stages[0][0]),'count',m3.journal().stages.length);
 // F: unvalidated fields
 j=structuredClone(base);const q=j.stages[0][1].decision;q.source='pressure signal';q.eligible_t=9999;q.qty=1;q.bidQty=999999;q.reason='anything';
 n=run();n.merge(s,j);console.log('F unvalidated extras accepted:',JSON.stringify([first(n).decision?.source,first(n).decision?.eligible_t,first(n).decision?.qty,first(n).decision?.bidQty]));
 // G: decision reading equals close reading swapped ordering: decision.at after close? decision_t<=t_out enforced; decision at 104 for decision_t 103.7 rejected?
 j=structuredClone(base);const h=j.stages[0][1];h.decision={...h.close,decision_t:103.7,age:0,source:'x',t_out:undefined};
 n=run();n.merge(s,j);console.log('G decision after event rejected:',first(n).decision===undefined);
}

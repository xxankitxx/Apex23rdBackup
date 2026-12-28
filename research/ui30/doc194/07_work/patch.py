import io
B='D:/ApexOptions/research/ui30/doc194/07_work/copy/apex/static/'
def sub(f,a,b):
    s=io.open(B+f,newline='',encoding='utf-8').read(); assert s.count(a)==1,(f,s.count(a),a[:50]); io.open(B+f,'w',newline='',encoding='utf-8').write(s.replace(a,b))
sub('insight-levels.js',"""      return {badges:badges.slice(0,10).map(x=>({text:clip(x.text),tone:x.tone})),tables,record};
""","""      return {badges:badges.slice(0,10).map(x=>({text:clip(x.text),tone:x.tone})),tables,record,steps:steps(r)};
""")
sub('insight-levels.js',"""    if(!covered) {
      const k=s.pos?.strike??s.atm, r=pairFor(k);
""","""    // Four lights for the owner's sequence (docs 194 section 4). Display only, read from the
    // same setup() result. pass, fail, wait (its turn or its time has not come), blind (not seen).
    function steps(r) {
      const x=r?.fwd, b=r?.own?.stage, o=r?.opp?.stage, seen=!!x&&!!b&&!!o&&live&&valid(r.own.prior)&&valid(r.opp.prior);
      const first=!seen||x.run===null?'blind':x.tilt?'fail':x.k15?'pass':x.run>0?'wait':'fail';
      const five=!seen?'blind':first!=='pass'||!x.k5?'wait':x.k5.held&&x.c1!==false?'pass':'fail';
      const one=!seen?'blind':five==='fail'?'fail':five!=='pass'||x.c1===null?'wait':x.state==='chart'?'pass':'fail';
      return [['15m '+(opposite==='PE'?'put':'call')+' below',first],
        ['Futures',!future?'blind':future.points>0?'pass':future.points<0?'fail':'wait'],
        ['5m bounce',five],['1m hold',one]].map(([label,state])=>({label,state}));
    }
    if(!covered) {
      const k=s.pos?.strike??s.atm, r=pairFor(k);
""")
sub('insights.js',"""  function factsHtml(f) {
""","""  // The owner's AVWAP sequence as four lights. A shape and a word go with each colour.
  const STEP={pass:['met','✓','passed'],fail:['bad','✗','failed'],wait:['need','○','waiting'],blind:['','?','cannot be seen']};
  function lights(list) {
    if(!Array.isArray(list)||!list.length)return '';
    return '<span class="ins-badges ins-steps">'+list.slice(0,4).map(x=>{
      const [tone,sign,word]=STEP[x?.state]||STEP.blind;
      return `<span class="${tone}" title="${esc(x.label+' · '+word)}" aria-label="${esc(x.label+' '+word)}">${sign} ${esc(x.label)}</span>`;
    }).join('')+'</span>';
  }
  function factsHtml(f) {
""")
sub('insights.js',"""    if(watchStatus) text(watchStatus,`${a.strike??'—'} ${a.side} · AVWAP ${sig(a.rows[0].value)} · Levels ${sig(a.rows[4].value)}`);
""","""    if(watchStatus) set(watchStatus,`${a.strike??'—'} ${esc(a.side)} `+(lights(a.rows[0].facts?.steps)||'· AVWAP not available'));
""")
sub('insights.css',""".ins-badges .met {""",""".ins-steps { display:inline-flex; margin:0 0 0 8px; vertical-align:middle; }
.ins-badges .met {""")

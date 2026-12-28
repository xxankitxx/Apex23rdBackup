// K4: writes panels_result.csv from the four measured runs (held/flat at 1366 and 1920), the short looks and my own judgement (judge.mjs).
// node gen.mjs [draft]   draft = print the automatic part only
import fs from 'node:fs';import {OV} from './judge.mjs';
const L=(t,n)=>{try{return JSON.parse(fs.readFileSync(`logs/${t}_${n}.json`,'utf8'));}catch{return null;}};
const RUN={};for(const t of ['held1366m','flat1366','held1920','flat1920']){RUN[t]={c:L(t,'closed'),o:L(t,'open1'),a:L(t,'openall'),b:L(t,'openall2')};}
// the list
const parseCsv=s=>{const out=[];let row=[],cur='',q=false;for(let i=0;i<s.length;i++){const ch=s[i];if(q){if(ch==='"'){if(s[i+1]==='"'){cur+='"';i++;}else q=false;}else cur+=ch;}else if(ch==='"')q=true;else if(ch===','){row.push(cur);cur='';}else if(ch==='\n'){row.push(cur);out.push(row);row=[];cur='';}else if(ch!=='\r')cur+=ch;}if(cur||row.length){row.push(cur);out.push(row);}return out;};
const raw=parseCsv(fs.readFileSync('../../check/panels_all.csv','utf8').replace(/^\uFEFF/,''));const head=raw[0];const LIST=raw.slice(1).filter(r=>r.length>5).map(r=>Object.fromEntries(head.map((h,i)=>[h,r[i]||''])));
const FOLD={'fold-trade':'About this trade','fold-evidence':'Market evidence','fold-before':'Before a trade','fold-remarks':'Remarks','fold-chart':'Futures chart, what the books wait for','fold-forecast':'Forecast','fold-ind':'Indicators','fold-money':'Option money and walls','fold-straddle':'Straddle watch','fold-books':'Other books','fold-ideas':'Ideas board','fold-prices':'Market prices','fold-system':'System and events'};
const REG={header:'header',strip:'strip under the header',liveCard:'live card',liveTiles:'nine tiles',liveSmall:'three small cards',sessionTrades:"today's trades",lights:'row of lights',oneRemark:'one remark',liveAccounts:'accounts'};
const DEV=[[/\b(CE|PE)\b/,'CE/PE'],[/\bA?VWAP\b/i,'AVWAP/VWAP'],[/\bOI\b/,'OI'],[/\bIV\b/,'IV'],[/\b(ATM|ITM|OTM)\b/,'ATM/ITM/OTM'],[/proxy/i,'proxy'],[/snapshot/i,'snapshot'],[/observer/i,'observer'],[/\bbp\b/,'bp'],[/σ|Γ|θ|Δ/,'Greek letters'],[/\b(vanna|vomma|charm|vega|gamma|theta|delta)\b/i,'Greeks'],[/Hawkes|Markov|Black-76/i,'model names'],[/\bhero\b/i,'hero'],[/\b[a-z]{3,}_[a-z0-9_]{2,}\b/,'code name'],[/\b20\d\d-\d\d-\d\d\b/,'ISO date'],[/\bqty\b/i,'qty'],[/\bLONG\b/,'LONG'],[/\bvs mid\b|\bmid\b/,'mid'],[/Conductor/,'Conductor'],[/P&L/,'P&L'],[/\bTab\b/,'Tab'],[/imbalance|depletion|refill|skew|max pain|residual|liquidation|sweep/i,'trader jargon'],[/\bpx\b|→px/,'px'],[/\bS\/R\b/,'S/R'],[/endpoint|publication|module|gateway|build\b/i,'system words']];
const words=s=>(s.match(/\S*[A-Za-z]\S*/g)||[]).length;
const csv=v=>{v=String(v??'');return /[",\n]/.test(v)?'"'+v.replace(/"/g,'""')+'"':v;};
const get=(t,k,no)=>{const r=RUN[t]&&RUN[t][k];return r&&r.rows.find(x=>x.no===no);};
const OUT=[];const stats={r:{},owner:{n:0}};
for(const R of LIST){const no=+R.no;const ov=OV[no]||{};
  const src=(no>=117&&no<=121)?['held1920','flat1920','held1366m','flat1366']:['held1366m','flat1366','held1920','flat1920'];
  // where it is: per state
  const st=t=>{const c=get(t,'c',no),o=get(t,'o',no),a=get(t,'a',no);const vh=RUN[t].c.vh;if(!a||!a.n)return {k:'absent',txt:'not in the page'};
    const chain=(a.details||[]).map(d=>d.replace(' (closed)','')).filter(d=>!FOLD[d]);const fold=FOLD[(a.details||[]).map(d=>d.replace(' (closed)','')).find(d=>FOLD[d])]||'';
    if(c&&c.shown)return {k:c.rect&&c.rect[1]<vh?'first':'below',txt:(c.rect&&c.rect[1]<vh?'first screen':'open page below the first screen')+': '+(REG[c.region]||c.region||'')+(fold&&!REG[c.region]?' (title of the fold '+fold+')':''),x:c};
    if(o&&o.shown)return {k:'fold',txt:'fold '+fold,fold,x:o};
    if(a.shown)return {k:'inner',txt:'fold '+fold+' > inner fold '+(chain.slice(-1)[0]||'')+(chain.length>1?' ('+chain.length+' deep)':''),fold,x:a};
    return {k:'hidden',txt:'in the page, not drawn'+(fold?' (fold '+fold+')':''),fold,x:a};};
  const S={h:st(src.find(t=>t.startsWith('held'))),f:st(src.find(t=>t.startsWith('flat'))),h2:st('held1920'),f2:st('flat1920')};
  const best=['h','f','h2','f2'].map(k=>S[k]).find(s=>['first','below','fold','inner'].includes(s.k));
  const seen=!!best||!!ov.seen;
  let where=ov.where||(best?(S.h.k===S.f.k||!['first','below','fold','inner'].includes(S.f.k)?S.h.txt:S.h.txt==='not in the page'||S.h.k==='hidden'?'flat only · '+S.f.txt:'held: '+S.h.txt+' · flat: '+S.f.txt):S.h.txt);
  if(best&&!['first','below','fold','inner'].includes(S.h.k)&&['first','below','fold','inner'].includes(S.f.k))where='flat only · '+S.f.txt;
  if(best&&S.h.k==='below'&&S.h2.k==='first')where+=' · on the first screen at 1920x1080';
  const text=(best&&best.x&&best.x.vis||'').replace(/\s+/g,' ');
  const showed=ov.showed||(text?text.slice(0,170):best&&best.x&&best.x.canvas?'a drawn chart':seen?'':'');
  // 1 planned place
  const plan=R.where_afterwards;let r1='n/s';
  if(R.outcome.startsWith('OUT OF SIGHT'))r1=best?'no':'yes';
  else if(best){const wantFirst=/first screen/.test(plan),wantBelow=/below it/.test(plan),wantFold=/closed fold/.test(plan);const k=[S.h.k,S.f.k];
    if(wantFirst)r1=k.includes('first')?'yes':k.includes('below')?'no':wantFold&&(k.includes('fold')||k.includes('inner'))?'part':'no';
    else if(wantBelow)r1=k.includes('below')||k.includes('first')?'yes':'no';
    else if(wantFold){const f=[S.h.fold,S.f.fold].filter(Boolean)[0]||'';const hasFold=plan.includes(f)&&f;r1=(k.includes('first')||k.includes('below'))&&!/Title of the fold|title/i.test(R.name)?'no':hasFold||/Title of the fold/i.test(R.name)?'yes':'no';}}
  // 3 readable
  let r3='n/s',why3=[];if(best){let px=99,cr=99,cut=[];for(const t of src){for(const k of ['c','o','a']){const x=get(t,k,no);if(!x||!x.shown)continue;if(x.minPx!=null)px=Math.min(px,x.minPx);if(x.minCr!=null)cr=Math.min(cr,x.minCr);for(const c of x.cut||[])if(!/scrollbox/.test(c))cut.push(c);}}
    if(px<12)why3.push('text of '+px+' px');if(cr<4.5)why3.push('contrast '+cr);if(cut.length)why3.push('cut: '+[...new Set(cut)].slice(0,2).join('; ').slice(0,80));r3=why3.length?'no':'yes';}
  // 4 plain words
  let r4='n/s',why4=[];if(best&&text){for(const [re,name] of DEV)if(re.test(text)&&!why4.includes(name))why4.push(name);const longest=Math.max(0,...text.split(' ¦ ').map(words));const deep=best.k==='inner';if(longest>16&&!deep)why4.push('a text of '+longest+' words');r4=why4.length?'no':'yes';}else if(best)r4='yes';
  // 5 figures move or carry their time
  let r5='n/s';if(best){const hasNum=/\d/.test(text);let moved=false,cmp=false;for(const t of src){const a=get(t,'a',no),b=get(t,'b',no);if(a&&b&&a.shown&&b.shown){cmp=true;if(a.vis!==b.vis)moved=true;}const c=get(t,'c',no),o=get(t,'o',no);if(c&&o&&c.shown&&o.shown&&c.vis!==o.vis)moved=true;}
    const timed=/\b\d\d:\d\d(:\d\d)?\b|\b\d+ ?s (old|ago)\b|\b\d+ ?(s|min) old\b|\bago\b|since \d/.test(text);r5=!hasNum?'no figures':moved?'yes (moved)':timed?'yes (carries a time)':cmp?'stood still for 30 s, no time on it':'not compared';}
  // 7 greyed or empty
  let r7='n/s';if(best){const empty=!text&&!(best.x&&best.x.canvas);const ps=best.x&&best.x.pstate||'';const dash=/^(—|–|-)?$/.test(text.replace(/[¦ ]/g,''));r7=empty||dash?'no':'yes';if(/waiting|unavailable|no reading|no range|no answer/i.test(text)&&text.length<60)r7='yes (says why)';if(ps&&ps!=='live')r7+=' ['+ps+']';}
  const row={no,name:R.name,owner_asked:R.owner_asked?'yes':'',planned:plan,outcome:R.outcome.split(' ')[0]+(R.outcome.startsWith('OUT OF')?' OF SIGHT':''),where_now:where,question:R.question,showed,
    r1:ov.r1||r1,r2:ov.r2||(best?(/\d/.test(text)?'yes (figures not compared with a record)':'yes'):'n/s'),r3:ov.r3||r3,r4:ov.r4||r4,r5:ov.r5||r5,r6:ov.r6||(best?'yes':'n/s'),r7:ov.r7||r7,
    auto:[why3.join('; '),why4.length?'words: '+why4.join(', '):''].filter(Boolean).join(' | '),note:ov.note||'',seen_in:ov.seen||(best?['h','f','h2','f2'].filter(k=>['first','below','fold','inner'].includes(S[k].k)).map(k=>({h:'held 1366',f:'flat 1366',h2:'held 1920',f2:'flat 1920'})[k]).join(', '):'not seen')};
  const there=R.outcome.startsWith('OUT OF SIGHT')?'out of sight, as planned':ov.seen&&/sample/.test(ov.seen)?'on screen, drawn with a sample value':(best||(ov.seen&&!/never/.test(ov.seen)))?'on screen':ov.exists?'in the page code, not shown on the recorded day':S.h.k==='hidden'||S.f.k==='hidden'?'in the page, not drawn in the states seen':'not found in the states seen';
  row.there=there;OUT.push(row);
  if(R.owner_asked){stats.owner.n++;stats.owner[there]=(stats.owner[there]||[]).concat(no);}
}
if(process.argv[2]==='draft'){const from=+(process.argv[3]||1),to=+(process.argv[4]||250);for(const r of OUT)if(r.no>=from&&r.no<=to)console.log(`#${r.no} ${r.name.slice(0,34)} | ${r.where_now.slice(0,90)} | 1:${r.r1} 2:${r.r2} 3:${r.r3} 4:${r.r4} 5:${r.r5} 6:${r.r6} 7:${r.r7} | ${r.auto.slice(0,110)}${r.note?' | NOTE '+r.note.slice(0,80):''}`);}
else{const cols=['no','name','owner_asked','outcome','planned','there','where_now','seen_in','question','showed','r1','r2','r3','r4','r5','r6','r7','auto','note'];const hd=['no','name','owner asked','outcome in the list','planned place','still there','where it is now','seen in','question it answers','what it showed','1 in the planned place','2 true and useful','3 readable','4 plain words','5 figures move or carry their time','6 title says what it answers','7 not greyed or empty without reason','measured','note'];
  fs.writeFileSync('panels_result.csv','\uFEFF'+hd.map(csv).join(',')+'\r\n'+OUT.map(r=>cols.map(c=>csv(r[c])).join(',')).join('\r\n')+'\r\n');}
const tally=k=>{const m={};for(const r of OUT){const v=String(r[k]).split(' ')[0];m[v]=(m[v]||0)+1;}return k+' '+Object.entries(m).map(([a,b])=>a+':'+b).join(' ');};
console.log(OUT.length,'rows ·',['r1','r2','r3','r4','r5','r6','r7'].map(tally).join(' · '));
console.log('owner asked',stats.owner.n);for(const [k,v] of Object.entries(stats.owner))if(Array.isArray(v))console.log('   ',k,v.length,v.length<30?v.join(','):'');
const all={};for(const r of OUT)all[r.there]=(all[r.there]||0)+1;console.log('all rows:',JSON.stringify(all));
console.log('never seen:',OUT.filter(r=>r.seen_in==='not seen').map(r=>r.no).join(','));

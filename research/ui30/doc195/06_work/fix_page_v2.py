"""Makes 195M_all_in_one.html from docs/195M: only the page's own script changes, no data line. Names come from apex/book_names.py; the paths of the
52 flagged trades come from 195G by the document's own rule. Then writes the patch. Replaces 195M_names_and_search.patch and 25_work/t5/195M_wording.patch."""
import csv, re, difflib
SRC='D:/ApexOptions/docs/195M_SEARCHABLE_TRADE_REVIEW_25DEC.html'
s=open(SRC,encoding='utf-8',newline='').read(); a=s.index('<script>'); b=s.index('</script>',a)+9
tab=open('D:/ApexOptions/apex/book_names.py',encoding='utf-8').read().split('TABLE = r"""')[1].split('"""')[0].strip().splitlines(); N={l.split('|')[0]:l.split('|')[2] for l in tab}
codes=sorted(set(re.findall(r'Source · account file</small><b>([^<]*)</b>',s))); miss=[c for c in codes if c not in N]; assert not miss,miss
G={(g['session'],g['time_in'],g['key'],round(float(g['paid_per_unit']),2)):g for g in csv.DictReader(open('D:/ApexOptions/docs/195G_ACCOUNT_FILLS_25DEC.csv',encoding='utf-8-sig'))}
def letter(g):                                    # the document's rule (195N, section 6, annotate), without its flags
    if (g['session'],g['time_in'])==('2026-10-19','09:44:11'): return 'x'
    v,best,net,low,first=(float(g[k]) for k in ('outcome_rs','high_bid_pct','best_net_rs','low_bid_pct','first_net_rs'))
    if v<0: return 'n' if net<=0 else 's' if best<5 else 'r' if best<10 else 't'
    return 'd' if low<=-5 else 'i' if first<0 else 'w'
late=''
for m in re.finditer(r'<details data-date="([^"]*)" data-state="[^"]*flags[^"]*">(.*?)</details>',s,re.S):
    t=re.search(r'<small>[\d-]+</small><b>([\d:]+)</b>',m[2])[1]; k=re.search(r'(NIFTY\|OPT\|[\d-]+\|\d+\|[CP]E)',m[2])[1]; p=re.search(r'Paid → sold</small><b[^>]*>([\d.,]+)',m[2])[1]
    late+=letter(G[(m[1],t,k,round(float(p.replace(',','')),2))])
assert len(late)==52 and late.count('x')==1
js='''<script>
// Book names: apex/book_names.py, short names.
const NAMES={%s};
const MONTHS=['','Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'];
// 52 trades were flagged, 36 of them for the price. The price paid is right in all but one (x: booked at Friday's price). Each gets its path by the document's own rule, from 195G, in page order.
const KIND={n:'No green sampled',s:'Small bounce lost',r:'5-10%% reversal',t:'10%%+ reversal',d:'Deep recovery',i:'Recovered initial red',w:'Winner control'},LATE=[...'%s'];
const day=document.querySelector('#day'),state=document.querySelector('#state'),find=document.querySelector('#find'),rows=[...document.querySelectorAll('details')];
const val=t=>+t.replace('−','-').replace(/[+,]/g,''),rs=n=>(n<0?'−₹':'+₹')+Math.abs(Math.round(n)).toLocaleString('en-IN'),book=document.createElement('select'),per={},red={win:[0,0],loss:[0,0]};let five=0,holes=0;
for(const r of rows){
  const cell=r.querySelector('.rail').lastElementChild,name=cell.querySelector('b'),code=name.textContent,[when,what,path,first,best,out]=r.querySelectorAll('summary b'),d=r.dataset.date.split('-'),tags=r.dataset.state.split(' '),hole=r.lastElementChild.lastElementChild.textContent.includes('long gap');
  r.dataset.book=NAMES[code]||code;per[r.dataset.book]=(per[r.dataset.book]||0)+1;name.textContent=r.dataset.book;cell.append(' · '+code);r.rs=val(out.textContent);holes+=hole;
  const k=tags.includes('flags')?LATE.shift():'',red0=val(first.textContent)<0;
  if(k){path.textContent=k==='x'?'Wrong price':KIND[k];if(k!=='x')path.className='';
    if(k==='n')tags.push('nogreen');if(k==='r'||k==='t')tags.push('reversal');if(r.rs>0&&red0)tags.push('recovery');r.dataset.state=tags.join(' ');
    r.querySelectorAll('.body p')[1].textContent=k==='x'?"Booked at Friday's price. Not a real result.":hole?'The price paid is right. The saved quotes have a hole of more than ten seconds, so a better price may be missing.':'The price paid is right.'}
  if(k==='x')for(const b of [first,best]){b.textContent='?';b.className='warn'}else{const c=red[r.rs<0?'loss':'win'];c[1]++;c[0]+=red0;five+=tags.includes('reversal')}
  // The trades of 2 and 9 November are in the engine's own event log of those days. Nothing was inferred.
  let from='export';for(const e of r.querySelectorAll('summary small'))if(e.textContent.includes('Inferred')){from='event log';e.textContent=e.textContent.replace('Inferred','event log')}
  // The search reads facts only. The advice sentences repeat words such as "pullback" on other books' trades.
  r.facts=[r.dataset.date,+d[2]+' '+MONTHS[+d[1]]+' '+d[0],when.textContent,when.textContent.replace(/^0/,''),what.textContent,what.textContent.endsWith('PE')?'put':'call',r.dataset.book,code,path.textContent,r.querySelector('.body p b').textContent,r.rs<0?'loss lost':'win won',from].join(' | ').toLowerCase();
  for(const b of r.querySelectorAll('.sub b'))if(b.textContent==='0.00')b.className='';
}
const CARDS=[['Account trades',null,'318 in the day files, 16 in the event log only'],['Price paid','333 right','1 wrong. '+holes+' have a hole in the quotes'],['First bid estimate red',red.loss.join(' of '),'of the losers, and '+red.win.join(' of ')+' of the winners'],['Lost after ≥5%% high',five+' of '+red.loss[1],'Among all losers']];
[...document.querySelectorAll('.card')].forEach((c,i)=>{const [t,n,u]=CARDS[i];c.querySelector('small').textContent=t;if(n)c.querySelector('.num').textContent=n;c.querySelector('.sub').textContent=u});
document.querySelector('.hint').append(' The counts above take every trade but the one with the wrong price. Document 195 counts 282 of the 334.');
book.id='book';book.setAttribute('aria-label','Book that gave the trade');
book.innerHTML='<option value="">Every book the account used</option>'+Object.entries(per).sort((a,b)=>b[1]-a[1]).map(([n,c])=>'<option value="'+n+'">'+n+' · '+c+' trades</option>').join('');day.after(book);find.placeholder='Book, strike, call, 24 Dec, 09:28…';
// A match starts at the start of a word; three letters or fewer must be the whole word (PE is not "peak", 4 Dec is not 24 Dec).
const odd=c=>/[a-z0-9]/.test(c||' '),hit=(f,q)=>{for(let i=f.indexOf(q);i>=0;i=f.indexOf(q,i+1))if(!odd(f[i-1])&&(q.length>3||!odd(f[i+q.length])))return true;return !q};
function apply(){let n=0,lost=0,sum=0;const q=find.value.toLowerCase().trim();for(const r of rows){r.hidden=!!((day.value&&day.value!==r.dataset.date)||(book.value&&book.value!==r.dataset.book)||(state.value&&!r.dataset.state.split(' ').includes(state.value))||!hit(r.facts,q));if(!r.hidden){n++;lost+=r.rs<0;sum+=r.rs}}document.querySelector('#count').textContent=lost+' lost of '+n+' · '+rs(sum)}
for(const f of [day,book,state,find])f.addEventListener('input',apply);
document.querySelector('#reset').addEventListener('click',()=>{day.value=book.value=state.value=find.value='';apply()});apply();
</script>'''%(','.join("%s:'%s'"%(("'"+c+"'") if re.search(r'\W',c) else c,N[c]) for c in codes),late)
nl='\r\n' if '\r\n' in s else '\n'
if '\r\n' in s[a:b]: js=js.replace('\n','\r\n')
new=s[:a]+js+s[b:]; open('195M_all_in_one.html','w',encoding='utf-8',newline='').write(new)
A,B=s.split(nl),new.split(nl); name='docs/195M_SEARCHABLE_TRADE_REVIEW_25DEC.html'
end='\\ No newline at end of file'
D=list(difflib.unified_diff(A,B,'a/'+name,'b/'+name,lineterm=''))
assert not s.endswith(nl) and A[-1]==B[-1]                      # the last line has no line end in either file, and is the same
i=max(k for k,v in enumerate(D) if v==' '+A[-1]); D.insert(i+1,end)
open('195M_all_in_one.patch','w',encoding='utf-8',newline='').write(''.join(x+('\n' if k==i or x==end or x.startswith(('---','+++','@@')) else nl) for k,x in enumerate(D)))   # line i is the last line: no line end
print('books named',len(codes),'| flagged trades by letter',{c:late.count(c) for c in 'nsrtdiwx'},'| patch lines',len(D))

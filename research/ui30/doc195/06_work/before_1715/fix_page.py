"""Makes 195M_fixed.html from docs/195M: only the page's own script changes, no data line. Names come from apex/book_names.py."""
import re
SRC='D:/ApexOptions/docs/195M_SEARCHABLE_TRADE_REVIEW_25DEC.html'
s=open(SRC,encoding='utf-8',newline='').read(); a=s.index('<script>'); b=s.index('</script>',a)+9
tab=open('D:/ApexOptions/apex/book_names.py',encoding='utf-8').read().split('TABLE = r"""')[1].split('"""')[0].strip().splitlines(); N={l.split('|')[0]:l.split('|')[2] for l in tab}
codes=sorted(set(re.findall(r'Source · account file</small><b>([^<]*)</b>',s))); miss=[c for c in codes if c not in N]; assert not miss,miss
js='''<script>
// Book names: apex/book_names.py, short names.
const NAMES={%s};
const MONTHS=['','Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'];
const day=document.querySelector('#day'),state=document.querySelector('#state'),find=document.querySelector('#find'),rows=[...document.querySelectorAll('details')];
const rs=n=>(n<0?'−₹':'+₹')+Math.abs(Math.round(n)).toLocaleString('en-IN'),book=document.createElement('select'),per={};
for(const r of rows){
  const cell=r.querySelector('.rail').lastElementChild,name=cell.querySelector('b'),code=name.textContent,[when,what,path,first,best,out]=r.querySelectorAll('summary b'),d=r.dataset.date.split('-');
  r.dataset.book=NAMES[code]||code;per[r.dataset.book]=(per[r.dataset.book]||0)+1;name.textContent=r.dataset.book;cell.append(' · '+code);
  r.rs=+out.textContent.replace('−','-').replace(/[+,]/g,'');r.inferred=r.querySelector('summary').textContent.includes('Inferred');
  // The search reads facts only. The advice sentences repeat words such as "pullback" on other books' trades.
  r.facts=[r.dataset.date,+d[2]+' '+MONTHS[+d[1]]+' '+d[0],when.textContent,when.textContent.replace(/^0/,''),what.textContent,what.textContent.endsWith('PE')?'put':'call',r.dataset.book,code,path.textContent,r.querySelector('.body p b').textContent,r.rs<0?'loss lost':'win won',r.inferred?'inferred':'export'].join(' | ').toLowerCase();
  // The saved quotes do not match the price paid: no first mark and no best move can be shown for these.
  if(r.lastElementChild.lastElementChild.textContent.includes('price alignment'))for(const b of [first,best]){b.textContent='?';b.className='warn'}
  for(const b of r.querySelectorAll('.sub b'))if(b.textContent==='0.00')b.className='';
}
book.id='book';book.setAttribute('aria-label','Book');
book.innerHTML='<option value="">All books</option>'+Object.entries(per).sort((a,b)=>b[1]-a[1]).map(([n,c])=>'<option value="'+n+'">'+n+' · '+c+' trades</option>').join('');day.after(book);find.placeholder='Book, strike, call, 24 Dec, 09:28…';
// A match starts at the start of a word; three letters or fewer must be the whole word (PE is not "peak", 4 Dec is not 24 Dec).
const odd=c=>/[a-z0-9]/.test(c||' '),hit=(f,q)=>{for(let i=f.indexOf(q);i>=0;i=f.indexOf(q,i+1))if(!odd(f[i-1])&&(q.length>3||!odd(f[i+q.length])))return true;return !q};
function apply(){let n=0,lost=0,sum=0,inf=0;const q=find.value.toLowerCase().trim();for(const r of rows){r.hidden=!!((day.value&&day.value!==r.dataset.date)||(book.value&&book.value!==r.dataset.book)||(state.value&&!r.dataset.state.split(' ').includes(state.value))||!hit(r.facts,q));if(!r.hidden){n++;lost+=r.rs<0;sum+=r.rs;inf+=r.inferred}}document.querySelector('#count').textContent=lost+' lost of '+n+' · '+rs(sum)+(inf?' · '+inf+' inferred':'')}
for(const f of [day,book,state,find])f.addEventListener('input',apply);
document.querySelector('#reset').addEventListener('click',()=>{day.value=book.value=state.value=find.value='';apply()});apply();
</script>'''%','.join("%s:'%s'"%(("'"+c+"'") if re.search(r'\W',c) else c,N[c]) for c in codes)
js=js.replace('\n','\r\n') if '\r\n' in s[a:b] else js
open('195M_fixed.html','w',encoding='utf-8',newline='').write(s[:a]+js+s[b:]); print('codes named',len(codes),codes)

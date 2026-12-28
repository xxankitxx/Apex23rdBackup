"""Bundle the per-book results and the strongest counterexamples into a local file."""
import csv,json,collections
from pathlib import Path
from report205 import B
from shadow_orders import policy
from shadow_report import rows

def build():
    test=rows('shadow_choices')
    assert len(test)==len(set(t['book']for t in test))==171
    books={x['book']:dict(meta=x,rules={},regimes=[],changes={},native=None)for x in test}
    labels={k:v for k,v in policy.LABELS.items() if k!='base'}
    labels['past_weakness']='Require price confirmation for a repeatedly losing source in that regime'
    for t in rows('native_summary'):
        if t['sample']=='verified_ex_defect':books[t['book']]['native']=t
    for t in rows('shadow_regimes'):books[t['book']]['regimes'].append(t)
    for t in rows('shadow_checks'):
        if t['day']=='2026-10-19':continue
        s=books[t['book']].setdefault('checked',[0,0,0])
        s[0]+=int(t['orders']);s[1]+=int(t['matches']);s[2]+=float(t['delta'])
    def add(row,k):
        row.pop('dates',None)
        books[row['book']]['rules'].setdefault(k,{})[row['sample']]=row
    for t in rows('shadow_comparison'):add(t,t['rule'])
    for t in rows('context_summary'):add(t,'past_weakness')
    for lab in ('shadow','context'):
        for t in rows(lab+'_orders'):
            if t['day']=='2026-10-19':continue
            dest=books[t['book']]['changes'].setdefault(t['rule'],[])
            dest.append([t[k]for k in ('day','at','key','kind','regime','baseNet','newNet','delta','source')])
    for book,z in books.items():
        assert z['native'] and z['rules'].keys()==labels.keys()
        for k,v in z['rules'].items():
            changes=z['changes'].get(k,[])
            assert abs(sum(float(t[7]) for t in changes)-float(v['all'].get('delta') or 0))<.01,(book,k)
            z['changes'][k]=sorted(changes,key=lambda x:-abs(float(x[7])))
    tpl=Path(__file__).with_name('books.html').read_text('utf8')
    payload=json.dumps(dict(books=books,labels=labels),ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
    out=B/'Books-207.html';out.write_text(tpl.replace('/*PAYLOAD*/',payload),'utf8')
    print(len(books),'books',len(labels),'tests',out.stat().st_size,'bytes')
if __name__=='__main__':build()

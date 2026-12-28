"""Agent 25: on top of agent 06's page. The 16 trades of 2 and 9 November are in the engine's own event log (agent 01, and my own count from the log), so
the page must not call them inferred. Words only: no trade line, number or filter changes. Writes the page copy and a patch against the PRESENT page's agent-06 version."""
import sys; sys.path.insert(0,'D:/ApexOptions/research/ui30/doc195/25_work'); import hdr
import difflib
A='D:/ApexOptions/research/ui30/doc195/25_work/tree/docs/195M_SEARCHABLE_TRADE_REVIEW_25DEC.html'; O='D:/ApexOptions/research/ui30/doc195/25_work/t5/'
t=open(A,encoding='utf-8',newline='').read(); n=t
def one(a,b):
    global n; assert n.count(a)==1,(n.count(a),a); n=n.replace(a,b)
one("r.inferred=r.querySelector('summary').textContent.includes('Inferred');","r.inferred=r.querySelector('summary').textContent.includes('Inferred');\n  if(r.inferred)for(const s of r.querySelectorAll('summary small'))if(s.textContent.includes('Inferred'))s.textContent=s.textContent.replace('Inferred','event log');")
one("r.inferred?'inferred':'export'","r.inferred?'event log inferred':'export'")
one("inf+' inferred'","inf+' from the event log'")
one("book.id='book';","for(const s of document.querySelectorAll('.card .sub'))if(s.textContent.includes('16 inferred'))s.textContent='318 in the day files, 16 in the event log only';book.id='book';")
open(O+'195M_wording.html','w',encoding='utf-8',newline='').write(n)
L=list(difflib.unified_diff(t.splitlines(True),n.splitlines(True),'a/docs/195M_SEARCHABLE_TRADE_REVIEW_25DEC.html','b/docs/195M_SEARCHABLE_TRADE_REVIEW_25DEC.html',n=1))
open(O+'195M_wording.patch','w',encoding='utf-8',newline='').writelines(L); print('patch lines',len(L))

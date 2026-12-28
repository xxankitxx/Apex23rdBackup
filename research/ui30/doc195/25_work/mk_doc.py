"""Agent 25: one patch for docs/195 = agent 01's Section 1 + agent 06's Section 4 + three sentences I found not exact. Built on the PRESENT file; the document itself is not touched."""
import hdr, difflib, re
W='D:/ApexOptions/research/ui30/doc195/25_work/'; N='docs/195_FULL_PERIOD_TRADES_AND_DYNAMIC_LEVELS_25DEC.md'
a=open('D:/ApexOptions/'+N,encoding='utf-8',newline='').read(); assert a==open(W+'tree_before/'+N,encoding='utf-8',newline='').read(),'the document changed since my copy'
t=open(W+'tree/'+N,encoding='utf-8',newline='').read()
def one(x,y):
    global t; assert t.count(x)==1,(t.count(x),x[:60]); t=t.replace(x,y)
one("The same ₹1 lakh carried from day to day would have become about ₹3,000.","The same ₹1 lakh carried from day to day would have shrunk to between ₹2,000 and ₹4,000, depending on the price used.")
one("For the eight dated 23–24 December I retained the actual paper account net and its recorded account fills.","For the eight dated 23–24 December I retained the paper account's own net and fills. These fills are the engine's estimate from the order book on screen, not orders: @@EIGHT@@")
one("That screen used the engine's own pause mark, which 83 of the 170 books can never carry, so it was not the same test for every book.","That screen used the engine's own pause mark. 83 of the 170 books never carried one: the code never gives it to the 33 council books, and an account does not copy it from the book it follows. So it was not the same test for every book.")
import sys
if len(sys.argv)>1: t=t.replace('@@EIGHT@@',sys.argv[1])
assert '@@' not in t
open(W+'195_doc_corrected.md','w',encoding='utf-8',newline='').write(t)
L=list(difflib.unified_diff(a.splitlines(True),t.splitlines(True),'a/'+N,'b/'+N,n=1)); open(W+'195_doc_corrected.patch','w',encoding='utf-8',newline='').writelines(L); print('patch lines',len(L))
num=lambda s:[int(v.replace(',','')) for v in re.findall(r'\d[\d,]*',s) if int(v.replace(',','') or 0)>1000]
o=open(W+'tree/'+N,encoding='utf-8').read(); p=lambda s:next(l for l in s.splitlines() if l.startswith('All 46 sessions, every trade')); q=lambda s:[l for l in s.splitlines() if l.startswith('| ') and s.index(l)>s.index('| Book | Trades | Lost')][:7]
assert num(p(o))==num(p(t)) and q(o)==q(t); print('section 4: same table, same counts as the version that passed 14 of 14')

"""Which ids stand in a page file, and inside which part of the page. Reads only."""
import html.parser, pathlib, sys
VOID = {"meta","link","br","img","input","hr","source","path","circle","line","rect"}
class P(html.parser.HTMLParser):
    def __init__(s): super().__init__(); s.st=[]; s.ids={}; s.text={}
    def handle_starttag(s,t,a):
        a=dict(a); i=a.get("id"); 
        if i: s.ids[i]=dict(tag=t,cls=a.get("class",""),chain=[x for x in s.st if x],hidden="hidden" in a,label=a.get("aria-label",""))
        if t not in VOID: s.st.append(i or ("."+a.get("class","").split()[0] if a.get("class") else t))
    def handle_startendtag(s,t,a):
        a=dict(a); i=a.get("id")
        if i: s.ids[i]=dict(tag=t,cls=a.get("class",""),chain=[x for x in s.st if x],hidden="hidden" in a,label=a.get("aria-label",""))
    def handle_endtag(s,t):
        if t in VOID: return
        if s.st: s.st.pop()
    def handle_data(s,d):
        d=" ".join(d.split())
        if d:
            for x in s.st[-1:]: s.text.setdefault(x,"") ; s.text[s.st[-1]]+=" "+d
def read(p):
    x=P(); x.feed(pathlib.Path(p).read_text(encoding="utf-8")); return x
if __name__=="__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    root=pathlib.Path("D:/ApexOptions")
    old=read(root/"research/ui30/build/static_before/index.html"); new=read(root/"apex/static/index.html")
    print("old ids",len(old.ids),"new ids",len(new.ids),"gone",[i for i in old.ids if i not in new.ids])
    print("added",[i for i in new.ids if i not in old.ids])
    for i,v in old.ids.items(): print(i,"|",v["tag"],"|",">".join(v["chain"][-3:]),"|",old.text.get(i,"")[:60])

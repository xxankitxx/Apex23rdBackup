W="D:/ApexOptions/research/ui30/build/B6_work/"
def edit(p,pairs):
    raw=open(p,encoding="utf-8",newline="").read(); crlf="\r\n" in raw; s=raw.replace("\r\n","\n")
    for a,b in pairs:
        assert s.count(a)==1,(p,s.count(a),a[:90]); s=s.replace(a,b)
    open(p,"w",encoding="utf-8",newline="").write(s.replace("\n","\r\n") if crlf else s); print("ok",p)
edit(W+"css.py",[
 (".summitPrimary b::before { content: none; }\n",""".summitPrimary b::before { content: none; }
@media (max-width: 1340px) { .summitAccount > .summitMore { flex-basis: 100%; } .bar .jumps a[href="#liveCard"] { display: none; } #daypnl { font-size: 13px; } }
"""),
])

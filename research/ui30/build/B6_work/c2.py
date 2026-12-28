W='D:/ApexOptions/research/ui30/build/B6_work/'
s=open(W+'css.py',encoding='utf-8',newline='').read()
a="@media (max-width: 720px) { .waits { grid-template-columns: minmax(0, 1fr); } }\n"
assert s.count(a)==1
s=s.replace(a,a+"""
/* the live card between 1280 and 1400: the line of the total keeps to its own column, and "steady for a minute" gives way first */
#liveCard .sct { grid-template-columns: minmax(0, 1fr); }
#liveCard .sct-head { flex-wrap: wrap; min-height: 0; overflow: hidden; }
""")
a=" .bar .m-label { display: none; } }"
assert s.count(a)==1,s.count(a)
s=s.replace(a," .bar .m-label { display: none; } }\n@media (max-width: 1340px) { .jumps a:nth-of-type(n+3):not(#jumpScores) { display: none; } }")
open(W+'css.py','w',encoding='utf-8',newline='').write(s)

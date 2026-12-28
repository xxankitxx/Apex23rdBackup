import hdr
p='D:/ApexOptions/research/ui30/doc195/25.md'; t=open(p,encoding='utf-8').read()
def one(a,b):
    global t; assert t.count(a)==1,(t.count(a),a[:70]); t=t.replace(a,b)
one("- **02, \"the old ask flatters Opening range only\".** Not shown. Opening range +0.24 % (-0.01 to +0.51), Pullback +0.14 % (-0.04 to +0.34).",
"- **02, \"the old ask flatters Opening range only\".** True of its purchases (+0.45 %, 0.12 to 0.78; Pullback -0.11 %). But its sales are too low by\n  almost as much (+0.37 %, 0.09 to 0.68). Its whole trade is not shown to be flattered: +0.08 % (-0.40 to +0.57).")
one("""  42 are accounts, which do not copy the mark from the book they follow; 8 are small ordinary books that simply had none.""",
"""  42 are accounts, which do not copy the mark from the book they follow. 8 are ordinary books that hold for about a minute and had none by chance.""")
one("| Purchase too cheap, measured against the last price | +0.07 % (-0.07 to +0.23) | -0.09 % (-0.22 to +0.03) |","| Purchase too cheap, measured against the last price | +0.07 % (-0.08 to +0.23) | -0.09 % (-0.22 to +0.03) |")
one("| Sale too low, measured against the last price | +0.10 % (-0.04 to +0.26) | not touched by the rule |","| Sale too low, measured against the last price | +0.10 % (-0.04 to +0.25) | not touched by the rule |")
one("| **Whole trade too kind** | **-0.03 % (-0.25 to +0.23)** | **-0.19 % (-0.40 to +0.03)** |","| **Whole trade too kind** | **-0.03 % (-0.27 to +0.22)** | **-0.19 % (-0.42 to +0.03)** |")
one("on fresh copies of the present files (unchanged at 15:50)","on fresh copies of the present files (still unchanged at 17:57)")
one("- **I broke two running rules.** Many of my scripts ran longer than a minute on the full laptop, and two may have overlapped. Between about 15:00 and\n  16:05 some ran at normal instead of lowered priority, because I had left the header line out; it is back in all of them.",
"- **I broke two running rules.** Many of my scripts ran longer than a minute on the full laptop, and two may have overlapped. Until about 16:05 my test\n  runs and a few scripts ran at normal instead of lowered priority, because the header line was missing. It is now in all my Python scripts.")
one("- Nothing outside `25_work` and this file was written. My scripts are `25_work/s1` to `s17`.","- Nothing in the project outside `25_work` and this file was written. My scripts are `25_work/s1` to `s18`.")
open(p,'w',encoding='utf-8',newline='\n').write(t); print(len(t.splitlines()),'lines')

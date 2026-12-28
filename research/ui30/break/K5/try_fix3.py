# K5: third tried mend, on copy3/static: until the first 3 answers of the day are in (only before buying starts at 09:25) no option and no total
import sys
p='D:/ApexOptions/research/ui30/break/K5/copy3/static/live-card.js'
s=open(p,encoding='utf8',newline='').read()
a="!!v && sod(clock(secs(v.at))) < 33300 ? 'first' : ''"
b="!!v && (sod(clock(secs(v.at))) < 33300 || sod(clock(secs(v.at))) < 33900 && num(v.answered) && v.answered < 3) ? 'first' : ''"
assert s.count(a)==1
open(p,'w',encoding='utf8',newline='').write(s.replace(a,b)); print('ok 3')

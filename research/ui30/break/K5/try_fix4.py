# K5: the first minutes, final form (replaces the `early` line of try_fix.py and try_fix3.py): option, total, tiles and the other side wait together; the levels and the market stay.
p='D:/ApexOptions/research/ui30/break/K5/copy3/static/live-card.js'
s=open(p,encoding='utf8',newline='').read()
i=s.index("    const early = st === 'flat'"); j=s.index('\n',i); nl='\r' if s[j-1]=='\r' else ''
new="""    // Before the open, and until the first three answers of the day are in (only before buying starts, 09:25), there is no option and no total to read.
    const v0 = v, at0 = v ? sod(clock(secs(v.at))) : NaN, early = st !== 'flat' ? '' : txt(t?.why) === 'the market is not open yet' ? 'pre' : at0 < 33300 ? 'first' : at0 < 33900 && !enough(v) ? 'few' : '';
    if (early === 'pre') { m.name = 'Market opens at 09:15'; m.time = 'Buys from 09:25'; }
    if (early) { m.leg = 'No option yet'; m.side = ''; m.lots = early === 'pre' ? 'no prices yet' : 'waiting for the first prices'; v = null; }""".replace('\n',nl+'\n')+nl
s=s[:i]+new+s[j:]
for a,b in [("m.other = o2 ? {","m.other = o2 && !early ? {"),("m.small = small(v, t,","m.small = small(early === 'few' ? v0 : v, t,")]:
    assert s.count(a)==1,a
    s=s.replace(a,b)
open(p,'w',encoding='utf8',newline='').write(s); print('ok 4')

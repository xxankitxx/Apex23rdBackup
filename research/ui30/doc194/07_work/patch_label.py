# Two lines of panels.js, on the COPY only. The present page file is read, never written.
import io
R='D:/ApexOptions/'; C=R+'research/ui30/doc194/07_work/copy/apex/static/panels.js'
s=io.open(R+'apex/static/panels.js',newline='',encoding='utf-8').read()
for a,b in (('const STEP4 = ["15m call below", "Futures", "5m bounce", "1m hold"];',
             'const STEP4 = (side) => ["15m " + (side === "CE" ? "put " : side === "PE" ? "call " : "") + "below", "Futures", "5m bounce", "1m hold"];'),
            ('STEP4.map((label)','STEP4(x?.side).map((label)')):
    assert s.count(a)==1,(s.count(a),a); s=s.replace(a,b)
io.open(C,'w',newline='',encoding='utf-8').write(s); print('copy written')

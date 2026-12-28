"""Step 16: do the new words fit their places? Text measured with the page's fallback font (Segoe UI bold, 8 % added for the web font, which is not on this
machine) against the column widths worked out from live-card.css and style.css. No browser. A sum, not a picture."""
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import sys
from PIL import ImageFont
B='C:/Windows/Fonts/segoeuib.ttf'; N='C:/Windows/Fonts/segoeui.ttf'
def w(s,px,bold=True,track=0.): return ImageFont.truetype(B if bold else N,px*10).getlength(s)/10*1.08+track*px*len(s)
def cols(win):
    big=win>=1700; pad=26 if big else 20; main=min(win-15,1880)-36; inner=main-2-(2*pad+6)
    return dict(money=inner*.88/3-21,small=(main-20)*.9/3.25-30,big=big)
CASE={'FINAL trade line: best +₹28,119 ▼ ₹14,781':lambda c:w('−10.3 %',27 if c['big'] else 21)+14+w('best +₹28,119 ▼ ₹14,781',17 if c['big'] else 14),
      'FINAL trade line, six figures':lambda c:w('+121.4 %',27 if c['big'] else 21)+14+w('best +₹1,28,119 ▼ ₹1,14,781',17 if c['big'] else 14),
      'FINAL day line, six figures':lambda c:w('Day best +₹2,34,149 ▼ ₹1,13,464',16 if c['big'] else 14,False),
      'first idea, trade: ... ▼ ₹14,781 given back':lambda c:w('−10.3 %',27 if c['big'] else 21)+14+w('best +₹28,119 ▼ ₹14,781 given back',17 if c['big'] else 14),
      'first idea, day inside the today line':lambda c:w('Today +₹20,685 · 2 won · 1 lost · day best +₹34,149 ▼ ₹13,464',16 if c['big'] else 14,False)}
SMALL={'small card label':lambda c:w('TODAY · BEST +₹34,149 ▼ ₹13,464',13 if c['big'] else 12,True,.05),'small card label, six figures':lambda c:w('TODAY · BEST +₹2,34,149 ▼ ₹1,13,464',13 if c['big'] else 12,True,.05)}
for win in (1280,1366,1536,1920,2560):
    c=cols(win); print(f"\nwindow {win}: money column {c['money']:.0f} px, small card {c['small']:.0f} px")
    for k,f in CASE.items(): print('   %-58s %4.0f px %s'%(k,f(c),'fits' if f(c)<=c['money'] else 'TOO WIDE'))
    for k,f in SMALL.items(): print('   %-58s %4.0f px %s'%(k,f(c),'fits' if f(c)<=c['small'] else 'TOO WIDE'))

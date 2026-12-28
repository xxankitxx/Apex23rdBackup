from pathlib import Path as P
from xml.sax.saxutils import escape
import re,json,math,hashlib
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Paragraph
from reportlab.lib.styles import ParagraphStyle
T=P(__file__).resolve().parent
assert P.cwd()==P('D:/ApexOptions')
pages=sum([json.loads((T/f'part{i}.json').read_text('utf8')) for i in range(0,26,5)],[])
assert len(pages)==26
ix=P('docs/177_REVIEW_INDEX_22DEC.json')
manifest=json.loads(ix.read_text('utf8'))
assert hashlib.sha256(ix.read_bytes()).hexdigest() in pages[-1][4]
for p,h in manifest['files_sha256'].items():
 assert hashlib.sha256(P(p).read_bytes()).hexdigest()==h,p
name='177_APEXOPTIONS_HANDOVER_22DEC'
mdfile=T/(name+'.md')
pdffile=T/(name+'.pdf')
def table(row):
 return '| '+' | '.join(str(s).replace('|','\\|') for s in row)+' |'
live=P('D:/ApexRepair169-2b8e2e16/livecheck')
photo=live/'screen2/peer.png'
source=live/'measurements.json'
fh=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert fh(photo)=='c5cc1515e83776939153426e4b36d9c64f2199400dbcafd10da5ba126f7a25ba'
assert fh(source)=='74b1db703fe46c0131cc777b4319b09c7b50f81210e14bdad4477fdf2e969dff'
field=json.loads(source.read_text('utf8'))
s=field['phase']['heldCE']
best=field['best']['heldCE']
assert field['peerVerified']==s['n']==283 and s['six']==16 and s['qualified']==s['eligibleCoverage']==0
assert s['fullBid']==138 and s['factors']==[99,281,250,116,19,247]
assert best['bid']==2275 and best['essential'] and best['flow'] and best['qty']==1040
weights=[15,20,30,12,15,8]
assert abs(sum(q['points'] for q in best['factors'])-best['net'])<1e-10
assert abs(sum(q['q']*w for q,w in zip(best['factors'],weights))-65.195175)<1e-10
assert round(100*sum(s['missing'][i] for i in [0,1,4])/sum(s['missing']),1)==77.5
md=['# ApexOptions · Requirements, delivery and open findings','**Document 177 · 22 December 2026 IST · Independent review copy**',
'This document covers the local working tree. Use the [file index](177_REVIEW_INDEX_22DEC.json) with the [PDF edition](../output/pdf/'+name+'.pdf). The reviewer brief is in [section 26](#p26).','## Contents']
md.append('\n'.join(f'- [{i:02d} · {p[1]}](#p{i:02d})' for i,p in enumerate(pages,1)))
for i,(cat,title,lead,blocks,action,refs) in enumerate(pages,1):
 md.extend(['---',f'<a id="p{i:02d}"></a>',f'## {i:02d} · {title}',f'**{cat}**',lead])
 if i==25:md.append('[Original archived screen, reproduced on PDF page 25](../output/pdf/'+name+'.pdf#page=25)')
 for b in blocks:
  if isinstance(b[0],list):
   assert all(len(r)==len(b[0]) for r in b)
   md.append('\n'.join([table(b[0]),table(['---']*len(b[0]))]+[table(r) for r in b[1:]]))
  else:
   assert len(b)==2
   md.extend(['### '+b[0],b[1]])
 md.extend(['> '+action,'*' + refs.replace('_','\\_')+'*','[Contents](#contents)'])
md+=['---','## Local evidence links','The links below are conveniences for reviewers with repository access. Missing or changed paths should be reported. The index covers selected files and does not supply their contents.']
md.extend(['### Additional primary observations outside the repository',
'The archived isolated browser image is reproduced on PDF page 25. These original field files are outside the 510-file workspace index. They may be missing on a second machine. Check these SHA-256 values on the original host.',
'\n'.join(['- \x60'+p.as_posix()+'\x60 · \x60'+fh(p)+'\x60' for p in [source,photo,live/'MEASUREMENTS.md',live/'REPORT.md']]),
'The independent calculator observed the strongest held coverage at '+best['time']+' IST. These are selected aggregates from the archived field measurements. The mean over 283 observations and the contribution at one instant answer different questions.',
'\n'.join([table(['Factor','Numeric / 283','Budget','Mean covered','Mean missing','Covered at 14:22:52','Signed at 14:22:52']),table(['---']*7)]+[table([r['label'],s['factors'][j],w,round(w-s['missing'][j]/283,6),round(s['missing'][j]/283,6),round(r['q']*w,6),round(r['points'],6)]) for j,(r,w) in enumerate(zip(best['factors'],weights))])])
def drawlinks(h,paths):
 out=[]
 for p in paths:
  assert P(p).is_file(),p
  dest=p[5:] if p.startswith('docs/') else '../'+p
  out.append(f'- [{p}]({dest.replace(" ","%20")})')
 if out:md.extend(['### '+h,'\n'.join(out)])
drawlinks('Design and live measurements',['output/pdf/Apex_Seven_Ideas.pdf','output/design/Apex_Seven_Ideas.html','research/release168/passive-live-check-22dec.json','research/audits/doc156/results/verification.json'])
drawlinks('Policy and execution',['run_apex.py','apex/config.py','apex/engine_main.py']+['apex/engine/'+p+'.py' for p in ['conductor','summit_entry','summit_policy','summit_odds','reach','paper','alignment','market','flow','indpanel','dashboard_evidence']])
drawlinks('Evidence, scoring and display',[p for p in sorted(manifest['files_sha256']) if p.startswith('apex/static/insight') or p in ['apex/option_swings.py','apex/dashboard_anchors.py','apex/breadth_live.py','apex/rules/nifty50_20261125.csv','apex/session_evidence.cjs','apex/evidence_recorder.py','apex/static/session-panel.js','apex/static/dashboard-health.js','apex/static/app.js','apex/engine/summit_odds.json']])
paths=[p for p in manifest['files_sha256'] if p.startswith('docs/')]
for a,b,h in [(50,147,'Earlier reviews and probability research'),(148,166,'Trading comparisons, design and corrections'),(167,171,'Live failure and subsequent changes'),(172,176,'Performance reports and saved evidence')]:
 drawlinks(h,sorted([p for p in paths if a<=int(p.split('/')[1].split('_')[0])<=b],key=lambda p:int(p.split('/')[1].split('_')[0])))
mdfile.write_text('\n\n'.join(md)+'\n',encoding='utf8')
for fn,face in [('segoeui.ttf','Reg'),('segoeuib.ttf','Bold')]:
 fm.registerFont(TTFont(face,'C:/Windows/Fonts/'+fn))
W,H=A4;M=40;AW=W-2*M
navy='#112941';teal='#006960';rust='#9F3E22';slate='#3E556A';ink='#172F44';grey='#DBE5EA';white='#FFFFFF';pale='#E5F4F0'
pdf=canvas.Canvas(str(pdffile),pagesize=A4,pageCompression=1)
pdf.setTitle('ApexOptions | Requirements, delivery and open findings | Document 177')
pdf.setAuthor('Codex')
pdf.setSubject('22 December 2026 IST | Independent technical handover')
def rect(x,y,w,h,c):
 pdf.setFillColor(HexColor(c));pdf.rect(x,y,w,h,fill=1,stroke=0)
def txt(x,y,s,f='Reg',size=10,c=ink,r=False):
 pdf.setFont(f,size);pdf.setFillColor(HexColor(c));fn=pdf.drawRightString if r else pdf.drawString
 fn(x,y,s)
def par(s,w,f,sz,color,ratio=1.305):
 style=ParagraphStyle('base',fontName=f,fontSize=sz,leading=sz*ratio,textColor=HexColor(color),splitLongWords=1,allowWidows=1,allowOrphans=1)
 p=Paragraph(escape(s),style)
 pw,ph=p.wrap(w,1500)
 return p,ph
widths={1:[.248,.52,.232],2:[.204,.414,.382],3:[.268,.32,.412],5:[.22,.414,.366],6:[.26,.215,.525],8:[.265,.208,.527],12:[.225,.355,.42],14:[.225,.775],15:[.30,.228,.276,.196],17:[.246,.406,.348],18:[.218,.782],20:[.265,.123,.217,.395],21:[.281,.244,.265,.21],22:[.172,.442,.386]}
marks=[]
for i,(cat,title,lead,blocks,action,refs) in enumerate(pages,1):
 alert=i in (6,15,23,25)
 accent=rust if alert else teal
 tint='#FCF0E8' if alert else pale
 pdf.bookmarkPage('p'+str(i))
 pdf.addOutlineEntry(f'{i:02d}   {title}','p'+str(i),0)
 rect(0,H-43,W,43,navy)
 rect(0,H-46,W,3,'#F28C5B' if alert else '#1EBCAC')
 txt(M,H-27,'APEXOPTIONS', 'Bold',12,white)
 txt(M+101,H-26,'/    INDEPENDENT REVIEW     177','Bold',9,'#B8D5DA')
 txt(W-M,H-26,'22 DEC 2026    ·    IST','Bold',9,white,True)
 txt(M,H-69,cat.upper(),'Bold',10,accent)
 txt(W-M,H-69,f'{i:02d}   /   {len(pages):02d}','Bold',10,slate,True)
 sz=min(26.6,AW*100/fm.stringWidth(title,'Bold',100))
 txt(M,H-101,title,'Bold',sz,navy)
 bottom=57
 rp,rh=par(refs,AW-42,'Reg',8.45,slate,1.19)
 assert rh<=33
 rect(M,48,AW,0.8,grey)
 txt(M,33.5,'TRACE','Bold',8,accent)
 rp.drawOn(pdf,M+40,41.8-rh)
 def layout(k,paint=False):
  y=H-110
  def content(text,x,w,f,sz,col,ratio=1.31):
   nonlocal y
   pr,h=par(text,w,f,sz,col,ratio)
   y-=h
   if paint:pr.drawOn(pdf,x,y)
  content(lead,M,AW,'Reg',12.35*k,slate,1.285)
  y-=10*k
  if paint:rect(M,y,AW,0.75,grey)
  y-=10*k
  if i==25:
   height=AW*863/1338
   y-=height
   if paint:pdf.drawImage(str(photo),M,y,width=AW,height=height,preserveAspectRatio=True)
   y-=11*k
  if i==15:
   if paint:
    txt(M,y-8.5,'BEST HELD COVERAGE','Bold',8.4,slate)
    txt(W-M,y-8.5,'65.195175 covered     /     75 required','Bold',9,accent,True)
    rect(M,y-25,AW,10,'#E2E9EE')
    rect(M,y-25,AW*.65195175,10,teal)
    rect(M+AW*.75-1,y-28,2,16,rust)
   y-=38
  for b in blocks:
   if isinstance(b[0],list):
    widths1=[q*AW for q in widths[i]];assert abs(sum(widths1)-AW)<.01
    for idx,r in enumerate(b):
     x=M;cell=[];pad=6.25*k;vpad=4.33*k
     for j,(t,w) in enumerate(zip(r,widths1)):
      f='Bold' if not idx or j==0 or (i==15 and idx==7) else 'Reg'
      pr,h=par(t,w-2*pad,f,(9.22 if idx==0 else 9.83)*k,white if idx==0 else (navy if j==0 else ink),1.237)
      cell.append((pr,h,x+pad))
      x+=w
     ht=max(item[1] for item in cell)+2*vpad
     if paint:
      rect(M,y-ht,AW,ht,navy if idx==0 else tint if i==15 and idx==7 else '#EAF1F5' if idx%2 else '#F6F9FB')
      for pr,h,x1 in cell:pr.drawOn(pdf,x1,y-ht/2-h/2)
     y-=ht
    y-=10*k
   else:
    content(b[0],M,AW,'Bold',11.75*k,accent,1.17)
    y-=3.25*k
    content(b[1],M,AW,'Reg',10.61*k,ink,1.32)
    y-=10.15*k
  pr,ph=par(action,AW-27,'Bold' if i!=26 else 'Reg',(10.0 if i!=26 else 9.45)*k,navy,1.29)
  ch=ph+18.5*k
  end=y-ch
  if paint:
   y1=max(bottom,end-min(15,(end-bottom)/2))
   rect(M,y1,AW,ch,tint)
   rect(M,y1,3.0,ch,accent)
   pr.drawOn(pdf,M+14,y1+9.25*k)
  return end
 for j in range(109,77,-1):
  k=j/100
  if layout(k)>=bottom:break
 end=layout(k,True)
 assert end>=bottom, (i,k,end)
 marks.append((i,k,round(end-bottom)))
 pdf.showPage()
pdf.save()
print('layout by page, type scale, spare points',marks)
print('Verified all',len(manifest['files_sha256']),'indexed files. Sizes',mdfile.stat().st_size,pdffile.stat().st_size)

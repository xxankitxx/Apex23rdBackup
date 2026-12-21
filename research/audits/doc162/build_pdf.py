"""Render the Doc 162 Markdown using local typefaces. Contains no engine imports."""
from pathlib import Path
from xml.sax.saxutils import escape
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics as pm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor as color
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph, Table, TableStyle, Image, Spacer
from reportlab.lib.utils import ImageReader
import os, re
root=Path(__file__).resolve().parents[3]
md=root/'docs/162_APEXOPTIONS_ENGINEERING_REVIEW_19_TO_21_DEC.md'
out=root/'output/pdf/162_ApexOptions_Engineering_Review.pdf'
out.parent.mkdir(parents=True,exist_ok=True)
for family,file in [('UI','segoeui'),('UIB','segoeuib'),('UIS','seguisb'),('Mono','consola')]:
    pm.registerFont(TTFont(family,str(Path(os.environ['WINDIR'])/'Fonts'/(file+'.ttf'))))
pm.registerFontFamily('UI',normal='UI',bold='UIB')
pm.registerFontFamily('UIS',normal='UIS',bold='UIB')
navy='#11283F'
ink='#1C3549'
sub='#4A6676'
light='#EAF3F4'
soft='#F4F7FA'
teal='#006C70'
lime='#78E2C9'
gold='#AC511D'
warn='#FFF3E9'
accent='#167786'
W,H=A4
left=40
ww=W-2*left
bottom=55
pages=md.read_text(encoding='utf-8').split('\n## ')[1:]
assert len(pages)==22
c=Canvas(str(out),pagesize=A4,pageCompression=1,invariant=1)
c.setTitle('ApexOptions | Engineering review, 19-21 December 2026')
c.setAuthor('Codex | ApexOptions technical handoff')
c.setSubject('Review of Summit trading changes, execution, evidence and reliability')
def text(x,y,s,size=10,font='UI',col=navy,right=False):
    c.setFillColor(color(col))
    c.setFont(font,size)
    (c.drawRightString if right else c.drawString)(x,y,s)
def rect(x,y,w,h,col):
    c.setFillColor(color(col))
    c.rect(x,y,w,h,stroke=0,fill=1)
def para(content,size,lead=None,col=ink,font='UI',align=0):
    b=escape(content)
    b=re.sub(r'`([^`]+)`',lambda m:f'<font name="Mono" size="{size*.955:.2f}" color="{teal}">{m.group(1)}</font>',b)
    b=re.sub(r'\*\*(.+?)\*\*',r'<b>\1</b>',b)
    return Paragraph(b,ParagraphStyle('review',fontName=font,fontSize=size,leading=lead or size*1.36,
        alignment=align,textColor=color(col),splitLongWords=True,spaceAfter=0,spaceBefore=0))
def group(i):
    return next(x for n,x in [(3,'Mandate and scope'),(6,'Historical comparisons'),(11,'Entry and execution'),(14,'Forecast and engine'),(18,'Live market evidence'),(20,'Interface and reliability'),(22,'Independent verification')] if i<=n)
refs=['148-161','148-161','151 / 152','148 / 149','149 / 150','150 / 151','150 / 151','151 / 155','155 / end-of-day journal','155 / trigger records','151 / 156','152 / walk-forward CSV','153 / 154','154 / 158 / logs','158-161','158 / 161','159 / 161','160 / 161','157-161','161 / browser and feed checks','148-161','162 / companion files']
widths={1:[.29,.71],2:[.22,.18,.6],3:[.31,.29,.4],4:[.18,.12,.13,.16,.22,.19],5:[.26,.10,.10,.14,.20,.20],
6:[.28,.14,.2,.2,.18],8:[.14,.18,.145,.115,.22,.20],9:[.211,.14,.09,.16,.217,.182],11:[.14,.44,.42],12:[.35,.42,.23],
13:[.61,.18,.21],14:[.49,.24,.27],15:[.3,.17,.17,.36],19:[.21,.40,.39],20:[.53,.235,.235],21:[.22,.395,.385],22:[.275,.725]}
def grid(i,lines,sz):
    rows=[[v.strip() for v in ln.strip('|').split('|')] for ln in lines if not re.match(r'^\|[: -]+\|',ln)]
    n=len(rows[0])
    cols=[.32,.13,.13,.22,.20] if i==12 and n==5 else widths[i]
    assert n==len(cols) and all(len(r)==n for r in rows)
    narrow=n>=5
    ts=sz*(.835 if narrow else .9)
    pad=(4 if narrow else 6)*sz/11
    val=[]
    for j,row in enumerate(rows):
        arr=[]
        for k,it in enumerate(row):
            numeric=i in (4,5,6,13,14,20) and k>0 or i==9 and k>=2 or i==12 and j>=0 and 'Evidence' in rows[0][0] and k>0
            col='#FFFFFF' if j==0 else (teal if i in (5,6,9) and k==n-1 and it.startswith('+') else gold if it.startswith('-') else ink)
            arr.append(para(it,ts*(.94 if not j else 1),ts*1.26,col,'UIS' if not j or not k else 'UI',2 if numeric else 0))
        val.append(arr)
    obj=Table(val,colWidths=[w*ww for w in cols],hAlign='LEFT')
    style=[('BACKGROUND',(0,0),(-1,0),color(navy)),('ROWBACKGROUNDS',(0,1),(-1,-1),[color(soft),color('#FFFFFF')]),
        ('VALIGN',(0,0),(-1,-1),'MIDDLE'),('LINEBELOW',(0,1),(-1,-1),.45,color('#D7E3E9')),
        ('TOPPADDING',(0,0),(-1,-1),pad),('BOTTOMPADDING',(0,0),(-1,-1),pad),
        ('LEFTPADDING',(0,0),(-1,-1),pad+1),('RIGHTPADDING',(0,0),(-1,-1),pad+1)]
    if i in (5,9):
        n=7 if i==5 else len(rows)-1
        style.append(('BACKGROUND',(0,n),(-1,n),color('#DDF3EE')))
    obj.setStyle(TableStyle(style))
    return obj
def content(i,raw,size):
    objects=[]
    def add(item,gap=8):
        _,h=item.wrap(ww,9999)
        objects.append((item,h,gap*size/11))
    blocks=raw.split('\n\n')
    for block in blocks:
        bl=block.strip()
        if not bl: continue
        if bl.startswith('|'):
            add(grid(i,bl.splitlines(),size),12)
        elif bl.startswith('### '):
            add(para(bl[4:],size*1.17,size*1.46,teal,'UIB'),5)
        elif bl.startswith('!['):
            path=(md.parent/bl.split('](')[1][:-1]).resolve()
            w,h=ImageReader(str(path)).getSize()
            add(Image(str(path),ww,ww*h/w),10)
        elif bl.startswith('> '):
            return objects,para(bl[2:],size*.94,size*1.28,ink,'UIS')
        elif bl.startswith('- ') or bl.startswith('1. '):
            for l in bl.splitlines():
                add(para(l.replace('- ','• ',1) if l.startswith('- ') else l,size,size*1.37),5)
        else: add(para(bl,size,size*1.38),9)
    raise ValueError('Missing review note')
for i,pg in enumerate(pages,1):
    title,body=pg.split('\n',1)
    num,title=title.split(' | ',1)
    assert int(num)==i
    name='part-'+num
    c.bookmarkPage(name)
    c.addOutlineEntry(num+'  '+title,name,level=0)
    rect(0,H-5,W,5,teal)
    rect(left,H-38,12,12,teal)
    rect(left+3,H-35,6,6,'#FFFFFF')
    text(left+19,H-36,'ApexOptions',12,'UIB',navy)
    text(left+103,H-35,'/    ENGINEERING REVIEW     162',8.4,'UIS',sub)
    text(W-left,H-35,'19-21 DECEMBER 2026    /    IST',8.25,'UIS',sub,True)
    rect(left,H-50,ww,.7,'#CAD9E1')
    text(left,H-72,num+'   /   '+group(i).upper(),9,'UIB',teal)
    text(W-left,H-72,'CLAUDE + GEMINI    /    TECHNICAL HANDOFF',8,'UIS',sub,True)
    tsize=min(23,ww*100/pm.stringWidth(title,'UIB',100))
    text(left,H-104,title,tsize,'UIB',navy)
    start=H-122
    for sz10 in range(114,87,-1):
        sz=sz10/10
        objs,note=content(i,body,sz)
        _,noteH=note.wrap(ww-28,999)
        req=sum(h+g for el,h,g in objs)+noteH+24
        if req<=start-bottom:break
    assert req<=start-bottom,(i,req)
    y=start
    external=0
    extra=max(0,start-bottom-req)
    for el,h,g in objs:
        y-=h
        el.drawOn(c,left,y)
        y-=g+min(extra/len(objs),4.2)
    y=min(y,bottom+24+noteH+max(0,extra-65))
    ny=y-24-noteH
    caution=i in (1,6,10,11,17,20,21)
    rect(left,ny,ww,noteH+24,warn if caution else light)
    rect(left,ny,3,noteH+24,gold if caution else teal)
    note.drawOn(c,left+14,ny+12)
    rect(left,39,ww,.6,'#CCD9E0')
    text(left,23,'EVIDENCE    /    '+refs[i-1],8.4,'UIS',sub)
    text(W-left,23,f'{num}    /    {len(pages)}',9,'UIB',navy,True)
    print(num,sz,round(ny),round(extra),title[:20])
    c.showPage()
c.save()

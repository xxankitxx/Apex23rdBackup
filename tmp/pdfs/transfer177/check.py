from pathlib import Path as P
import pymupdf as fitz
import json,re
from PIL import Image
T=P(__file__).resolve().parent
def norm(s):return re.sub(r'\s','',s)
pages=sum([json.loads((T/f'part{i}.json').read_text('utf8')) for i in range(0,26,5)],[])
doc=fitz.open(next(T.glob('*.pdf')))
assert len(doc)==len(doc.get_toc())==len(pages)==26
missing=[]
def check(p,t):
 if isinstance(t,list):
  for v in t:check(p,v)
 else:
  if norm(t).casefold() not in p:missing.append((i,t[:45]))
out=Image.new('RGB',(5*304,6*428),'#96a7b8')
for i,(page,txt) in enumerate(zip(doc,pages),1):
 src=norm(page.get_text()).casefold()
 check(src,txt)
 assert '\ufffd' not in src
 for b in page.get_text('blocks'):
  assert b[0]>15 and b[2]<page.rect.x1-15 and b[1]>4 and b[3]<page.rect.y1-2,(i,b)
 im=Image.open(T/f'view-{i:02}.png')
 im.thumbnail((295,419))
 out.paste(im,((i-1)%5*304+5,(i-1)//5*428+4))
out.save(T/'sheet.png')
for i in (15,25):
 doc[i-1].get_pixmap(matrix=fitz.Matrix(1.35,1.35)).save(T/f'p{i}.png')
assert not missing
assert len(doc[24].get_images())==1

print('check',len(doc),'pages and bookmarks, missing entries',len(missing),missing[:12])
print('min margin',min(b[0] for p in doc for b in p.get_text('blocks')))

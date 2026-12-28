import sys; sys.path.insert(0,'D:/ApexOptions/research/ui30/doc195/25_work'); import hdr
import sys,time,pathlib,shutil
t=time.time(); sys.path.insert(0,'D:/ApexOptions/research/ui30/doc195/25_work/t3'); import test_archive as T
p=pathlib.Path('D:/ApexOptions/research/ui30/doc195/25_work/t3/tmp'); shutil.rmtree(p,ignore_errors=True); p.mkdir()
T.test_archive(p); print('archive test passed in',round(time.time()-t),'s'); shutil.rmtree(p,ignore_errors=True)

import sys,warnings; warnings.filterwarnings('ignore')
sys.path[:0]=['D:/ApexOptions/research/shadow30','D:/ApexOptions/research/books25dec']
import bench30 as Q, bench as B, numpy as np, pandas as pd, time
pd.set_option('display.width',250,'display.max_columns',50,'display.max_rows',400)
FAM='c20_8x c20_9x c20_9t c20_9v c20_9e c20_9h c20_9s c20_9y c20_9x_r002 c20_9x_r004 RAW'.split()
hm=lambda t:time.strftime('%H:%M:%S',time.gmtime(t+19800))

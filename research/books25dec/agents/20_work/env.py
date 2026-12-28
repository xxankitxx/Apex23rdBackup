import os,sys,tempfile
os.environ['APEX_PORT']='9790'; os.environ['APEX_DATA']=tempfile.mkdtemp(prefix='a20_'); sys.dont_write_bytecode=True
sys.path[:0]=['D:/ApexStage','D:/ApexStage/tests','D:/ApexOptions/research/books25dec']

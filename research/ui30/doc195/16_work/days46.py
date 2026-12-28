# The 46 recorded days through the same frozen build.py: minute bars made from one price a second. days46.py <folder> <spare>
import sys,numpy as np,lib16,runpy
S=sys.argv[1]; D0,B0,n0=lib16.load("spot"); D0,B0,n0=D0[-25:],B0[-25:],n0[-25:]; Z=[np.load(f"{S}/sec_{q}.npz") for q in (0,16,32)]; PX=np.concatenate([z["px"] for z in Z]).astype(float); D1=[str(d) for z in Z for d in z["days"]]; n1=np.array([375 if d>="2026-12-07" else 360 for d in D1]); B1=np.empty((len(D1),375,4))
for i in range(len(D1)):
    q=PX[i,900:23400].reshape(375,60); B1[i]=np.stack([q[:,0],q.max(1),q.min(1),q[:,-1]],1); B1[i,n1[i]:]=B1[i,n1[i]-1,3]
lib16.load=lambda w:(D0+D1,np.concatenate([B0,B1]),np.r_[n0,n1]); sys.argv=["build.py","spot","25","999",f"{S}\\q_0.npz"]; runpy.run_path("build.py")

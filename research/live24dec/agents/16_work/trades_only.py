src=open("two.py").read(); a,b=src.split('F="rand2y.npz"'); exec(a)
n=0; ST=np.full((len(days),2,NB),9.); need={r['day'] for r in Tr}
for i,d in enumerate(days):
    if d in need:
        x=idx('bnf',d)
        if np.isfinite(x[:,3]).sum()>=300: ST[i]=states(x)
RET=np.full((len(days),2,NB),np.nan); body=b.split('NM={')[0].split('half=days')[1]; ix={d:i for i,d in enumerate(days)}; half=days[len(days)//2]
print("sessions",len(days),"second half from",half); exec("T=[]\n"+body.split("T=[]\n")[1]); exec("NM={"+b.split("NM={")[1])

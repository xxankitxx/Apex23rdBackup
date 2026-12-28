from core import *
D=table(False);xs=D['S1']-D['S'];xf=D['Fs1']-D['Fs'];gap=np.abs(xs-xf);one=D['call']
print('index move minus forward move, size: 50,90,99,99.9,100 of 100',np.round(np.percentile(gap[one],[50,90,99,99.9,100]),1))
for hh in (5,10,15,20):print(hh,'min: largest',np.round(np.sort(gap[one&(D['h']==hh)])[-6:],1))
for i in np.where(one&(gap>40))[0][:40]:
    sec=int(D['i'][i])*5+33300;print(D['names'][int(D['day'][i])],f"{sec//3600:02d}:{sec%3600//60:02d}:{sec%60:02d} +{int(D['h'][i])} min  index {D['S'][i]:.2f} -> {D['S1'][i]:.2f}  forward {D['Fs'][i]:.2f} -> {D['Fs1'][i]:.2f}  future {D['F'][i]:.2f} -> {D['F1'][i]:.2f}")

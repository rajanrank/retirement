import json,numpy as np
sil=[(7.99,8.71),(15.76,16.75),(18.78,19.60),(21.87,22.72),(24.24,25.05),(28.67,29.24),(34.79,35.52),(46.81,47.59),(50.41,51.17),(54.56,55.10)]
P=0.16
start,end=0.42,72.95
segs=[];cur=start
for a,b in sil:
    segs.append((cur,a+P)); cur=b-P
segs.append((cur,end))
segs=[(round(a,3),round(b,3)) for a,b in segs]
# watermark intervals
r=np.load("analysis/wm.npy"); t=np.arange(len(r))/10
def iv(mask):
    out=[];on=None
    for i,m in enumerate(mask):
        if m and on is None: on=t[i]
        if not m and on is not None: out.append((round(on-0.25,2),round(t[i]+0.15,2)));on=None
    if on is not None: out.append((round(on-0.25,2),round(t[-1]+0.2,2)))
    return out
ur=iv(r[:,1]>3.5); lf=iv(r[:,3]>8)
json.dump({"segs":segs,"ur":ur,"lf":lf},open("analysis/plan.json","w"),indent=1)
tot=sum(b-a for a,b in segs); print(len(segs),"segs",round(tot,2),"s"); print(ur);print(lf)

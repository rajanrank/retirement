# Original synthesized background track (no samples, no third-party audio) -> zero copyright risk
import numpy as np,subprocess,sys
SR=48000; DUR=float(sys.argv[1]) if len(sys.argv)>1 else 72.0
BPM=108; beat=60/BPM; bar=4*beat
N=int(DUR*SR); L=np.zeros(N); R=np.zeros(N)
rng=np.random.default_rng(11)
def midi(n): return 440*2**((n-69)/12)
def add(sig,t0,pan=0.0,g=1.0):
    i=int(t0*SR); j=min(N,i+len(sig))
    if i>=N: return
    s=sig[:j-i]*g; L[i:j]+=s*(1-pan)*0.5*2**0.5; R[i:j]+=s*(1+pan)*0.5*2**0.5
def env(n,a,d,s,r,tot):
    t=np.arange(int(tot*SR))/SR; e=np.ones_like(t)*s
    e[t<a]=t[t<a]/a; m=(t>=a)&(t<a+d); e[m]=1-(1-s)*(t[m]-a)/d
    rs=tot-r; m=t>=rs; e[m]*=np.clip(1-(t[m]-rs)/r,0,1); return e
def lp(x,fc):
    a=np.exp(-2*np.pi*fc/SR); y=np.zeros_like(x); acc=0.0
    # vectorised one-pole via lfilter-like loop in chunks
    from scipy.signal import lfilter
    return lfilter([1-a],[1,-a],x)
# progression Am F C G  (vi-IV-I-V) - uplifting/reflective
prog=[[48,52,55],[55,59,62],[57,60,64],[53,57,60]]
roots=[48,43,45,41]
nb=int(np.ceil(DUR/bar))+1
for b in range(nb):
    t0=b*bar; ch=prog[b%4]
    # pad
    tt=np.arange(int(bar*1.15*SR))/SR
    pad=sum(np.sin(2*np.pi*midi(n+12)*tt*(1+d))*0.33 for n in ch for d in (-0.003,0.003))
    pad=lp(pad,1800)*env(0,0.5,0.3,0.8,0.5,bar*1.15)
    add(pad,t0,0,0.10)
    # sub bass
    tb=np.arange(int(bar*SR))/SR
    bs=np.sin(2*np.pi*midi(roots[b%4])*tb)*env(0,0.02,0.4,0.6,0.2,bar)
    if b>=2: add(bs,t0,0,0.16)
    # pluck arpeggio 8ths
    if b>=1:
        pat=[0,1,2,1,0,2,1,2]
        for k in range(8):
            n=ch[pat[k]]+24; tp=np.arange(int(0.6*SR))/SR
            pl=(np.sin(2*np.pi*midi(n)*tp)+0.3*np.sin(4*np.pi*midi(n)*tp)+0.1*np.sin(6*np.pi*midi(n)*tp))*np.exp(-tp*7)
            add(pl,t0+k*beat/2,(-0.4 if k%2 else 0.4),0.045)
    # drums from bar 2
    if b>=2:
        for k in range(4):
            tk=np.arange(int(0.35*SR))/SR
            if k in (0,2):
                f=55+90*np.exp(-tk*30); kick=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-tk*9)
                add(kick,t0+k*beat,0,0.30)
            if k in (1,3):
                sn=lp(rng.standard_normal(int(0.2*SR)),5000)*np.exp(-np.arange(int(0.2*SR))/SR*22)
                add(sn,t0+k*beat,0,0.05)
            hh=rng.standard_normal(int(0.05*SR)); hh=hh-lp(hh,7000); hh*=np.exp(-np.arange(len(hh))/SR*80)
            add(hh,t0+k*beat+beat/2,0.3,0.06)
# fade in/out
t=np.arange(N)/SR
fade=np.clip(t/1.5,0,1)*np.clip((DUR-t)/2.5,0,1)
L*=fade;R*=fade
# simple stereo reverb-ish: short multitap
for d,g in [(0.031,0.25),(0.047,0.2),(0.073,0.15),(0.11,0.1)]:
    k=int(d*SR); L[k:]+=R[:-k]*g*0.5; R[k:]+=L[:-k]*g*0.5
m=np.stack([L,R],1); m/=np.abs(m).max()*1.1
m.astype(np.float32).tofile("/tmp/claude-0/s/155178037622/scratchpad/music2.f32")
subprocess.run(["ffmpeg","-v","error","-y","-f","f32le","-ar",str(SR),"-ac","2","-i","/tmp/claude-0/s/155178037622/scratchpad/music2.f32","audio/music.wav"],check=True)
print("music",DUR)

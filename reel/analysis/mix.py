import numpy as np,subprocess,sys
sys.argv=['x','none']
exec(open('analysis/render.py').read().split('# ---------- camera')[0])
CT=[P(8.75), P(13.55), P(29.3), P(42.65), P(60.25), P(69.25)]
SR=48000; TOT=PROG_LEN+END_LEN; N=int(TOT*SR)+SR
rng=np.random.default_rng(3); sfx=np.zeros((N,2))
from scipy.signal import butter,sosfilt
def put(x,t,g):
    i=int(t*SR); j=min(N,i+len(x)); sfx[i:j]+=x[:j-i,None]*g if x.ndim==1 else x[:j-i]*g
def whoosh(d=0.7):
    n=int(d*SR); x=rng.standard_normal(n); out=np.zeros(n); k=n//24
    for c in range(24):
        f=300+ (c/24)**1.5*5000
        sos=butter(2,[f*0.7,min(f*1.4,20000)],'bandpass',fs=SR,output='sos'); seg=sosfilt(sos,x)[c*k:(c+1)*k]; out[c*k:(c+1)*k]=seg
    e=np.sin(np.linspace(0,np.pi,n))**2; return out*e/np.abs(out).max()
def pop():
    t=np.arange(int(0.12*SR))/SR; f=900*np.exp(-t*12)+300; return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*40)
def ding():
    t=np.arange(int(0.6*SR))/SR; return (np.sin(2*np.pi*1318*t)+0.5*np.sin(2*np.pi*1976*t))*np.exp(-t*8)
for c in CT: put(whoosh(),max(0,c-0.35),0.22)
for el in ELS:
    pass
for t in [P(0.6),P(4.1),P(17.7),P(22.85),P(33.0),P(35.6),P(45.7),P(55.3)]: put(pop(),t,0.12)
for ts in [P(60.25),P(63.55),P(66.2)]: put(ding(),ts+0.38,0.10)
put(whoosh(0.9),PROG_LEN-0.45,0.25); put(ding(),PROG_LEN+0.9,0.10)
sfx.astype(np.float32).tofile('/tmp/claude-0/s/155178037622/scratchpad/sfx.f32')
subprocess.run(["ffmpeg","-v","error","-y","-f","f32le","-ar",str(SR),"-ac","2","-i","/tmp/claude-0/s/155178037622/scratchpad/sfx.f32","-t",f"{TOT:.3f}","audio/sfx.wav"],check=True)
# voice chain
subprocess.run(["ffmpeg","-v","error","-y","-i","analysis/voice_cut.wav","-af",
 "highpass=f=80,lowpass=f=15000,equalizer=f=250:t=q:w=1.2:g=-2,equalizer=f=3500:t=q:w=1.5:g=2.5,acompressor=threshold=-20dB:ratio=3:attack=8:release=120:makeup=3,alimiter=limit=0.95,apad=whole_dur="+f"{TOT:.3f}",
 "-ar",str(SR),"-ac","2","audio/voice.wav"],check=True)
# mix: music ducked under voice, rises on end card
fc=(f"[1:a]volume=0.32,volume='if(gte(t,{PROG_LEN-0.3:.2f}),2.6,1)':eval=frame[m];"
    "[0:a]asplit[v][sc];[m][sc]sidechaincompress=threshold=0.04:ratio=6:attack=40:release=400[md];"
    "[v][md][2:a]amix=inputs=3:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5:LRA=9[o]")
subprocess.run(["ffmpeg","-v","error","-y","-i","audio/voice.wav","-i","audio/music.wav","-i","audio/sfx.wav","-filter_complex",fc,"-map","[o]","-ar","48000","audio/mix.wav"],check=True)
print("mix ok",TOT)

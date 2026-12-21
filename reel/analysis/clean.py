import numpy as np,subprocess,json,cv2
W,H=720,1280
p=json.load(open("analysis/plan.json"))
dU=np.load("analysis/dU.npy");dL=np.load("analysis/dL.npy")
mU=np.zeros((H,W),np.uint8); m=(dU>8).astype(np.uint8); m[:, :36]=0; m[:15]=0
mU[270:430,490:720]=m
mL=np.zeros((H,W),np.uint8); mL[800:970,50:280]=(dL>22).astype(np.uint8)
k=np.ones((3,3),np.uint8)
mU=cv2.dilate(mU,k,iterations=3)*255; mL=cv2.dilate(mL,k,iterations=4)*255
ur=[[0,9.45]]+p['ur'][3:]; lf=p['lf']
act=lambda L,t:any(a<=t<=b for a,b in L)
dec=subprocess.Popen(["ffmpeg","-v","error","-i","src.mp4","-f","rawvideo","-pix_fmt","bgr24","-"],stdout=subprocess.PIPE)
enc=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s",f"{W}x{H}","-r","30","-i","-","-c:v","libx264","-crf","10","-preset","fast","-pix_fmt","yuv420p","analysis/clean.mp4"],stdin=subprocess.PIPE)
i=0
while True:
    b=dec.stdout.read(W*H*3)
    if len(b)<W*H*3:break
    f=np.frombuffer(b,np.uint8).reshape(H,W,3).copy(); t=i/30
    if act(ur,t): f[260:440,480:720]=cv2.inpaint(f[260:440,480:720],mU[260:440,480:720],6,cv2.INPAINT_TELEA)
    if act(lf,t): f[790:980,40:290]=cv2.inpaint(f[790:980,40:290],mL[790:980,40:290],6,cv2.INPAINT_TELEA)
    enc.stdin.write(f.tobytes()); i+=1
enc.stdin.close();enc.wait();print(i)

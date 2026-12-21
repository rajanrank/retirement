import sys; sys.argv=['x','none']; sys.path.insert(0,'/home/user/retirement/reel2/analysis')
from rhelpers import *
import numpy as np
GUJB=lambda s: GUJ(s,800)
def gt(runs,size,stroke=9): return text_img(runs,GUJB(size),stroke=stroke,stroke_fill=(8,16,34),pad=36)
src=Image.open("/home/user/retirement/reel2/cover/c_14.0.png").convert("RGB")
# ---------- vertical 1080x1920 ----------
z=1.06; cw,ch=W/z,H/z; x0=(W-cw)/2; y0=40
v=src.resize((W,H),Image.BICUBIC,box=(x0,y0,x0+cw,y0+ch)).convert("RGBA")
g=np.zeros((H,W,4),np.uint8); ys=np.arange(H); g[...,:3]=(6,14,30)
g[...,3]=(np.clip((ys-950)/500,0,1)**1.1*235)[:,None].astype(np.uint8); v.alpha_composite(Image.fromarray(g,"RGBA"))
def C(im,cx,cy,base): base.alpha_composite(im,(int(cx-im.width/2),int(cy-im.height/2)))
chip=rrect(380,92,46,GOLD); ImageDraw.Draw(chip).text((190,44),"SIP ગાઇડ",font=GUJB(56),fill=NAVY,anchor="mm"); chip,_=soft_shadow(chip,14,130)
C(chip,W/2,150,v)
C(gt([("રોજના ",WHITE),("₹100",GOLD),(" થી",WHITE)],130),W/2,1230,v)
C(gt([("₹1 કરોડ+",GOLD)],250,12),W/2,1440,v)
tag=rrect(560,110,55,RED); ImageDraw.Draw(tag).text((280,52),"કેવી રીતે?",font=GUJB(72),fill=WHITE,anchor="mm"); tag,_=soft_shadow(tag,14,130)
C(tag,W/2,1650,v)
C(text_img([("*30 વર્ષ SIP, 12% અંદાજિત વળતર ધારીને",(190,200,220))],GUJ(30,500),pad=6,shadow=False),W/2,1775,v)
v.convert("RGB").save("/home/user/retirement/reel2/cover/cover_shorts_1080x1920.jpg",quality=93)
# ---------- horizontal 1280x720 ----------
HW,HH=1280,720
h=Image.new("RGBA",(HW,HH),NAVY+(255,))
# person: crop head+shoulders from source, place right
pc=src.crop((60,180,1020,1600)).resize((int(960*0.62),int(1420*0.62)),Image.LANCZOS).convert("RGBA")
px=HW-pc.width+40; py=-30
m=np.ones((pc.height,pc.width),np.float32); ramp=np.clip(np.arange(pc.width)/160,0,1); m*=ramp[None,:]
pc.putalpha(Image.fromarray((m*255).astype(np.uint8)))
h.alpha_composite(pc,(px,py))
d=ImageDraw.Draw(h)
d.rectangle((0,0,14,HH),fill=GOLD)
def L(im,x,y): h.alpha_composite(im,(int(x),int(y)))
c2=rrect(250,70,35,GOLD); ImageDraw.Draw(c2).text((125,33),"SIP ગાઇડ",font=GUJB(42),fill=NAVY,anchor="mm"); L(c2,60,50)
L(gt([("રોજના ",WHITE),("₹100",GOLD),(" થી",WHITE)],96,7),30,135)
L(gt([("₹1 કરોડ+",GOLD)],170,10),26,265)
t2=rrect(380,86,43,RED); ImageDraw.Draw(t2).text((190,40),"કેવી રીતે?",font=GUJB(56),fill=WHITE,anchor="mm"); L(t2,60,560)
L(text_img([("*30 વર્ષ SIP, 12% અંદાજિત વળતર ધારીને",(170,180,200))],GUJ(24,500),pad=4,shadow=False),64,662)
h.convert("RGB").save("/home/user/retirement/reel2/cover/thumbnail_1280x720.jpg",quality=93)
print("ok")

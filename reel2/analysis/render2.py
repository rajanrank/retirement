# Reel 2: "SIP from Rs 500" - Gujarati kinetic graphics
import sys, math, subprocess, random
sys.path.insert(0, "/home/user/retirement/reel2/analysis")
from rhelpers import *

P = prog
ORANGE = (255, 120, 40)
GUJB = lambda s: GUJ(s, 800)

def gtext(runs, size, stroke=7):
    return text_img(runs, GUJB(size), stroke=stroke, stroke_fill=(8, 16, 34), pad=34)

def gline(runs, size, cy, t0, t1, style="pop", dur=0.32):
    ELS.append(El(gtext(runs, size), W / 2, cy, t0, t1, style=style, dur=dur))

def gwords(words, size, cy, t0, t1, stagger=0.08):
    f = GUJB(size)
    imgs = [text_img([(w, c)], f, stroke=7, stroke_fill=(8, 16, 34), pad=34) for w, c in words]
    space = f.getlength(" ")
    total = sum(i.width - 68 for i in imgs) + space * (len(imgs) - 1)
    x = W / 2 - total / 2
    for k, im in enumerate(imgs):
        ELS.append(El(im, x + (im.width - 68) / 2, cy, t0 + k * stagger, t1, style="pop", dur=0.3))
        x += im.width - 68 + space

def gchip(text, size, cy, t0, t1, bg=GOLD, fg=NAVY):
    f = GUJB(size); tw = int(f.getlength(text)); asc, desc = f.getmetrics()
    im = rrect(tw + 70, asc + desc + 16, (asc + desc + 16) // 2, bg)
    ImageDraw.Draw(im).text((35, 8), text, font=f, fill=fg)
    im, _ = soft_shadow(im, blur=14, alpha=120)
    ELS.append(El(im, W / 2, cy, t0, t1, style="pop", dur=0.32))

def counter(prefix, start, end, suffix, size, cy, t0, t1, dur=0.7, color=GOLD, fmt="{:,}"):
    f = GUJB(size)
    cache = {}
    def fn(frame, dt, rem):
        p = ease_out(dt / dur); v = int(round(start + (end - start) * p))
        key = v
        if key not in cache:
            cache[key] = text_img([(prefix + fmt.format(v) + suffix, color)], f, stroke=8, stroke_fill=(8, 16, 34), pad=34)
        im = cache[key]
        sc = 0.6 + 0.4 * ease_back(dt / 0.3); a = clamp(min(dt * 5, rem / 0.2))
        if a <= 0: return
        if abs(sc - 1) > 0.01: im = im.resize((int(im.width * sc), int(im.height * sc)), Image.BILINEAR)
        if a < 1: im = im.copy(); im.putalpha(im.split()[3].point(lambda q: int(q * a)))
        paste(frame, im, int(W / 2 - im.width / 2), int(cy - im.height / 2))
    ELS.append(Custom(fn, t0, t1))

# ---------- icons ----------
def icon_calendar(s):
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, s * .12, s - 1, s - 1), s // 7, fill=WHITE)
    d.rounded_rectangle((0, s * .12, s - 1, s * .36), s // 7, fill=RED); d.rectangle((0, s * .26, s - 1, s * .36), fill=RED)
    for i in range(3):
        for j in range(3):
            x = s * .14 + i * s * .26; y = s * .45 + j * s * .17
            d.rounded_rectangle((x, y, x + s * .18, y + s * .11), 4, fill=GOLD if (i, j) == (1, 1) else (205, 212, 225))
    for x in (s * .28, s * .72): d.rounded_rectangle((x - 6, 0, x + 6, s * .22), 5, fill=NAVY)
    return im
def icon_hourglass(s):
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((s * .12, 0, s * .88, s * .1), 6, fill=GOLD); d.rounded_rectangle((s * .12, s * .9, s * .88, s - 1), 6, fill=GOLD)
    d.polygon([(s * .2, s * .1), (s * .8, s * .1), (s * .54, s * .5), (s * .8, s * .9), (s * .2, s * .9), (s * .46, s * .5)], fill=WHITE)
    d.polygon([(s * .3, s * .2), (s * .7, s * .2), (s * .5, s * .45)], fill=GOLD)
    d.polygon([(s * .5, s * .62), (s * .74, s * .86), (s * .26, s * .86)], fill=GOLD)
    return im
def icon_rupee(s, col=GOLD):
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((0, 0, s - 1, s - 1), fill=col); d.ellipse((s * .08, s * .08, s * .92, s * .92), outline=(255, 235, 170), width=max(3, s // 22))
    d.text((s / 2, s / 2 + s * .03), "₹", font=GUJ(int(s * .62), 800), fill=NAVY, anchor="mm")
    return im
def icon_x(s):
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((0, 0, s - 1, s - 1), fill=RED)
    w = max(8, s // 8); d.line([(s * .3, s * .3), (s * .7, s * .7)], fill=WHITE, width=w); d.line([(s * .7, s * .3), (s * .3, s * .7)], fill=WHITE, width=w)
    return im

def icon_el(icon, size, cy, t0, t1, cx=W / 2):
    im, _ = soft_shadow(icon(size), blur=14, alpha=130)
    ELS.append(El(im, cx, cy, t0, t1, style="pop", dur=0.35))

ELS.clear()
# ---------- BEATS (source times -> program via P) ----------
# 1 hook
icon_el(lambda s: icon_rupee(s), 120, 1180, P(1.4), P(4.75))
gline([("શું રોકાણ માટે", WHITE)], 96, 1320, P(1.45), P(4.75))
gline([("લાખો રૂપિયા જોઈએ?", GOLD)], 116, 1460, P(3.1), P(4.75))
# 2 NO!
def no_fn(frame, dt, rem):
    a = clamp(min(dt * 8, rem / 0.15))
    sc = 1.9 - 0.9 * ease_out(dt / 0.22)
    im = NO_IMG
    im = im.resize((int(im.width * sc), int(im.height * sc)), Image.BILINEAR)
    if a < 1: im = im.copy(); im.putalpha(im.split()[3].point(lambda q: int(q * a)))
    sx = int(random.Random(int(dt * 60)).uniform(-10, 10) * clamp(1 - dt / 0.5))
    paste(frame, im, int(W / 2 - im.width / 2) + sx, int(1330 - im.height / 2))
NO_IMG = text_img([("ના!", RED)], GUJB(300), stroke=12, stroke_fill=WHITE, pad=40)
ELS.append(Custom(no_fn, P(4.85), P(6.45)))
icon_el(icon_x, 110, 1230, P(4.95), P(6.45), cx=880)
# 3 Rs 500
gchip("મ્યુચ્યુઅલ ફંડમાં", 56, 1150, P(6.3), P(10.6))
gline([("માત્ર", WHITE)], 96, 1290, P(7.3), P(10.6))
counter("₹", 0, 500, " થી", 170, 1450, P(7.85), P(10.6), dur=0.6)
gchip("SIP શરૂ કરો", 58, 1610, P(8.8), P(10.6), bg=TEAL)
# 4 what is SIP
gchip("SIP એટલે?", 64, 1150, P(11.12), P(15.15))
icon_el(icon_calendar, 120, 1445, P(12.4), P(15.15), cx=175)
gline([("દર મહિને", GOLD)], 116, 1450, P(12.5), P(15.15))
gline([("થોડું થોડું રોકાણ", WHITE)], 92, 1585, P(13.1), P(15.15))
# 5 consistency > amount
gline([("રકમ કરતાં", WHITE)], 96, 1180, P(16.2), P(20.6))
gline([("નિયમિતતા", GOLD)], 150, 1340, P(18.6), P(20.6), style="zoom")
gchip("વધુ મહત્વની છે", 60, 1500, P(19.4), P(20.6))
# 6 Rs 100 daily -> Rs 3000 monthly
def eq_fn(frame, dt, rem):
    a = clamp(min(dt / 0.25, rem / 0.2)); t = P(21.6) + dt
    pw, ph = 940, 470; panel = rrect(pw, ph, 40, NAVY + (int(228 * a),)); d = ImageDraw.Draw(panel)
    d.rounded_rectangle((0, 0, pw - 1, ph - 1), 40, outline=GOLD + (int(200 * a),), width=4)
    f1 = GUJB(64); f2 = GUJB(150)
    if t >= P(21.6):
        d.text((pw / 2, 70), "દરરોજ", font=f1, fill=(200, 210, 230, int(255 * a)), anchor="mm")
        p = ease_out((t - P(21.6)) / 0.6); v = int(100 * p)
        d.text((pw / 2, 175), f"₹{v}", font=f2, fill=WHITE + (int(255 * a),), anchor="mm")
    if t >= P(24.45):
        q = ease_out((t - P(24.45)) / 0.35)
        d.line([(120, 268), (120 + (pw - 240) * q, 268)], fill=GOLD + (int(255 * a),), width=5)
        if t >= P(24.6):
            d.text((pw / 2, 318), "મહિને", font=f1, fill=(200, 210, 230, int(255 * a)), anchor="mm")
            p = ease_out((t - P(24.6)) / 0.9); v = int(3000 * p)
            d.text((pw / 2, 405), f"₹{v:,}", font=GUJB(120), fill=GOLD + (int(255 * a),), anchor="mm")
    sc = 0.85 + 0.15 * ease_back(dt / 0.35)
    im = panel if sc > 0.995 else panel.resize((int(pw * sc), int(ph * sc)))
    paste(frame, im, int(W / 2 - im.width / 2), int(1360 - im.height / 2))
ELS.append(Custom(eq_fn, P(21.6), P(27.05)))
# 7 wealth comparison
def wealth_fn(frame, dt, rem):
    a = clamp(min(dt / 0.25, rem / 0.25)); t = P(29.4) + dt
    pw, ph = 960, 700; panel = rrect(pw, ph, 40, NAVY + (int(232 * a),)); d = ImageDraw.Draw(panel)
    d.text((pw / 2, 62), "₹3,000 દર મહિને SIP", font=GUJB(62), fill=GOLD + (int(255 * a),), anchor="mm")
    base = ph - 120
    bars = [(P(29.85), P(32.25), "15 વર્ષ", "₹15 લાખ", 120, TEAL, 15), (P(33.75), P(35.2), "30 વર્ષ", "₹1 કરોડ+", 300, GOLD, 100)]
    for i, (tb, tv, lab, val, hmax, col, num) in enumerate(bars):
        if t < tb: continue
        p = ease_out((t - tb) / 0.9); hh = hmax * p
        cx = pw * (0.3 if i == 0 else 0.7); bw = 210
        d.rounded_rectangle((cx - bw / 2, base - hh, cx + bw / 2, base), 18, fill=col + (int(255 * a),))
        d.text((cx, base + 48), lab, font=GUJB(58), fill=WHITE + (int(255 * a),), anchor="mm")
        if t >= tv:
            q = ease_back((t - tv) / 0.35); fs = int((78 if i == 0 else 92) * max(0.3, q))
            d.text((cx, base - hh - 50), val, font=GUJB(fs), fill=(WHITE if i == 0 else GOLD) + (int(255 * a),), anchor="mm", stroke_width=4, stroke_fill=NAVY)
    d.text((pw / 2, ph - 22), "*12% અંદાજિત વાર્ષિક વળતર ધારીને, ગેરંટી નથી", font=GUJ(28, 500), fill=(170, 180, 200, int(255 * a)), anchor="mm")
    sc = 0.85 + 0.15 * ease_back(dt / 0.35)
    im = panel if sc > 0.995 else panel.resize((int(pw * sc), int(ph * sc)))
    paste(frame, im, int(W / 2 - im.width / 2), int(1380 - im.height / 2))
ELS.append(Custom(wealth_fn, P(29.4), P(38.6)))
# sparkle burst at 1 crore
def burst_fn(frame, dt, rem):
    rng = random.Random(4); cx, cy = W / 2 + 0.2 * 960, 1380 - 350 + 330 - 300 - 60
    for k in range(26):
        ang = rng.uniform(0, 2 * math.pi); sp = rng.uniform(250, 520); r = sp * ease_out(dt / 0.8)
        x = cx + math.cos(ang) * r; y = cy + math.sin(ang) * r * 0.8 + 200 * dt * dt
        a = clamp(1 - dt / 1.1); s = int(rng.uniform(10, 22))
        dot = Image.new("RGBA", (s, s), (0, 0, 0, 0)); ImageDraw.Draw(dot).ellipse((0, 0, s - 1, s - 1), fill=(GOLD if k % 3 else WHITE) + (int(255 * a),))
        paste(frame, dot, int(x), int(y))
ELS.append(Custom(burst_fn, P(35.25), P(36.4)))
# 8 start today / investment needs time
gline([("આજે જ", GOLD)], 150, 1250, P(40.5), P(42.65), style="zoom")
gline([("રોકાણ શરૂ કરો", WHITE)], 104, 1420, P(41.2), P(42.65))
gline([("કારણ કે રોકાણને", WHITE)], 92, 1370, P(42.75), P(45.7))
gline([("સમય જોઈએ", GOLD)], 128, 1510, P(43.6), P(45.7))
# 9 money work for you
gline([("પૈસાને તમારા માટે", WHITE)], 100, 1270, P(46.3), P(49.65))
gline([("કામ કરવા દો", GOLD)], 140, 1430, P(48.2), P(49.65), style="zoom")
# 10 CTA
gchip("SIP પ્લાનિંગ માટે", 62, 1260, P(51.6), PROG_LEN)
gline([("આજે જ સંપર્ક કરો", GOLD)], 116, 1410, P(52.9), PROG_LEN)

# ---------- persistent: top progress bar + brand chip ----------
def topbar(frame, t):
    tot = PROG_LEN + END_LEN
    bar = Image.new("RGBA", (W, 12), (255, 255, 255, 60)); frame.alpha_composite(bar, (0, 0))
    w = int(W * clamp(t / tot));
    if w > 0: frame.alpha_composite(Image.new("RGBA", (w, 12), GOLD + (255,)), (0, 0))
CHIP = None
def brand(frame, t):
    global CHIP
    if CHIP is None:
        f = GUJB(40); txt = "SIP સરળ ભાષામાં"; tw = int(f.getlength(txt))
        CHIP = rrect(tw + 60, 70, 35, NAVY + (215,)); ImageDraw.Draw(CHIP).text((30, 8), txt, font=f, fill=GOLD)
    if 1.0 < t < PROG_LEN:
        a = clamp(min((t - 1.0) / 0.4, (PROG_LEN - t) / 0.3))
        im = CHIP if a >= 1 else CHIP.copy()
        if a < 1: im.putalpha(im.split()[3].point(lambda q: int(q * a)))
        paste(frame, im, int(W / 2 - CHIP.width / 2), 60)

# ---------- camera ----------
PUNCH = [P(4.85), P(7.85), P(18.6), P(35.2), P(40.5), P(48.2)]
def seg_index(t):
    k = 0
    for i, s in enumerate(SEG_STARTS):
        if t >= s: k = i
    return k
def zoom_at(t):
    k = seg_index(t); base = 1.0 if k % 2 == 0 else 1.07
    seg_end = SEG_STARTS[k + 1] if k + 1 < len(SEG_STARTS) else PROG_LEN
    z = base * (1 + 0.035 * (t - SEG_STARTS[k]) / max(0.1, seg_end - SEG_STARTS[k]))
    for ct in PUNCH:
        if 0 <= t - ct < 0.45: z *= 1 + 0.09 * (1 - ease_out((t - ct) / 0.45))
    return z
def shake(t):
    d = t - P(4.85)
    if 0 <= d < 0.4:
        r = random.Random(int(d * 90)); k = 14 * (1 - d / 0.4); return r.uniform(-k, k), r.uniform(-k, k)
    return 0, 0
def camera(img, z, t):
    sx, sy = shake(t)
    if z <= 1.001 and sx == 0: return img
    z = max(z, 1.02) if sx else z
    cw, chh = W / z, H / z; x0 = clamp(540 - cw / 2 + sx, 0, W - cw); y0 = clamp(270 * (1 - 1 / z) + sy, 0, H - chh)
    return img.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + cw, y0 + chh))

grad = np.zeros((H, W, 4), np.uint8); ys = np.arange(H)
al = np.clip((ys - 1000) / 600, 0, 1) ** 1.2 * 215
grad[..., :3] = (6, 14, 30); grad[..., 3] = al[:, None].astype(np.uint8)
topg = np.clip((230 - ys) / 230, 0, 1) * 90
grad[..., 3] = np.maximum(grad[..., 3], topg[:, None].astype(np.uint8))
GRAD = Image.fromarray(grad, "RGBA")

def flash(frame, t):
    for ct in [P(4.85), P(35.2)]:
        d = t - ct
        if 0 <= d < 0.1: frame.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(120 * (1 - d / 0.1)))))

# ---------- end card ----------
END_ELS = []
END_BG = None
def end_card(te, last):
    global END_BG
    if END_BG is None:
        bg = last.convert("RGB").filter(ImageFilter.GaussianBlur(28)).convert("RGBA")
        bg.alpha_composite(Image.new("RGBA", (W, H), NAVY + (200,))); END_BG = bg
    fr = END_BG.copy()
    for e in END_ELS: e.draw(fr, te)
    topbar(fr, PROG_LEN + te)
    return fr
T = END_LEN
END_ELS.append(El(icon_rupee(170), W / 2, 470, 0.05, T, "pop"))
END_ELS.append(El(gtext([("તમારી SIP યાત્રા", WHITE)], 96), W / 2, 680, 0.15, T, "up"))
END_ELS.append(El(gtext([("આજે જ શરૂ કરો", GOLD)], 110), W / 2, 820, 0.3, T, "pop"))
ph_ = rrect(800, 170, 85, GOLD); ImageDraw.Draw(ph_).text((400, 85), "96620 89386", font=ANTON(108), fill=NAVY, anchor="mm")
ph_, _ = soft_shadow(ph_)
END_ELS.append(El(ph_, W / 2, 1040, 0.55, T, "pop", dur=0.4))
END_ELS.append(El(text_img([("કૉલ કરો  •  SIP પ્લાનિંગ  •  મ્યુચ્યુઅલ ફંડ", WHITE)], GUJ(44, 700), pad=14), W / 2, 1210, 0.8, T, "up"))
END_ELS.append(El(text_img([("મ્યુચ્યુઅલ ફંડ રોકાણ બજાર જોખમોને આધીન છે,", (175, 185, 205))], GUJ(30, 500), pad=6, shadow=False), W / 2, 1520, 1.0, T, "fade"))
END_ELS.append(El(text_img([("યોજના સંબંધિત તમામ દસ્તાવેજો ધ્યાનથી વાંચો.", (175, 185, 205))], GUJ(30, 500), pad=6, shadow=False), W / 2, 1565, 1.0, T, "fade"))

DISC = text_img([("મ્યુચ્યુઅલ ફંડ રોકાણ બજાર જોખમોને આધીન છે. યોજના સંબંધિત તમામ દસ્તાવેજો ધ્યાનથી વાંચો.", (225, 230, 240))], GUJ(22, 500), pad=6)
def compose(base_img, t):
    fr = camera(base_img, zoom_at(t), t).convert("RGBA")
    fr.alpha_composite(GRAD)
    for e in ELS: e.draw(fr, t)
    paste(fr, DISC, int(W / 2 - DISC.width / 2), 1800)
    brand(fr, t); topbar(fr, t); flash(fr, t)
    return fr

if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "stills":
        times = [float(x) for x in sys.argv[2:]]; out = []
        for t in times:
            if t < PROG_LEN:
                b = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", ROOT + "analysis/base.mp4", "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
                fr = compose(Image.frombytes("RGB", (W, H), b), t)
            else:
                b = subprocess.run(["ffmpeg", "-v", "error", "-sseof", "-0.1", "-i", ROOT + "analysis/base.mp4", "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
                fr = end_card(t - PROG_LEN, Image.frombytes("RGB", (W, H), b))
            out.append(fr.convert("RGB"))
        cols = 6; rows = math.ceil(len(out) / cols); tw, th = 270, 480
        sheet = Image.new("RGB", (cols * tw, rows * (th + 30)), (30, 30, 30)); d = ImageDraw.Draw(sheet)
        for i, im in enumerate(out):
            x, y = (i % cols) * tw, (i // cols) * (th + 30)
            sheet.paste(im.resize((tw, th)), (x, y + 30)); d.text((x + 6, y + 6), f"{times[i]:.2f}", fill=WHITE, font=MONT(20, 700))
        sheet.save(ROOT + "qa/sheet.jpg", quality=88); print("ok")
    elif mode == "sweep":
        img = Image.new("RGB", (W, H), (200, 200, 200)); t = 0
        while t < PROG_LEN: compose(img, t); t += 1 / 30
        for k in range(int(END_LEN * FPS)): end_card(k / FPS, img)
        print("sweep ok")
    else:
        outp = sys.argv[2]
        dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", ROOT + "analysis/base.mp4", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
        enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                                "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-pix_fmt", "yuv420p", outp], stdin=subprocess.PIPE)
        n = 0; last = None
        while True:
            b = dec.stdout.read(W * H * 3)
            if len(b) < W * H * 3: break
            img = Image.frombytes("RGB", (W, H), b); last = img
            enc.stdin.write(compose(img, n / FPS).convert("RGB").tobytes()); n += 1
        for k in range(int(END_LEN * FPS)): enc.stdin.write(end_card(k / FPS, last).convert("RGB").tobytes())
        enc.stdin.close(); enc.wait(); print("frames", n, "prog", PROG_LEN)

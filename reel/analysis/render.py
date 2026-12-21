# Frame renderer: base talking-head video + kinetic graphics -> 1080x1920 reel
import json, subprocess, sys, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = "/home/user/retirement/reel/"
W, H, FPS = 1080, 1920, 30
F = ROOT + "fonts/"
GOLD = (255, 194, 61); WHITE = (255, 255, 255); NAVY = (9, 22, 46); RED = (232, 72, 72); TEAL = (64, 214, 170)

plan = json.load(open(ROOT + "analysis/plan.json"))
SEGS = plan["segs"]
def prog(s):
    acc = 0.0
    for a, b in SEGS:
        if s < a: return acc
        if s <= b: return acc + (s - a)
        acc += b - a
    return acc
SEG_STARTS = []; acc = 0
for a, b in SEGS: SEG_STARTS.append(acc); acc += b - a
PROG_LEN = acc
END_LEN = 3.8
TOTAL = PROG_LEN + END_LEN

def font(name, size, wght=None):
    f = ImageFont.truetype(F + name, size)
    if wght is not None:
        try: f.set_variation_by_axes([wght] if "Montserrat" in name or "Baloo" in name else [100, wght])
        except Exception: pass
    return f
ANTON = lambda s: font("Anton-Regular.ttf", s)
MONT = lambda s, w=800: font("Montserrat.ttf", s, w)
GUJ = lambda s, w=700: font("BalooBhai2.ttf", s, w)

# ---------- easing ----------
def clamp(x, a=0, b=1): return max(a, min(b, x))
def ease_out(x): x = clamp(x); return 1 - (1 - x) ** 3
def ease_back(x):
    x = clamp(x); c1 = 1.70158; c3 = c1 + 1
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2
def ease_io(x): x = clamp(x); return x * x * (3 - 2 * x)

# ---------- text helpers ----------
def text_img(runs, fnt, stroke=0, stroke_fill=(0, 0, 0), shadow=True, pad=30, spacing=0):
    """runs: list of (text,color). Single line."""
    widths = []
    for t, c in runs:
        widths.append(fnt.getlength(t))
    tw = int(sum(widths) + spacing * max(0, sum(len(t) for t, _ in runs) - 1)) + 2 * pad
    asc, desc = fnt.getmetrics()
    th = asc + desc + 2 * pad
    im = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    if shadow:
        sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(sh); x = pad
        for (t, c), w in zip(runs, widths):
            d.text((x + 4, pad + 8), t, font=fnt, fill=(0, 0, 0, 170), stroke_width=stroke, stroke_fill=(0, 0, 0, 170)); x += w
        sh = sh.filter(ImageFilter.GaussianBlur(9)); im = Image.alpha_composite(im, sh)
    d = ImageDraw.Draw(im); x = pad
    for (t, c), w in zip(runs, widths):
        d.text((x, pad), t, font=fnt, fill=c, stroke_width=stroke, stroke_fill=stroke_fill); x += w
    return im

def rrect(w, h, r, fill, outline=None, ow=0):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(im).rounded_rectangle((0, 0, w - 1, h - 1), r, fill=fill, outline=outline, width=ow)
    return im

def soft_shadow(im, blur=22, alpha=150, off=(0, 14)):
    pad = blur * 3
    out = Image.new("RGBA", (im.width + 2 * pad, im.height + 2 * pad), (0, 0, 0, 0))
    a = im.split()[3].point(lambda v: v * alpha // 255)
    sh = Image.new("RGBA", im.size, (0, 0, 0, 255)); sh.putalpha(a)
    out.paste(sh, (pad + off[0], pad + off[1]), sh)
    out = out.filter(ImageFilter.GaussianBlur(blur))
    out.alpha_composite(im, (pad, pad))
    return out, pad

# ---------- icons ----------
def icon_health(s):
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, s - 1, s - 1), s // 4, fill=WHITE)
    b = s // 5; c = s // 2
    d.rounded_rectangle((c - b // 2 - 4, s // 5, c + b // 2 + 4, s - s // 5), 8, fill=RED)
    d.rounded_rectangle((s // 5, c - b // 2 - 4, s - s // 5, c + b // 2 + 4), 8, fill=RED)
    return im
def icon_shield(s):
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    pts = [(s * .5, s * .04), (s * .92, s * .18), (s * .88, s * .55), (s * .5, s * .96), (s * .12, s * .55), (s * .08, s * .18)]
    d.polygon(pts, fill=GOLD)
    pts2 = [(x * .78 + s * .11, y * .78 + s * .1) for x, y in pts]
    d.polygon(pts2, fill=NAVY)
    # heart
    hs = s * .15; cx, cy = s * .5, s * .45
    d.ellipse((cx - hs * 1.9, cy - hs, cx, cy + hs * .8), fill=WHITE)
    d.ellipse((cx, cy - hs, cx + hs * 1.9, cy + hs * .8), fill=WHITE)
    d.polygon([(cx - hs * 1.8, cy + hs * .05), (cx + hs * 1.8, cy + hs * .05), (cx, cy + hs * 2.1)], fill=WHITE)
    return im
def icon_growth(s):
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, s - 1, s - 1), s // 4, fill=TEAL)
    bw = s * .14; base = s * .82
    for i, h in enumerate([.22, .36, .52]):
        x = s * .18 + i * s * .22
        d.rounded_rectangle((x, base - s * h, x + bw, base), 5, fill=WHITE)
    d.line([(s * .16, s * .55), (s * .42, s * .36), (s * .56, s * .44), (s * .84, s * .18)], fill=NAVY, width=max(4, s // 18))
    d.polygon([(s * .86, s * .13), (s * .86, s * .30), (s * .70, s * .18)], fill=NAVY)
    return im
def icon_check(s, col=TEAL):
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((0, 0, s - 1, s - 1), fill=col)
    d.line([(s * .27, s * .52), (s * .44, s * .68), (s * .74, s * .34)], fill=WHITE, width=max(5, s // 9), joint="curve")
    return im

# ---------- element system ----------
class El:
    """An image placed with centre (cx, cy) shown between t0 and t1 with an animation style."""
    def __init__(self, img, cx, cy, t0, t1, style="up", dur=0.35, out=0.22, shadow=False):
        if shadow:
            img, _ = soft_shadow(img)
        self.img = img; self.cx = cx; self.cy = cy; self.t0 = t0; self.t1 = t1
        self.style = style; self.dur = dur; self.out = out
    def draw(self, frame, t):
        if t < self.t0 or t > self.t1: return
        p = (t - self.t0) / self.dur; q = (self.t1 - t) / self.out if self.out > 0 else 1
        a = clamp(min(p * 1.6, q)); dx = dy = 0; sc = 1.0
        if self.style == "up": dy = (1 - ease_out(p)) * 70 - (1 - clamp(q)) * 25
        elif self.style == "pop": sc = 0.55 + 0.45 * ease_back(p); dy = -(1 - clamp(q)) * 20
        elif self.style == "left": dx = -(1 - ease_out(p)) * 1100
        elif self.style == "right": dx = (1 - ease_out(p)) * 1100
        elif self.style == "fade": pass
        elif self.style == "zoom": sc = 1.35 - 0.35 * ease_out(p)
        if a <= 0: return
        im = self.img
        if abs(sc - 1) > 0.01:
            im = im.resize((max(1, int(im.width * sc)), max(1, int(im.height * sc))), Image.BILINEAR)
        if a < 1:
            im = im.copy(); al = im.split()[3].point(lambda v: int(v * a)); im.putalpha(al)
        x = int(self.cx + dx - im.width / 2); y = int(self.cy + dy - im.height / 2)
        paste(frame, im, x, y)

def paste(frame, im, x, y):
    # clip to frame
    x0, y0 = max(0, x), max(0, y); x1, y1 = min(W, x + im.width), min(H, y + im.height)
    if x1 <= x0 or y1 <= y0: return
    crop = im.crop((x0 - x, y0 - y, x1 - x, y1 - y))
    frame.alpha_composite(crop, (x0, y0))

class Custom:
    def __init__(self, fn, t0, t1): self.fn = fn; self.t0 = t0; self.t1 = t1
    def draw(self, frame, t):
        if self.t0 <= t <= self.t1: self.fn(frame, t - self.t0, self.t1 - t)

ELS = []
def headline_words(words, size, cy, t0, t1, stagger=0.07, color_map=None, font_fn=None):
    """Word-by-word pop line centred at cy. words: list of (word,color)."""
    fn = font_fn or ANTON
    f = fn(size)
    imgs = [text_img([(w, c)], f, pad=24) for w, c in words]
    space = f.getlength(" ")
    total = sum(i.width - 48 for i in imgs) + space * (len(imgs) - 1)
    x = W / 2 - total / 2
    for k, im in enumerate(imgs):
        cx = x + (im.width - 48) / 2
        ELS.append(El(im, cx, cy, t0 + k * stagger, t1, style="pop", dur=0.3))
        x += im.width - 48 + space

def marker_sub(text, size, cy, t0, t1, bg=GOLD, fg=NAVY, font_fn=None):
    f = (font_fn or MONT)(size) if font_fn else MONT(size, 800)
    tw = int(f.getlength(text)); asc, desc = f.getmetrics(); h = asc + desc + 26; w = tw + 56
    txt = Image.new("RGBA", (w, h), (0, 0, 0, 0)); ImageDraw.Draw(txt).text((28, 12), text, font=f, fill=fg)
    def fn(frame, dt, rem):
        p = ease_out(dt / 0.4); a = clamp(min(dt * 4, rem / 0.2))
        if a <= 0: return
        ww = max(2, int(w * p))
        box = rrect(w, h, 14, bg + (int(235 * a),)).crop((0, 0, ww, h))
        x = int(W / 2 - w / 2); y = int(cy - h / 2)
        paste(frame, box, x, y)
        tx = txt.crop((0, 0, ww, h))
        if a < 1: tx = tx.copy(); tx.putalpha(tx.split()[3].point(lambda v: int(v * a)))
        paste(frame, tx, x, y)
    ELS.append(Custom(fn, t0, t1))

def chapter(num, title, icon, t0, t1, cy=1250):
    cw, ch = 940, 330
    card = rrect(cw, ch, 36, NAVY + (238,))
    d = ImageDraw.Draw(card)
    d.rounded_rectangle((0, 0, 16, ch - 1), 8, fill=GOLD)
    lab = MONT(40, 800); d.text((60, 46), f"PILLAR  {num}", font=lab, fill=GOLD)
    # number outline big
    d.text((cw - 50, 46), f"{num} / 03", font=MONT(34, 700), fill=(255, 255, 255, 150), anchor="ra")
    tf = ANTON(118 if len(title) <= 15 else 100)
    d.text((58, 110), title, font=tf, fill=WHITE)
    card, pad = soft_shadow(card)
    ELS.append(El(card, W / 2, cy, t0, t1, style="left", dur=0.45, out=0.25))
    ic = icon(190); ic, _ = soft_shadow(ic, blur=16)
    ELS.append(El(ic, W / 2, cy - ch / 2 - 95, t0 + 0.25, t1, style="pop", dur=0.35))

# ---------- tracker (top) ----------
TRACK = []  # (t0,t1,active_index)
def draw_tracker(frame, t):
    for t0, t1, k in TRACK:
        if t0 <= t <= t1:
            a = clamp(min((t - t0) / 0.3, (t1 - t) / 0.3))
            labels = ["HEALTH", "TERM", "INVEST"]
            f = MONT(30, 800)
            ws = [int(f.getlength(l)) + 64 for l in labels]; gap = 16
            tot = sum(ws) + gap * 2; x = W / 2 - tot / 2; y = 70
            for i, (l, w) in enumerate(zip(labels, ws)):
                on = i == k; done = i < k
                fill = GOLD + (int(245 * a),) if on else ((255, 255, 255, int(70 * a)) if not done else (64, 214, 170, int(200 * a)))
                pill = rrect(w, 62, 31, fill)
                ImageDraw.Draw(pill).text((32, 13), l, font=f, fill=(NAVY + (int(255 * a),)) if (on or done) else (255, 255, 255, int(235 * a)))
                paste(frame, pill, int(x), y); x += w + gap
            return

# ---------- build the edit ----------
P = prog
# 1 HOOK
headline_words([("₹", GOLD), ("LAKHS", WHITE), ("SAVED?", WHITE)], 150, 1230, P(0.6), P(4.0))
marker_sub("Your savings look safe...", 50, 1380, P(1.4), P(4.0))
headline_words([("ONE", WHITE), ("BIG", WHITE), ("ILLNESS", RED)], 140, 1170, P(4.1), P(7.95))
headline_words([("OR", WHITE), ("ONE", WHITE), ("LOSS", RED)], 140, 1320, P(4.9), P(7.95))
marker_sub("What happens to your family?", 48, 1460, P(5.8), P(7.95), bg=WHITE)
# 2 THREE PILLARS
def pillars_fn(frame, dt, rem):
    a = clamp(min(dt / 0.3, rem / 0.25))
    base_y = 1720; cols = [(W / 2 - 280, icon_health), (W / 2, icon_shield), (W / 2 + 280, icon_growth)]
    for i, (cx, ic) in enumerate(cols):
        p = ease_back((dt - 0.25 - i * 0.18) / 0.5)
        if p <= 0: continue
        hgt = int(250 * min(p, 1.08)); w = 150
        col = Image.new("RGBA", (w + 40, hgt + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(col)
        d.rounded_rectangle((20, 20, w + 20, hgt + 20), 12, fill=(255, 255, 255, int(235 * a)))
        for k in range(3):
            xx = 20 + 30 + k * 40; d.rectangle((xx, 50, xx + 10, max(50, hgt)), fill=(210, 216, 228, int(255 * a)))
        d.rounded_rectangle((0, 20, w + 40, 52), 8, fill=GOLD + (int(255 * a),))
        paste(frame, col, int(cx - col.width / 2), base_y - hgt - 20)
        icn = ICONS_SMALL[i].copy()
        if a < 1: icn.putalpha(icn.split()[3].point(lambda v: int(v * a)))
        paste(frame, icn, int(cx - icn.width / 2), base_y - hgt - 20 - icn.height - 6)
    # plinth
    pl = rrect(860, 34, 10, GOLD + (int(255 * a),)); paste(frame, pl, int(W / 2 - 430), base_y - 4)
ICONS_SMALL = [icon_health(110), icon_shield(110), icon_growth(110)]
headline_words([("3", GOLD), ("PILLARS", WHITE)], 160, 1075, P(8.75), P(13.45), stagger=0.1)
marker_sub("OF FINANCIAL SAFETY", 52, 1200, P(9.2), P(13.45))
ELS.append(Custom(pillars_fn, P(9.0), P(13.45)))
# 3 HEALTH
chapter("01", "HEALTH INSURANCE", icon_health, P(13.55), P(17.6))
TRACK.append((P(13.55), P(29.2), 0))
headline_words([("HOSPITAL", WHITE), ("BILLS", RED)], 145, 1200, P(17.7), P(22.7))
marker_sub("can wipe out YEARS of savings", 48, 1345, P(18.3), P(22.7), bg=WHITE)
headline_words([("DON'T", WHITE), ("BREAK", GOLD)], 140, 1150, P(22.85), P(28.6))
headline_words([("YOUR", WHITE), ("INVESTMENTS", GOLD)], 140, 1300, P(23.2), P(28.6))
marker_sub("Health cover pays the hospital bill", 46, 1445, P(24.9), P(28.6))
# 4 TERM
chapter("02", "TERM INSURANCE", icon_shield, P(29.3), P(32.9))
TRACK.append((P(29.3), P(42.5), 1))
headline_words([("INCOME", WHITE), ("STOPS?", RED)], 150, 1200, P(33.0), P(35.45))
marker_sub("If the earning member is gone", 46, 1345, P(33.3), P(35.45), bg=WHITE)
headline_words([("RIGHT", WHITE), ("COVER", GOLD), ("=", WHITE)], 140, 1150, P(35.6), P(41.6))
headline_words([("FAMILY", WHITE), ("SECURED", TEAL)], 140, 1300, P(36.0), P(41.6))
marker_sub("Your family's financial safety stays intact", 42, 1440, P(37.2), P(41.6))
# 5 LONG TERM
chapter("03", "LONG-TERM INVESTING", icon_growth, P(42.65), P(45.6))
TRACK.append((P(42.65), P(60.1), 2))
marker_sub("MUTUAL FUNDS", 52, 1520, P(43.2), P(45.6), bg=TEAL)
headline_words([("INVEST", WHITE), ("A", WHITE), ("PART", GOLD)], 140, 1170, P(45.7), P(50.45))
headline_words([("OF", WHITE), ("EVERY", WHITE), ("INCOME", GOLD)], 140, 1320, P(46.0), P(50.45))
marker_sub("Start today - even a small amount", 46, 1460, P(47.0), P(50.45), bg=WHITE)

def sip_fn(frame, dt, rem):
    a = clamp(min(dt / 0.3, rem / 0.25))
    pw, ph = 900, 560; x0 = W / 2 - pw / 2; y0 = 1010
    panel = rrect(pw, ph, 34, NAVY + (int(225 * a),)); d = ImageDraw.Draw(panel)
    f = MONT(40, 800); d.text((44, 34), "SIP IN MUTUAL FUNDS", font=f, fill=GOLD + (int(255 * a),))
    n = 10; bw = 56; gap = 22; base = ph - 70; left = 60
    for i in range(n):
        p = ease_out((dt - 0.3 - i * 0.22) / 0.6)
        if p <= 0: continue
        hh = (40 + 330 * ((1.32 ** i - 1) / (1.32 ** (n - 1) - 1))) * p
        x = left + i * (bw + gap)
        col = tuple(int(TEAL[c] + (GOLD[c] - TEAL[c]) * i / (n - 1)) for c in range(3))
        d.rounded_rectangle((x, base - hh, x + bw, base), 10, fill=col + (int(255 * a),))
    d.line([(left - 10, base + 6), (pw - 40, base + 6)], fill=(255, 255, 255, int(120 * a)), width=3)
    fs = MONT(28, 600); d.text((left, base + 18), "YEAR 1", font=fs, fill=(255, 255, 255, int(170 * a)))
    d.text((pw - 210, base + 18), "RETIREMENT", font=fs, fill=(255, 255, 255, int(170 * a)))
    if dt > 2.8:
        q = ease_back((dt - 2.8) / 0.4)
        tag = rrect(440, 70, 35, GOLD + (int(255 * a),)); ImageDraw.Draw(tag).text((34, 14), "RETIREMENT CORPUS", font=MONT(30, 800), fill=NAVY)
        tag = tag.resize((max(1, int(440 * q)), max(1, int(70 * q))))
        panel.alpha_composite(tag, (int(pw - 60 - tag.width), int(110)))
    paste(frame, panel, int(x0), y0)
ELS.append(Custom(sip_fn, P(51.0), P(60.1)))
headline_words([("SIP", GOLD), ("=", WHITE), ("EASY", WHITE), ("RETIREMENT", WHITE)], 100, 1660, P(55.3), P(60.1), stagger=0.06)

# 6 RECAP checklist
RECAP = [(P(60.25), icon_health, "HEALTH INSURANCE", "protects your investments"),
         (P(63.55), icon_shield, "TERM INSURANCE", "protects your family"),
         (P(66.2), icon_growth, "LONG-TERM INVESTING", "secures your future")]
def recap_fn(frame, dt, rem):
    t = P(60.25) + dt
    a = clamp(min(dt / 0.3, rem / 0.25))
    pw, rh = 940, 150; y0 = 1040
    for i, (ts, ic, t1, t2) in enumerate(RECAP):
        p = ease_out((t - ts) / 0.4)
        if p <= 0: continue
        row = rrect(pw, rh - 18, 28, NAVY + (int(232 * a),)); d = ImageDraw.Draw(row)
        icn = ic(92); row.alpha_composite(icn, (22, 20))
        d.text((140, 16), t1, font=ANTON(56), fill=WHITE + (int(255 * a),))
        d.text((142, 84), t2, font=MONT(30, 600), fill=(200, 210, 230, int(255 * a)))
        cp = ease_back((t - ts - 0.35) / 0.35)
        if cp > 0:
            ck = icon_check(76); s = max(1, int(76 * cp)); ck = ck.resize((s, s))
            row.alpha_composite(ck, (int(pw - 60 - s / 2), int((rh - 18) / 2 - s / 2)))
        paste(frame, row, int(W / 2 - pw / 2 - (1 - p) * 300), int(y0 + i * rh))
ELS.append(Custom(recap_fn, P(60.25), P(69.15)))
headline_words([("3", GOLD), ("STRONG", WHITE), ("PILLARS", WHITE)], 122, 1180, P(69.25), PROG_LEN)
headline_words([("=", GOLD), ("STRONG", WHITE), ("FUTURE", GOLD)], 122, 1315, P(69.9), PROG_LEN)

# ---------- camera ----------
CHAPTER_TIMES = [P(8.75), P(13.55), P(29.3), P(42.65), P(60.25), P(69.25)]
def seg_index(t):
    k = 0
    for i, s in enumerate(SEG_STARTS):
        if t >= s: k = i
    return k
def zoom_at(t):
    k = seg_index(t); base = 1.0 if k % 2 == 0 else 1.13
    if t >= P(67.2): return 1.2 * (1 + 0.03 * clamp((t - P(67.2)) / 5))
    seg_end = SEG_STARTS[k + 1] if k + 1 < len(SEG_STARTS) else PROG_LEN
    prog_ = (t - SEG_STARTS[k]) / max(0.1, seg_end - SEG_STARTS[k])
    z = base * (1 + 0.04 * prog_)
    for ct in CHAPTER_TIMES:
        if 0 <= t - ct < 0.5: z *= 1 + 0.07 * (1 - ease_out((t - ct) / 0.5))
    return z
def camera(img, z):
    if z <= 1.001: return img
    cw, chh = W / z, H / z; fx, fy = 540, 640
    x0 = clamp(fx - cw / 2, 0, W - cw); y0 = clamp(fy - chh * 0.33, 0, H - chh)
    return img.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + cw, y0 + chh))

# bottom gradient for legibility
grad = np.zeros((H, W, 4), np.uint8); ys = np.arange(H)
al = np.clip((ys - 900) / 700, 0, 1) ** 1.3 * 200
grad[..., :3] = (6, 14, 30); grad[..., 3] = al[:, None].astype(np.uint8)
topg = np.clip((260 - ys) / 260, 0, 1) * 120
grad[..., 3] = np.maximum(grad[..., 3], topg[:, None].astype(np.uint8))
GRAD = Image.fromarray(grad, "RGBA")

# flash on chapter
def flash(frame, t):
    for ct in CHAPTER_TIMES[1:4]:
        d = t - ct
        if 0 <= d < 0.12:
            a = int(110 * (1 - d / 0.12)); frame.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, a)))

# ---------- end card ----------
END_BG = None
def end_card(t_end, last):
    global END_BG
    if END_BG is None:
        bg = last.convert("RGB").filter(ImageFilter.GaussianBlur(28)).convert("RGBA")
        bg.alpha_composite(Image.new("RGBA", (W, H), NAVY + (195,)))
        END_BG = bg
    fr = END_BG.copy()
    for e in END_ELS: e.draw(fr, t_end)
    return fr
END_ELS = []
def build_end():
    t0 = 0.0; T = END_LEN
    END_ELS.append(El(icon_shield(170), W / 2, 470, 0.05, T, "pop"))
    f = GUJ(60, 700)
    for i, line in enumerate(["તમારા અને તમારા પરિવારના", "સુરક્ષિત ભવિષ્ય માટે", "નાણાકીય આયોજન કરાવવા"]):
        END_ELS.append(El(text_img([(line, WHITE)], f, pad=20), W / 2, 660 + i * 96, 0.2 + i * 0.12, T, "up"))
    END_ELS.append(El(text_img([("આજે જ સંપર્ક કરો", GOLD)], GUJ(78, 800), pad=20), W / 2, 970, 0.6, T, "pop"))
    ph = rrect(800, 170, 85, GOLD); d = ImageDraw.Draw(ph)
    d.text((400, 85), "96620 89386", font=ANTON(108), fill=NAVY, anchor="mm")
    ph, _ = soft_shadow(ph)
    END_ELS.append(El(ph, W / 2, 1170, 0.85, T, "pop", dur=0.4))
    END_ELS.append(El(text_img([("CALL NOW  •  FINANCIAL PLANNING", WHITE)], MONT(38, 800), pad=16), W / 2, 1330, 1.1, T, "up"))
    END_ELS.append(El(text_img([("Health Insurance  •  Term Insurance  •  Mutual Funds", (200, 210, 230))], MONT(30, 600), pad=12, shadow=False), W / 2, 1405, 1.25, T, "up"))
    disc = "Mutual fund investments are subject to market risks,"
    disc2 = "read all scheme related documents carefully."
    END_ELS.append(El(text_img([(disc, (170, 180, 200))], MONT(24, 500), pad=6, shadow=False), W / 2, 1560, 1.4, T, "fade"))
    END_ELS.append(El(text_img([(disc2, (170, 180, 200))], MONT(24, 500), pad=6, shadow=False), W / 2, 1594, 1.4, T, "fade"))
build_end()

# small disclaimer during investing section
DISC = text_img([("Mutual fund investments are subject to market risks. Read all scheme related documents carefully.", (220, 225, 235))], MONT(20, 500), pad=6, shadow=True)
def draw_disc(frame, t):
    if P(42.65) <= t <= P(60.1): paste(frame, DISC, int(W / 2 - DISC.width / 2), 1790)

def compose(base_img, t):
    fr = camera(base_img, zoom_at(t)).convert("RGBA")
    fr.alpha_composite(GRAD)
    for e in ELS: e.draw(fr, t)
    draw_tracker(fr, t); draw_disc(fr, t); flash(fr, t)
    return fr

if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "stills":
        times = [float(x) for x in sys.argv[2:]]
        out = []
        for t in times:
            if t < PROG_LEN:
                b = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", ROOT + "analysis/base.mp4", "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
                img = Image.frombytes("RGB", (W, H), b); fr = compose(img, t)
            else:
                b = subprocess.run(["ffmpeg", "-v", "error", "-sseof", "-0.1", "-i", ROOT + "analysis/base.mp4", "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
                fr = end_card(t - PROG_LEN, Image.frombytes("RGB", (W, H), b))
            out.append(fr.convert("RGB"))
        cols = 6; rows = math.ceil(len(out) / cols); tw, th = 270, 480
        sheet = Image.new("RGB", (cols * tw, rows * (th + 30)), (30, 30, 30)); d = ImageDraw.Draw(sheet)
        for i, im in enumerate(out):
            x, y = (i % cols) * tw, (i // cols) * (th + 30)
            sheet.paste(im.resize((tw, th)), (x, y + 30)); d.text((x + 6, y + 6), f"{times[i]:.2f}", fill=WHITE, font=MONT(20, 700))
            im.save(ROOT + f"qa/s_{times[i]:.2f}.jpg", quality=88)
        sheet.save(ROOT + "qa/sheet.jpg", quality=88)
        print("ok")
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
            if n % 300 == 0: print(n, flush=True)
        for k in range(int(END_LEN * FPS)):
            enc.stdin.write(end_card(k / FPS, last).convert("RGB").tobytes())
        enc.stdin.close(); enc.wait(); print("frames", n, "prog", PROG_LEN)

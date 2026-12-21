# Frame renderer: base talking-head video + kinetic graphics -> 1080x1920 reel
import json, subprocess, sys, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = "/home/user/retirement/reel2/"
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
END_LEN = 3.6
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


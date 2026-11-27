"""FTS — UAE 55th National Day (Eid Al Etihad) animated post. 1080x1920, 15 s.
Run from tools/reels:  python3 nationalday.py [frames]
"""
import os, sys, math
from PIL import Image, ImageDraw, ImageFont
from common import W, H, FPS, NAVY, GOLD, REPO, clamp, ease, prog, mix, Encoder, music, mux

UAE_RED, UAE_GREEN, UAE_BLACK, WHITE = (239, 51, 64), (0, 132, 61), (20, 20, 20), (255, 255, 255)
BG1, BG2 = (250, 249, 246), (236, 233, 226)
INK = (40, 44, 54)
GREY = (110, 116, 128)
FONTS = REPO + '/assets/fonts/'
_fc = {}
def P(size, w='Medium'):
    k = (size, w)
    if k not in _fc:
        _fc[k] = ImageFont.truetype(FONTS + f'Poppins-{w}.ttf', size)
    return _fc[k]
def AR(size):
    k = (size, 'ar')
    if k not in _fc:
        _fc[k] = ImageFont.truetype(FONTS + 'Cairo-Bold-Arabic.ttf', size, layout_engine=ImageFont.Layout.RAQM)
    return _fc[k]

LOGO = Image.open(REPO + '/assets/logo/fts-logo-color.png').convert('RGBA')
DUR, END = 15.0, 11.5

_bg = None
def background():
    global _bg
    if _bg is None:
        im = Image.new('RGB', (W, H), BG1)
        d = ImageDraw.Draw(im)
        for y in range(H):
            d.line([(0, y), (W, y)], fill=mix(BG1, BG2, (y / H) ** 1.5))
        _bg = im
    return _bg.copy()

def bl(c, a):
    return mix(BG1, c, a)

def bgcol(y):
    return mix(BG1, BG2, (clamp(y / H)) ** 1.5)

def ctext(d, y, s, font, col, a, ar=False):
    if a <= 0.01:
        return
    kw = {'direction': 'rtl'} if ar else {}
    tw = d.textlength(s, font=font, **kw)
    d.text(((W - tw) / 2, y), s, font=font, fill=mix(bgcol(y + 40), col, a), **kw)

def flag(d, t, a, x0=140, y0=330, fw=800, fh=440):
    """waving UAE flag drawn in vertical slices"""
    if a <= 0:
        return
    reveal = prog(t, 0.2, 1.2)
    cols = int(fw * reveal)
    pole = (x0 - 22, y0 - 30, x0 - 8, y0 + fh + 260)
    d.rectangle(pole, fill=bl((150, 150, 150), a))
    step = 6
    for cx in range(0, cols, step):
        k = cx / fw
        amp = 22 * k
        off = amp * math.sin(2 * math.pi * (k * 1.4 - t * 0.9))
        shade = 1 - 0.10 * (0.5 + 0.5 * math.cos(2 * math.pi * (k * 1.4 - t * 0.9))) * k
        x = x0 + cx
        top, bot = y0 + off, y0 + fh + off
        if k < 0.25:
            segs = [(top, bot, UAE_RED)]
        else:
            h3 = fh / 3
            segs = [(top, top + h3, UAE_GREEN), (top + h3, top + 2 * h3, WHITE), (top + 2 * h3, bot, UAE_BLACK)]
        for s0, s1, c in segs:
            cc = mix((0, 0, 0), c, shade) if c != WHITE else mix((200, 200, 200), c, shade)
            d.rectangle([x, s0, x + step, s1], fill=bl(cc, a))

def floor_panel(d, t, a, cx=540, cy=1020):
    """lift floor indicator counting 1 -> 55"""
    if a <= 0:
        return
    w, h = 420, 230
    d.rounded_rectangle([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], radius=26, fill=bl((28, 32, 40), a), outline=bl(GOLD, a), width=5)
    k = ease(clamp((t - 2.0) / 3.2))
    n = max(1, int(round(1 + 54 * k)))
    arrow_on = t < 5.3 and (int(t * 4) % 2 == 0)
    ax, ay = cx - 130, cy
    if t < 5.3:
        d.polygon([(ax, ay - 50), (ax - 38, ay + 10), (ax + 38, ay + 10)], fill=bl(UAE_GREEN if arrow_on else (60, 70, 60), a))
        d.rectangle([ax - 14, ay + 10, ax + 14, ay + 55], fill=bl(UAE_GREEN if arrow_on else (60, 70, 60), a))
    num_col = GOLD if t >= 5.2 else (255, 214, 120)
    f = P(150, 'Medium')
    s = str(n)
    tw = d.textlength(s, font=f)
    nx = cx + 40 - tw / 2 if t < 5.3 else cx - tw / 2
    d.text((nx, cy - 108), s, font=f, fill=bl(num_col, a))

def logo_corner(img, a):
    lg = LOGO.copy(); lg.thumbnail((330, 60))
    if a < 1:
        lg.putalpha(lg.split()[3].point(lambda v: int(v * a)))
    img.paste(lg, (W - lg.width - 60, 80), lg)

def end_card(img, d, tl):
    a = prog(tl, 0, 0.6)
    lg = LOGO.copy(); lg.thumbnail((800, 160))
    lg.putalpha(lg.split()[3].point(lambda v: int(v * a)))
    img.paste(lg, ((W - lg.width) // 2, int(560 - 30 * (1 - a))), lg)
    a2 = prog(tl, 0.3, 0.6)
    # flag stripe divider
    yy = 800
    d.rectangle([340, yy, 400, yy + 60], fill=bl(UAE_RED, a2))
    for i, c in enumerate([UAE_GREEN, (225, 225, 225), UAE_BLACK]):
        d.rectangle([400, yy + i * 20, 740, yy + i * 20 + 20], fill=bl(c, a2))
    ctext(d, 900, 'Happy Eid Al Etihad', P(56), INK, a2)
    ctext(d, 980, 'عيد اتحاد سعيد', AR(64), INK, a2, ar=True)
    a4 = prog(tl, 0.9, 0.5)
    ctext(d, 1150, 'WhatsApp +971 50 528 4597', P(52), NAVY, a4)
    ctext(d, 1235, 'www.ftselevators.com', P(44, 'Regular'), GOLD, a4)
    ctext(d, 1330, 'Dubai · Sharjah · Ajman · all UAE', P(36, 'Light'), GREY, a4)

def draw(img, t):
    d = ImageDraw.Draw(img)
    if t >= END:
        end_card(img, d, t - END)
        return
    m = 1 - prog(t, END - 0.5, 0.5)
    logo_corner(img, m)
    flag(d, t, m)
    floor_panel(d, t, prog(t, 1.6, 0.5) * m)
    a1 = prog(t, 5.4, 0.6) * m
    ctext(d, 1200 - 25 * (1 - a1), 'Happy 55th', P(84), INK, a1)
    ctext(d, 1300 - 25 * (1 - a1), 'Eid Al Etihad', P(84), UAE_GREEN, a1)
    a2 = prog(t, 6.3, 0.6) * m
    ctext(d, 1420, 'عيد اتحاد سعيد', AR(78), INK, a2, ar=True)
    a3 = prog(t, 7.6, 0.6) * m
    ctext(d, 1590, 'Proud to keep the UAE moving', P(46, 'Regular'), INK, a3)
    ctext(d, 1660, '2 December 1971 – 2026', P(40, 'Light'), GREY, a3)

def render(path):
    enc = Encoder(path)
    for n in range(int(DUR * FPS)):
        t = n / FPS
        img = background()
        draw(img, t)
        if t < 0.3 or t > DUR - 0.4:
            k = clamp(t / 0.3) if t < 0.3 else clamp((DUR - t) / 0.4)
            img = Image.blend(Image.new('RGB', (W, H), BG1), img, k)
        enc.add(img)
    enc.close()

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'frames':
        for tt in [1.0, 3.5, 6.0, 9.5, 13.5]:
            img = background(); draw(img, tt); img.save(f'/tmp/nd_{tt}.png')
    else:
        tmp = '/tmp/fts-reels'; os.makedirs(tmp, exist_ok=True)
        render(f'{tmp}/nd_v.mp4')
        music(f'{tmp}/nd.wav', DUR, seed=1)
        mux(f'{tmp}/nd_v.mp4', f'{tmp}/nd.wav', os.path.join(REPO, 'reels', 'FTS-uae-national-day-55.mp4'))
        print('done')

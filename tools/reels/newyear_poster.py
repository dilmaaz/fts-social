"""FTS New Year 2027 posters: portrait (IG/FB/TikTok) and Google (1200x900)."""
import os, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FONTS = os.path.join(ROOT, 'assets', 'fonts')
LOGO = os.path.join(ROOT, 'assets', 'logo', 'fts-logo-reverse.png')
OUT = os.path.join(ROOT, 'posters', 'new-year-2027')
os.makedirs(OUT, exist_ok=True)

NAVY = (16, 31, 62); NAVY2 = (24, 44, 84)
GOLD = (201, 162, 74); GOLD_L = (232, 205, 140)
BLUE = (0, 142, 188); WHITE = (255, 255, 255); GREY = (170, 182, 205)


def font(name, size):
    path = os.path.join(FONTS, name)
    if 'Cairo' in name:
        return ImageFont.truetype(path, size, layout_engine=ImageFont.Layout.RAQM)
    return ImageFont.truetype(path, size)


def centred(d, y, text, f, fill, W, direction=None):
    kw = {'direction': direction} if direction else {}
    w = d.textlength(text, font=f, **kw)
    d.text(((W - w) / 2, y), text, font=f, fill=fill, **kw)


def background(W, H, seed=7):
    img = Image.new('RGB', (W, H), NAVY)
    d = ImageDraw.Draw(img)
    for y in range(H):  # vertical gradient
        t = y / H
        c = tuple(int(NAVY2[i] * (1 - t) + NAVY[i] * t) for i in range(3))
        d.line([(0, y), (W, y)], fill=c)
    # soft gold sparkles (bokeh)
    glow = Image.new('RGB', (W, H), (0, 0, 0))
    g = ImageDraw.Draw(glow)
    rnd = random.Random(seed)
    for _ in range(70):
        x, y = rnd.randint(0, W), rnd.randint(0, int(H * 0.62))
        r = rnd.choice([2, 3, 4, 6, 9])
        a = rnd.uniform(0.25, 0.9)
        col = tuple(int(c * a) for c in (GOLD if rnd.random() < .75 else BLUE))
        g.ellipse([x - r, y - r, x + r, y + r], fill=col)
    glow = glow.filter(ImageFilter.GaussianBlur(2.2))
    img = Image.composite(img, img, Image.new('L', (W, H), 255))
    img = Image.fromarray(__import__('numpy').clip(
        __import__('numpy').asarray(img, dtype='int16') + __import__('numpy').asarray(glow, dtype='int16'), 0, 255
    ).astype('uint8'))
    return img


def stripes(d, W, y, h):
    # thin brand stripe band (gold / blue) as a divider
    seg = W // 2
    d.rectangle([W / 2 - 160, y, W / 2 - 4, y + h], fill=GOLD)
    d.rectangle([W / 2 + 4, y, W / 2 + 160, y + h], fill=BLUE)


def make(W, H, name, scale):
    s = scale
    img = background(W, H)
    d = ImageDraw.Draw(img)

    logo = Image.open(LOGO).convert('RGBA')
    lw = int(330 * s)
    logo = logo.resize((lw, int(logo.height * lw / logo.width)), Image.LANCZOS)
    img.paste(logo, ((W - lw) // 2, int(70 * s)), logo)

    y = int(70 * s) + logo.height + int(55 * s)
    centred(d, y, 'HAPPY NEW YEAR', font('Poppins-Medium.ttf', int(62 * s)), WHITE, W)
    y += int(95 * s)
    big = font('Poppins-Medium.ttf', int(250 * s))
    # gold year with soft shadow
    yr = '2027'
    w = d.textlength(yr, font=big)
    sh = Image.new('L', (W, H), 0)
    ImageDraw.Draw(sh).text(((W - w) / 2, y + 8 * s), yr, font=big, fill=160)
    sh = sh.filter(ImageFilter.GaussianBlur(14 * s))
    img.paste(Image.new('RGB', (W, H), (5, 10, 25)), (0, 0), sh)
    d = ImageDraw.Draw(img)
    d.text(((W - w) / 2, y), yr, font=big, fill=GOLD)
    y += int(300 * s)

    centred(d, y, 'سنة جديدة سعيدة', font('Cairo-Bold-Arabic.ttf', int(64 * s)), GOLD_L, W, direction='rtl')
    y += int(120 * s)
    stripes(d, W, y, max(4, int(6 * s)))
    y += int(50 * s)

    body = font('Poppins-Light.ttf', int(38 * s))
    for line in ['Thank you to every customer who trusted', 'FTS in 2026. We look forward to keeping', 'your buildings moving in 2027.']:
        centred(d, y, line, body, WHITE, W)
        y += int(54 * s)

    # footer
    fy = H - int(120 * s)
    centred(d, fy, '+971 50 528 4597   |   www.ftselevators.com', font('Poppins-Regular.ttf', int(34 * s)), GOLD, W)
    centred(d, fy + int(50 * s), 'FTS ELEVATOR AND ESCALATORS  ·  Dubai · Sharjah · Ajman', font('Poppins-Light.ttf', int(26 * s)), GREY, W)

    path = os.path.join(OUT, name)
    img.save(path, quality=94)
    return path


if __name__ == '__main__':
    print(make(1080, 1350, 'FTS-New-Year-2027-portrait-1080x1350.jpg', 1.0))
    print(make(1200, 900, 'FTS-New-Year-2027-google-1200x900.jpg', 0.66))

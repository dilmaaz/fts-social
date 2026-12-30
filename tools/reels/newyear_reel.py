"""FTS New Year 2027 animated reel (1080x1920, 15 s) with original music."""
import os, subprocess, random, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from newyear_poster import font, LOGO, NAVY, NAVY2, GOLD, GOLD_L, BLUE, WHITE, GREY, ROOT
import newyear_music

W, H, FPS, DUR = 1080, 1920, 30, 15.0
OUT = os.path.join(ROOT, 'reels')
TMP = '/tmp/ny_reel'; os.makedirs(TMP, exist_ok=True)


def layer():
    return Image.new('RGBA', (W, H), (0, 0, 0, 0))


def text_layer(y, text, f, fill, direction=None, shadow=False):
    L = layer(); d = ImageDraw.Draw(L)
    kw = {'direction': direction} if direction else {}
    w = d.textlength(text, font=f, **kw)
    x = (W - w) / 2
    if shadow:
        S = layer(); ImageDraw.Draw(S).text((x, y + 10), text, font=f, fill=(3, 8, 20, 200), **kw)
        L = Image.alpha_composite(L, S.filter(ImageFilter.GaussianBlur(16)))
        d = ImageDraw.Draw(L)
    d.text((x, y), text, font=f, fill=fill, **kw)
    return L


def build():
    bg = Image.new('RGB', (W, H))
    d = ImageDraw.Draw(bg)
    for y in range(H):
        t = y / H
        d.line([(0, y), (W, y)], fill=tuple(int(NAVY2[i] * (1 - t) + NAVY[i] * t) for i in range(3)))
    bg = bg.convert('RGBA')

    els = []  # (layer, t_in, kind)
    off = 250
    logo = Image.open(LOGO).convert('RGBA'); lw = 360
    logo = logo.resize((lw, int(logo.height * lw / logo.width)), Image.LANCZOS)
    L = layer(); L.paste(logo, ((W - lw) // 2, 80 + off), logo); els.append((L, 0.3, 'fade'))
    y = 80 + off + logo.height + 60
    els.append((text_layer(y, 'HAPPY NEW YEAR', font('Poppins-Medium.ttf', 66), WHITE), 1.0, 'rise')); y += 100
    els.append((text_layer(y, '2027', font('Poppins-Medium.ttf', 270), GOLD, shadow=True), 1.7, 'zoom')); y += 325
    els.append((text_layer(y, 'سنة جديدة سعيدة', font('Cairo-Bold-Arabic.ttf', 68), GOLD_L, direction='rtl'), 2.7, 'rise')); y += 130
    S = layer(); sd = ImageDraw.Draw(S)
    sd.rectangle([W / 2 - 170, y, W / 2 - 4, y + 7], fill=GOLD); sd.rectangle([W / 2 + 4, y, W / 2 + 170, y + 7], fill=BLUE)
    els.append((S, 3.3, 'fade')); y += 60
    body = font('Poppins-Light.ttf', 40)
    for i, line in enumerate(['Thank you to every customer who trusted', 'FTS in 2026. We look forward to keeping', 'your buildings moving in 2027.']):
        els.append((text_layer(y, line, body, WHITE), 3.7 + i * 0.25, 'rise')); y += 58
    fy = H - 190
    els.append((text_layer(fy, '+971 50 528 4597   |   www.ftselevators.com', font('Poppins-Regular.ttf', 36), GOLD), 5.0, 'fade'))
    els.append((text_layer(fy + 56, 'FTS ELEVATOR AND ESCALATORS  ·  Dubai · Sharjah · Ajman', font('Poppins-Light.ttf', 28), GREY), 5.2, 'fade'))
    return bg, els


def sparkles(n=90, seed=11):
    r = random.Random(seed)
    return [dict(x=r.uniform(0, W), y=r.uniform(0, H), r=r.choice([2, 3, 3, 4, 6, 8]), ph=r.uniform(0, 6.28),
                 sp=r.uniform(0.6, 1.8), vy=r.uniform(8, 28), col=GOLD if r.random() < .75 else BLUE) for _ in range(n)]


def ease(x):
    x = max(0.0, min(1.0, x)); return 1 - (1 - x) ** 3


def frame(t, bg, els, sp):
    img = bg.copy()
    G = Image.new('RGB', (W, H), (0, 0, 0)); g = ImageDraw.Draw(G)
    for s in sp:
        a = (0.55 + 0.45 * math.sin(s['ph'] + t * s['sp'] * 2)) * ease(t / 1.0)
        y = (s['y'] - s['vy'] * t) % H
        c = tuple(int(v * a) for v in s['col']); rr = s['r']
        g.ellipse([s['x'] - rr, y - rr, s['x'] + rr, y + rr], fill=c)
    G = G.filter(ImageFilter.GaussianBlur(2.2))
    img = Image.fromarray(np.clip(np.asarray(img.convert('RGB'), 'int16') + np.asarray(G, 'int16'), 0, 255).astype('uint8')).convert('RGBA')
    for L, t0, kind in els:
        k = ease((t - t0) / 0.7)
        if k <= 0: continue
        if kind == 'rise':
            Lk = Image.new('RGBA', (W, H), (0, 0, 0, 0)); Lk.paste(L, (0, int((1 - k) * 30)))
        elif kind == 'zoom':
            sc = 0.85 + 0.15 * k
            Lk = L.resize((int(W * sc), int(H * sc)), Image.BICUBIC)
            C = Image.new('RGBA', (W, H), (0, 0, 0, 0))
            # keep the year centred on its own position
            cy = 1000; C.paste(Lk, (int((W - Lk.width) / 2), int(cy - cy * sc)))
            Lk = C
        else:
            Lk = L
        if k < 1:
            a = np.asarray(Lk).copy(); a[..., 3] = (a[..., 3] * k).astype('uint8'); Lk = Image.fromarray(a)
        img = Image.alpha_composite(img, Lk)
    # gentle overall fade out at the end
    if t > DUR - 0.6:
        img = Image.blend(img, Image.new('RGBA', (W, H), NAVY + (255,)), (t - (DUR - 0.6)) / 0.6 * 0.6)
    return img.convert('RGB')


def main():
    bg, els = build(); sp = sparkles()
    for t in (2.0, 7.0):  # preview stills
        frame(t, bg, els, sp).save(f'{TMP}/still_{t}.jpg', quality=90)
    wav = f'{TMP}/music.wav'; newyear_music.make(wav, DUR)
    tmpv = f'{TMP}/video.tmp.mp4'
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                          '-i', '-', '-i', wav, '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p',
                          '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', tmpv], stdin=subprocess.PIPE)
    for i in range(int(DUR * FPS)):
        p.stdin.write(frame(i / FPS, bg, els, sp).tobytes())
    p.stdin.close(); assert p.wait() == 0
    out = os.path.join(OUT, 'FTS-New-Year-2027-reel.mp4'); os.replace(tmpv, out); print(out)


if __name__ == '__main__':
    import sys
    if 'stills' in sys.argv:
        bg, els = build(); sp = sparkles()
        for t in (2.0, 7.0): frame(t, bg, els, sp).save(f'{TMP}/still_{t}.jpg', quality=90)
    else:
        main()

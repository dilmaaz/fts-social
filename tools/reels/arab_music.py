"""Original festive Arabic-style instrumental (darbuka maqsum rhythm + plucked oud-like melody + soft strings pad).
Composed for FTS; not based on any existing song."""
import numpy as np, wave, sys
SR = 44100

def pluck(freq, dur, sr=SR):
    # Karplus-Strong plucked string (oud-like)
    n = int(sr * dur)
    period = max(2, int(sr / freq))
    buf = np.random.uniform(-1, 1, period)
    out = np.zeros(n)
    for i in range(n):
        out[i] = buf[i % period]
        buf[i % period] = 0.5 * (buf[i % period] + buf[(i + 1) % period]) * 0.996
    env = np.exp(-np.arange(n) / (sr * 0.9))
    return out * env

def drum(kind, sr=SR):
    n = int(sr * 0.35)
    t = np.arange(n) / sr
    if kind == 'D':   # doum (low)
        f = 95 * np.exp(-t * 6)
        return np.sin(2 * np.pi * np.cumsum(f) / sr) * np.exp(-t * 9) * 0.9
    else:             # tek (high, sharp)
        noise = np.random.uniform(-1, 1, n) * np.exp(-t * 60)
        tone = np.sin(2 * np.pi * 620 * t) * np.exp(-t * 35)
        return (noise * 0.5 + tone * 0.4) * 0.6

def make(path, dur, bpm=104):
    total = np.zeros(int(SR * dur) + SR)
    beat = 60 / bpm
    eighth = beat / 2
    # maqsum: D T - T D - T -  (8 eighths)
    pattern = ['D', 'T', None, 'T', 'D', None, 'T', None]
    t = 0.0; i = 0
    while t < dur:
        k = pattern[i % 8]
        if k:
            s = drum(k); a = int(t * SR)
            total[a:a + len(s)] += s * (0.55 if t > 0.5 else 0.3)
        t += eighth; i += 1
    # original melody in a Hijaz-flavoured scale on D (D Eb F# G A Bb C D)
    D4 = 293.66
    ratios = {0: 1, 1: 16/15, 2: 5/4, 3: 4/3, 4: 3/2, 5: 8/5, 6: 9/5, 7: 2, 8: 2*16/15, 9: 2*5/4}
    phrase = [(4,1),(5,.5),(4,.5),(3,1),(2,1), (3,.5),(4,.5),(5,1),(4,2),
              (7,1),(6,.5),(5,.5),(4,1),(3,1), (2,.5),(3,.5),(2,.5),(1,.5),(0,2),
              (0,.5),(2,.5),(3,.5),(4,.5),(5,1),(7,1), (6,.5),(7,.5),(8,.5),(7,.5),(5,1),(4,1),
              (3,.5),(4,.5),(5,.5),(4,.5),(3,1),(2,1), (1,.5),(2,.5),(1,.5),(0,.5),(0,2)]
    t = beat * 2
    while t < dur - 1:
        for deg, beats in phrase:
            if t >= dur - 1: break
            f = D4 * ratios[deg]
            note = pluck(f, min(beats * beat + 0.4, 2.0))
            a = int(t * SR)
            total[a:a + len(note)] += note * 0.35
            t += beats * beat
    # soft pad (D minor-ish drone + fifth)
    tt = np.arange(len(total)) / SR
    pad = (np.sin(2 * np.pi * 146.83 * tt) + 0.6 * np.sin(2 * np.pi * 220.0 * tt) + 0.3 * np.sin(2 * np.pi * 293.66 * tt)) * 0.06
    total += pad
    total = total[:int(SR * dur)]
    tt = np.arange(len(total)) / SR
    fade = np.clip(tt / 0.8, 0, 1) * np.clip((dur - tt) / 1.5, 0, 1)
    total *= fade
    total = total / (np.abs(total).max() + 1e-9) * 0.8
    with wave.open(path, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((total * 32767).astype('<i2').tobytes())

if __name__ == '__main__':
    make(sys.argv[1], float(sys.argv[2]))

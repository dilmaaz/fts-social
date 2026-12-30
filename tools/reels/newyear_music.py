"""Original festive New Year instrumental for FTS (bells, warm pad, soft kick, shaker).
Composed note by note here; not based on any existing song."""
import numpy as np, wave, sys
SR = 44100
rng = np.random.default_rng(2027)


def bell(freq, dur=2.2):
    n = int(SR * dur); t = np.arange(n) / SR
    partials = [(1, 1.0, 2.2), (2.0, 0.5, 3.0), (3.01, 0.25, 4.5), (4.2, 0.12, 6.0)]
    s = sum(a * np.sin(2 * np.pi * freq * r * t) * np.exp(-t * d) for r, a, d in partials)
    att = np.minimum(1, t / 0.004)
    return s * att * 0.35


def pad(freqs, dur):
    n = int(SR * dur); t = np.arange(n) / SR
    s = np.zeros(n)
    for f in freqs:
        for det in (-0.8, 0, 0.8):
            s += np.sin(2 * np.pi * (f + det) * t + rng.uniform(0, 6.28))
    env = np.minimum(1, t / 0.6) * np.minimum(1, (dur - t) / 0.6)
    return s / (len(freqs) * 3) * env * 0.22


def kick():
    n = int(SR * 0.3); t = np.arange(n) / SR
    f = 55 + 90 * np.exp(-t * 30)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 10) * 0.55


def shaker():
    n = int(SR * 0.06); t = np.arange(n) / SR
    s = rng.uniform(-1, 1, n) * np.exp(-t * 70)
    return np.convolve(s, [1, -0.9], 'same') * 0.08


def hz(note):
    names = {'C': -9, 'D': -7, 'E': -5, 'F': -4, 'G': -2, 'A': 0, 'B': 2}
    n, o = note[:-1], int(note[-1])
    semi = names[n[0]] + (1 if '#' in n else 0) + (o - 4) * 12
    return 440 * 2 ** (semi / 12)


def make(path, dur=15.0, bpm=112):
    beat = 60 / bpm
    out = np.zeros(int(SR * (dur + 3)))

    def add(sig, at, gain=1.0):
        a = int(at * SR); out[a:a + len(sig)] += sig[:len(out) - a] * gain

    # chord progression: C - G - Am - F (2 beats... 4 beats each)
    chords = [['C3', 'E3', 'G3', 'C4'], ['G2', 'D3', 'G3', 'B3'], ['A2', 'E3', 'A3', 'C4'], ['F2', 'C3', 'F3', 'A3']]
    bar = 4 * beat
    t = 0.0; i = 0
    while t < dur:
        add(pad([hz(n) for n in chords[i % 4]], bar + 0.4), t)
        t += bar; i += 1

    # bell melody (8 bars), original
    mel = ['E5', 'G5', 'C6', 'G5', 'D5', 'G5', 'B5', 'G5', 'C5', 'E5', 'A5', 'E5', 'F5', 'A5', 'C6', 'A5',
           'E5', 'G5', 'C6', 'D6', 'B5', 'G5', 'D5', 'G5', 'A5', 'C6', 'E6', 'C6', 'F5', 'A5', 'C6', 'C6']
    t = 0.0; k = 0
    while t < dur - 0.5:
        note = mel[k % len(mel)]
        add(bell(hz(note)), t, 0.55 if t > 0.3 else 0.3)
        t += beat; k += 1
    # sparkle arpeggio on off-beats from bar 3
    t = 2 * bar + beat / 2; k = 0
    arp = ['C6', 'E6', 'G6', 'E6']
    while t < dur - 0.5:
        add(bell(hz(arp[k % 4]), 1.2), t, 0.18); t += beat; k += 1
    # kick on every beat from bar 2, shaker on 8ths
    t = bar
    while t < dur - bar / 2:
        add(kick(), t, 0.8); add(shaker(), t + beat / 2); add(shaker(), t, 0.6); t += beat

    out = out[:int(SR * dur)]
    tt = np.arange(len(out)) / SR
    out *= np.minimum(1, tt / 0.5) * np.minimum(1, (dur - tt) / 1.8)
    out = np.tanh(out * 1.4) / np.tanh(1.4)
    out *= 0.85 / (np.max(np.abs(out)) + 1e-9)
    st = np.stack([out, np.roll(out, 220) * 0.96], 1)  # light stereo width
    with wave.open(path, 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((st * 32767).astype('<i2').tobytes())


if __name__ == '__main__':
    make(sys.argv[1] if len(sys.argv) > 1 else 'newyear.wav', float(sys.argv[2]) if len(sys.argv) > 2 else 15.0)

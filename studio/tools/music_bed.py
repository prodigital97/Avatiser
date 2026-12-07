"""Synthesise a soft, airy 100 bpm skincare music bed (F major) timed to a reel's cuts. Stdlib + numpy, no API.

  python3 studio/tools/music_bed.py OUT.wav DURATION_S   # edit the chords list to move the changes to your cuts
"""
import sys, wave
import numpy as np

SR = 48000
DUR = float(sys.argv[2]) if len(sys.argv) > 2 else 12.16
N = int(SR * DUR)
rng = np.random.default_rng(7)
t_all = np.arange(N) / SR


def hz(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def env(n, a, r):
    e = np.ones(n)
    na, nr = int(a * SR), int(r * SR)
    e[:na] = np.linspace(0, 1, na) ** 2
    if nr:
        e[-nr:] *= np.linspace(1, 0, nr) ** 1.5
    return e


def lowpass(x, fc):
    a = np.exp(-2 * np.pi * fc / SR)
    y = np.empty_like(x); acc = 0.0
    for i in range(len(x)):
        acc = (1 - a) * x[i] + a * acc
        y[i] = acc
    return y


def pad_voice(m, n):
    t = np.arange(n) / SR
    v = np.zeros(n)
    for det in (-0.07, 0.0, 0.07):
        f = hz(m + det)
        for h, g in ((1, 1.0), (2, 0.35), (3, 0.15), (4, 0.06)):
            v += g * np.sin(2 * np.pi * f * h * t + rng.uniform(0, 6))
    return v * (1 + 0.15 * np.sin(2 * np.pi * 0.3 * t))


def pluck(m, dur=0.9):
    n = int(dur * SR); f = hz(m)
    p = int(SR / f)
    buf = rng.uniform(-1, 1, p)
    out = np.empty(n)
    for i in range(n):
        out[i] = buf[i % p]
        buf[i % p] = 0.5 * (buf[i % p] + buf[(i + 1) % p]) * 0.996
    return out * env(n, 0.002, 0.3)


def bell(m, dur=2.5):
    n = int(dur * SR); t = np.arange(n) / SR; f = hz(m)
    x = np.sin(2 * np.pi * f * t) + 0.4 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 3) + 0.2 * np.sin(2 * np.pi * f * 5.4 * t) * np.exp(-t * 6)
    return x * np.exp(-t * 1.6) * env(n, 0.003, 0.2)


def add(buf, x, start, g):
    s = int(start * SR); e = min(len(buf), s + len(x))
    if e > s:
        buf[s:e] += g * x[: e - s]


# cuts in the edited reel: 0, 3.04, 5.92, 8.96(ish), end
chords = [  # (start, end, root, pad notes)
    (0.0, 3.04, 41, [53, 57, 60, 64]),     # Fmaj7
    (3.04, 5.92, 45, [52, 57, 60, 64]),    # Am7
    (5.92, 8.64, 38, [53, 57, 60, 64, 62]), # Dm9
    (8.64, 10.5, 46, [53, 57, 58, 62]),     # Bbmaj7
    (10.5, DUR, 41, [53, 57, 60, 67]),     # Fadd9
]
pad = np.zeros(N); bass = np.zeros(N); arp = np.zeros(N); fx = np.zeros(N)
for s, e, root, notes in chords:
    n = int((min(e + 0.25, DUR) - s) * SR)
    v = sum(pad_voice(m, n) for m in notes) / len(notes)
    add(pad, v * env(n, 0.6 if s == 0 else 0.25, 0.4), s, 1.0)
    bt = np.arange(n) / SR
    add(bass, np.sin(2 * np.pi * hz(root) * bt) * env(n, 0.05, 0.3), s, 1.0)
    # eighth-note arpeggio (100 bpm -> 0.3 s), up an octave, from the second beat
    step, k = 0.3, 0
    seq = sorted(set(n_ + 12 for n_ in notes))
    tt = s + (0.0 if s > 0 else 0.6)
    while tt < e - 0.05:
        pat = [0, 2, 1, 3, 2, 1]
        add(arp, pluck(seq[pat[k % len(pat)] % len(seq)]), tt, 0.9 if k % 2 == 0 else 0.6)
        tt += step; k += 1

pad = lowpass(pad, 1400)
arp = lowpass(lowpass(arp, 2600), 4000)
# accents: sparkle at the drop (~4.4 s) and a bell on the end frame cut
for i, m in enumerate((84, 88, 91)):
    add(fx, bell(m, 1.6), 4.35 + i * 0.07, 0.25)
add(fx, bell(77, 3.0), 8.64, 0.45); add(fx, bell(84, 3.0), 8.69, 0.25)
# soft shaker on off-beats from the second cut
sh = np.zeros(N)
tt = 3.04 + 0.15
while tt < DUR - 0.8:
    n = int(0.08 * SR); x = rng.normal(0, 1, n) * np.exp(-np.arange(n) / SR * 60)
    add(sh, np.diff(np.concatenate([[0], x])), tt, 0.5); tt += 0.3

dry = 0.55 * pad + 0.5 * bass + 0.42 * arp + fx + 0.03 * lowpass(sh, 7000)

# stereo reverb via FFT convolution with decaying noise
irn = int(2.4 * SR); it = np.arange(irn) / SR
ir = [rng.normal(0, 1, irn) * np.exp(-it * 2.6) for _ in range(2)]
for r in ir:
    r[: int(0.012 * SR)] = 0; r /= np.sqrt((r ** 2).sum())
L = N + irn
def conv(x, h):
    f = 1 << int(np.ceil(np.log2(L)))
    return np.fft.irfft(np.fft.rfft(x, f) * np.fft.rfft(h, f), f)[:N]
wetL, wetR = conv(dry, ir[0]), conv(dry, ir[1])
pan = 0.15 * np.sin(2 * np.pi * 0.2 * t_all)
left = dry * (1 - pan) + 0.6 * wetL
right = dry * (1 + pan) + 0.6 * wetR
st = np.stack([left, right], 1)
fade = np.ones(N); fade[: int(0.25 * SR)] = np.linspace(0, 1, int(0.25 * SR))
fo = int(1.2 * SR); fade[-fo:] = np.linspace(1, 0, fo) ** 1.5
st *= fade[:, None]
st /= np.abs(st).max() / 0.89
with wave.open(sys.argv[1], "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((st * 32767).astype("<i2").tobytes())
print("ok", DUR)

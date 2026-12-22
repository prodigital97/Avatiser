"""Sound mix: own music (stops when she remembers), Muse voice, sound effects cut from one generated sheet."""
import subprocess, numpy as np
from scipy.io import wavfile
from scipy.signal import butter, fftconvolve, sosfilt
SR = 48000
def rd(f):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout; return np.frombuffer(r, np.float32).reshape(-1, 2).copy()
def cut(x, a, b, fi=.004, fo=.04):
    y = x[int(a * SR):int(b * SR)].copy(); n, m = max(1, int(fi * SR)), max(1, int(fo * SR)); y[:n] *= np.linspace(0, 1, n)[:, None]; y[-m:] *= np.linspace(1, 0, m)[:, None] ** 1.5; return y
def pan(x, p): g = np.array([np.cos((p + 1) * np.pi / 4), np.sin((p + 1) * np.pi / 4)]) * 1.41; return x * g
def mix(work, out, CARD, DUR):
    A = np.zeros((int(DUR * SR), 2), np.float32); mu, fx, vo = rd(work + "/audio/music.wav"), rd(work + "/audio/sfx.wav"), rd(work + "/clips/lift.mp4")
    def put(y, t, g=1.0): i = int(round(t * SR)); y = y[:max(0, len(A) - i)]; A[i:i + len(y)] += y * g
    lp = lambda x, f: sosfilt(butter(2, f, "low", fs=SR, output="sos"), x, axis=0).astype(np.float32); hp = lambda x, f: sosfilt(butter(2, f, "high", fs=SR, output="sos"), x, axis=0).astype(np.float32)
    STOP = 5.15; OFF = 5.97 - STOP                                         # groove ends as her eyes widen
    put(cut(mu, OFF, 6.6, .03, .3), 0, 1.0)
    HIT = 9.53; put(cut(mu, HIT - (CARD - 7.62), 12.1, .01, .25), 7.62, .66)   # groove slams back with the door, big chord on the end card
    tail = cut(mu, HIT, HIT + 1.1, .004, .5); n = int(2.9 * SR); ir = np.random.default_rng(3).normal(0, 1, (n, 2)) * np.exp(-np.arange(n) / SR * 2.0)[:, None]
    ir = lp(hp(ir, 180), 5200); wet = np.stack([fftconvolve(tail[:, c], ir[:, c]) for c in (0, 1)], 1); put((wet / np.abs(wet).max() * .30).astype(np.float32), CARD, 1)   # hall tail so the last chord rings under the card
    # effects: (sheet in, out, timeline, gain, pan)
    for a, b, t, g, p in ((.08, 2.35, 1.62, .5, .15), (4.08, 5.0, 3.12, 1.0, .25), (6.98, 7.75, 3.55, 1.7, 0), (7.6, 9.7, 3.95, .55, 0), (10.98, 12.15, 7.56, .95, .2), (13.29, 14.75, 7.8, .85, .1), (16.96, 17.9, 9.2, 1.15, -.25)): put(pan(cut(fx, a, b, .004, .12), p), t, g)
    # room tone and voice: the slowed first half second carries the lift hum only
    v = hp(vo, 95); hum = cut(v, .05, .95, .1, .1); put(hum, 4.05, .8); put(hum, 4.75, .8); put(cut(v, .95, 3.12, .12, .1), 4.0 + 1.0 + .45, 2.6)
    k = (np.arange(int(.35 * SR)) / SR)[:, None]; put((np.sin(2 * np.pi * (52 * k + 30 * np.exp(-k * 26) / -26)) * np.exp(-k * 13)).astype(np.float32).repeat(2, 1), CARD, .35)
    A[-int(.3 * SR):] *= np.linspace(1, 0, int(.3 * SR))[:, None]
    wavfile.write(out + ".raw.wav", SR, A)
    f = "acompressor=threshold=-16dB:ratio=2:attack=8:release=120"
    import json, re
    m = subprocess.run(["ffmpeg", "-hide_banner", "-i", out + ".raw.wav", "-af", f + ",loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr; I = float(json.loads(re.search(r"\{[^{}]*\}", m[m.rindex("{"):] if "{" in m else m).group())["input_i"])
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", out + ".raw.wav", "-af", f"{f},volume={-14 - I + .4}dB,alimiter=limit=0.82:level=0:attack=2:release=60", "-ar", str(SR), out], check=True)

"""Synthesised sound design for short product reels: no music, no samples, no licences.

Macro skincare spec ads are often scored only with SFX: a riser under the opening push-in, glassy ticks and
droplet bloops on the liquid shots, a sub swell under the macro textures, a split-second of silence before an
impact, a chime into the logo card and a reverb tail out to silence. This tool renders such a cue list to a
stereo WAV that drops straight into a Remotion composition.

    python3 studio/tools/sfx_design.py CUES.json OUT.wav

CUES.json: {"duration": 5.83, "cues": [{"t": 0.0, "type": "riser", "len": 0.66, "gain": -14}, ...]}
types: riser, tick, bloop, pop, squish, sub, rumble, shimmer, chime, whoosh, click, duck (silence window).
gain is the cue's peak in dBFS. A sound lands 2-3 frames before its picture cut (J-cut), as in the reference.
"""
import json, sys, wave
import numpy as np

SR = 44100
rng = np.random.default_rng(7)


def env(n, a=0.005, r=None, curve=3.0):
    """attack-then-exponential-decay envelope over n samples"""
    t = np.arange(n) / SR
    at = max(int(a * SR), 1)
    e = np.exp(-curve * t / max(t[-1], 1e-6))
    e[:at] *= np.linspace(0, 1, at)
    return e


def bandnoise(n, lo, hi):
    x = rng.standard_normal(n)
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(n, 1 / SR)
    X[(f < lo) | (f > hi)] = 0
    y = np.fft.irfft(X, n)
    return y / (np.abs(y).max() + 1e-9)


def sweep(n, f0, f1, shape="exp"):
    k = np.linspace(0, 1, n)
    f = f0 * (f1 / f0) ** k if shape == "exp" else f0 + (f1 - f0) * k
    return np.sin(2 * np.pi * np.cumsum(f) / SR)


def cue(c):
    L = c.get("len", 0.12)
    n = max(int(L * SR), 32)
    t = c["type"]
    if t == "riser":      # filtered noise whose band and level climb, plus a rising tone
        x = np.zeros(n)
        for i, (lo, hi) in enumerate([(200, 800), (500, 2000), (1200, 5000), (3000, 9000)]):
            seg = bandnoise(n, lo, hi) * np.clip(np.linspace(-i, 4 - i, n), 0, 1) * 0.5
            x += seg
        x += 0.25 * sweep(n, 180, 900)
        x *= np.linspace(0.05, 1, n) ** 2
    elif t == "tick":     # glassy high transient
        x = (np.sin(2 * np.pi * 3200 * np.arange(n) / SR) + 0.5 * np.sin(2 * np.pi * 5100 * np.arange(n) / SR)) * env(n, 0.001, curve=9)
    elif t == "bloop":    # liquid droplet: fast downward sine sweep
        x = sweep(n, c.get("f0", 1600), c.get("f1", 500)) * env(n, 0.002, curve=6)
    elif t == "pop":      # small bubble pop: short upward chirp + click
        x = sweep(n, 400, 1400) * env(n, 0.001, curve=10) + 0.3 * bandnoise(n, 2000, 8000) * env(n, 0.0005, curve=30)
    elif t == "squish":   # wet cream: band noise with a slow swell and fast tremolo
        tt = np.arange(n) / SR
        x = bandnoise(n, 300, 2500) * np.sin(np.pi * tt / L) * (0.7 + 0.3 * np.sin(2 * np.pi * 23 * tt))
    elif t == "sub":      # low swell (macro textures feel "big")
        tt = np.arange(n) / SR
        x = (np.sin(2 * np.pi * 52 * tt) + 0.4 * bandnoise(n, 30, 180)) * np.sin(np.pi * tt / L) ** 0.7
    elif t == "rumble":
        tt = np.arange(n) / SR
        x = bandnoise(n, 40, 300) * np.sin(np.pi * tt / L) ** 0.5
    elif t == "shimmer":  # sparkles: scattered tiny high pings
        x = np.zeros(n)
        for _ in range(int(L * 18)):
            s = rng.integers(0, max(n - 4000, 1)); m = 4000
            f = rng.uniform(4000, 9000)
            x[s:s + m] += np.sin(2 * np.pi * f * np.arange(m) / SR) * env(m, 0.001, curve=12) * rng.uniform(0.3, 1)
    elif t == "chime":    # soft bell into the logo
        tt = np.arange(n) / SR
        x = sum(a * np.sin(2 * np.pi * f * tt) for f, a in [(880, 1), (1320, 0.5), (2640, 0.25), (3960, 0.12)]) * env(n, 0.003, curve=4)
    elif t == "whoosh":
        tt = np.arange(n) / SR
        x = bandnoise(n, 400, 6000) * np.sin(np.pi * tt / L) ** 2
    elif t == "click":    # plastic pump / cap click
        x = bandnoise(n, 1500, 7000) * env(n, 0.0005, curve=25) + 0.6 * np.sin(2 * np.pi * 900 * np.arange(n) / SR) * env(n, 0.001, curve=20)
    else:
        raise SystemExit(f"unknown cue type {t}")
    x = x / (np.abs(x).max() + 1e-9) * 10 ** (c.get("gain", -12) / 20)
    pan = c.get("pan", 0.0)
    return np.stack([x * (1 - max(pan, 0)), x * (1 + min(pan, 0))], 1)


def reverb(x, decay=1.2, mix=0.25):
    n = int(decay * SR)
    ir = rng.standard_normal(n) * np.exp(-6.9 * np.arange(n) / n)
    ir /= np.sqrt((ir ** 2).sum())
    wet = np.stack([np.convolve(x[:, k], ir)[: len(x)] for k in range(2)], 1)
    return (1 - mix) * x + mix * wet


def main(spec, out):
    d = json.load(open(spec))
    N = int(d["duration"] * SR)
    mix = np.zeros((N, 2))
    ducks = []
    for c in d["cues"]:
        if c["type"] == "duck":
            ducks.append(c); continue
        x = cue(c)
        s = int(c["t"] * SR)
        e = min(N, s + len(x))
        if s < N:
            mix[s:e] += x[: e - s]
    mix = reverb(mix, d.get("reverb_s", 1.1), d.get("reverb_mix", 0.22))
    for c in ducks:        # hard silence window (the "suck-out" before an impact), 5 ms ramps
        s, e = int(c["t"] * SR), int((c["t"] + c["len"]) * SR)
        r = int(0.005 * SR)
        g = np.ones(N)
        g[s:e] = 0.02
        g[max(s - r, 0):s] = np.linspace(1, 0.02, s - max(s - r, 0))
        g[e:e + r] = np.linspace(0.02, 1, len(g[e:e + r]))
        mix *= g[:, None]
    if d.get("fade_out"):  # tail into silence over the end card
        f0 = int(d["fade_out"] * SR)
        mix[f0:] *= np.linspace(1, 0, N - f0)[:, None] ** 2
    mix *= 10 ** (d.get("peak_db", -1.0) / 20) / (np.abs(mix).max() + 1e-9)   # master to the reference's ~-1 dBFS peak
    w = wave.open(out, "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((mix * 32767).astype(np.int16).tobytes()); w.close()
    print(f"{out}: {d['duration']} s, {len(d['cues'])} cues, peak {20 * np.log10(np.abs(mix).max() + 1e-9):.1f} dBFS")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])

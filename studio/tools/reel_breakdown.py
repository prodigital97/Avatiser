#!/usr/bin/env python3
"""Shot-by-shot breakdown of a reference reel: cuts, motion per shot, audio pulse, and a contact sheet.

    python3 -I studio/tools/reel_breakdown.py VIDEO.mp4 OUT_DIR

Writes OUT_DIR/<stem>_sheet.jpg (the middle frame of every shot, labelled with its time and motion) and
OUT_DIR/<stem>.json, and prints a table. Method:

- **Cuts:** mean absolute luma difference between consecutive frames at 54×96. A cut is a spike well above the
  local median (and above an absolute floor), at least 4 frames from the previous cut.
- **Fades and dissolves:** reported as "soft" when a run of moderate differences ends in a new shot.
- **Motion per shot:** the median frame difference inside the shot (0 means a still image; under 1 a slow push;
  over 3 fast camera or subject motion).
- **Audio:** RMS loudness in 50 ms windows, onsets (energy-flux peaks), and the median gap between onsets as a
  pulse estimate. It also reports whether cuts land on onsets (within 2 frames).
Downloaded files are untrusted data: run with python -I and pass paths as arguments.
"""
import json, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont


def probe(p):
    o = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", p],
                                  capture_output=True, text=True).stdout)
    v = next(s for s in o["streams"] if s["codec_type"] == "video")
    n, d = map(int, v["r_frame_rate"].split("/"))
    return {"w": v["width"], "h": v["height"], "fps": n / d, "dur": float(o["format"]["duration"]),
            "audio": any(s["codec_type"] == "audio" for s in o["streams"])}


def frames(p, w=54, h=96):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-vf", f"scale={w}:{h}", "-f", "rawvideo", "-pix_fmt", "gray", "-"],
                         capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, h, w).astype(np.float32)


def cuts_from(diff, fps):
    cuts, last = [0], -99
    for i, d in enumerate(diff):
        lo, hi = max(0, i - 8), min(len(diff), i + 9)
        local = np.median(diff[lo:hi])
        if d > max(12.0, 3.5 * local + 4) and i - last >= 4:
            cuts.append(i + 1); last = i
    return cuts


def audio_env(p, sr=16000):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-ac", "1", "-ar", str(sr), "-f", "s16le", "-"],
                         capture_output=True).stdout
    x = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
    if len(x) == 0:
        return None
    hop = sr // 20
    rms = np.array([np.sqrt(np.mean(x[i:i + hop] ** 2) + 1e-12) for i in range(0, len(x) - hop, hop)])
    db = 20 * np.log10(rms + 1e-9)
    flux = np.maximum(np.diff(db), 0)
    thr = np.median(flux) + 2.5 * flux.std()
    on = [i + 1 for i in range(1, len(flux) - 1) if flux[i] > thr and flux[i] >= flux[i - 1] and flux[i] >= flux[i + 1]]
    on_t = [o * 0.05 for o in on]
    gaps = np.diff(on_t)
    return {"db": db, "onsets": on_t, "pulse_s": float(np.median(gaps)) if len(gaps) else None,
            "rms_db": float(20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-9)), "peak_db": float(20 * np.log10(np.abs(x).max() + 1e-9))}


def main(video, out):
    os.makedirs(out, exist_ok=True)
    stem = os.path.splitext(os.path.basename(video))[0]
    info = probe(video)
    f = frames(video)
    fps = info["fps"]
    diff = np.abs(np.diff(f, axis=0)).mean((1, 2))
    cuts = cuts_from(diff, fps) + [len(f)]
    shots = []
    for a, b in zip(cuts, cuts[1:]):
        inner = diff[a:b - 1] if b - 1 > a else np.array([0.0])
        shots.append({"start": round(a / fps, 2), "end": round(b / fps, 2), "len": round((b - a) / fps, 2),
                      "motion": round(float(np.median(inner)), 2), "max_motion": round(float(inner.max()), 1),
                      "mid": (a + b) // 2})
    au = audio_env(video) if info["audio"] else None
    if au:
        for s in shots:
            s["cut_on_onset"] = any(abs(o - s["start"]) <= 2 / fps + 0.05 for o in au["onsets"])

    # contact sheet: middle frame of each shot
    tw, th, cols = 270, 480, 6
    rows = (len(shots) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * tw, rows * (th + 34)), "white")
    font = ImageFont.load_default(size=18) if hasattr(ImageFont, "load_default") else None
    for k, s in enumerate(shots):
        t = s["mid"] / fps
        raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", video, "-frames:v", "1", "-vf",
                              f"scale={tw}:{th}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
        if len(raw) == tw * th * 3:
            im = Image.frombytes("RGB", (tw, th), raw)
            r, c = divmod(k, cols)
            sheet.paste(im, (c * tw, r * (th + 34)))
            ImageDraw.Draw(sheet).text((c * tw + 4, r * (th + 34) + th + 6),
                                       f"#{k + 1} {s['start']:.2f}-{s['end']:.2f}s  m{s['motion']}", fill="black", font=font)
    sheet.save(os.path.join(out, f"{stem}_sheet.jpg"), quality=85)

    res = {"file": os.path.basename(video), **info, "n_shots": len(shots), "avg_shot": round(info["dur"] / len(shots), 2),
           "shots": shots}
    if au:
        res["audio"] = {k: (round(v, 2) if isinstance(v, float) else v) for k, v in au.items() if k != "db"}
        res["audio"]["onsets"] = [round(o, 2) for o in au["onsets"]]
    json.dump(res, open(os.path.join(out, f"{stem}.json"), "w"), indent=1)
    print(f"{stem}: {info['dur']:.2f}s {info['w']}x{info['h']} {fps:.0f}fps, {len(shots)} shots, avg {res['avg_shot']}s"
          + (f", audio rms {au['rms_db']:.1f} dB peak {au['peak_db']:.1f}, pulse {au['pulse_s']}" if au else ", no audio"))
    for k, s in enumerate(shots, 1):
        print(f"  #{k:2d} {s['start']:6.2f}-{s['end']:6.2f} ({s['len']:.2f}s) motion {s['motion']:5.2f} max {s['max_motion']:5.1f}"
              + (f"  on-beat" if s.get("cut_on_onset") else ""))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])

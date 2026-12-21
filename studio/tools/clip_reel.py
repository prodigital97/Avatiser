#!/usr/bin/env python3
"""Cut a vertical reel from existing video clips with a JSON edit list: crops, splits, captions and the
clips' own sound. No generation, so no spend.

    python3 -I studio/tools/clip_reel.py REEL.json CLIPS_DIR OUT_DIR

REEL.json:
  name, size [1080,1920], fps 24, bg [r,g,b], cover_t (time of the cover frame)
  clips:  {"key": "file.mp4", ...}                       files in CLIPS_DIR
  video:  list of layers, later ones drawn on top
    {"t": 0, "dur": 3.1, "clip": "key", "in": 0.0,     output start, length, source start
     "region": [x0,y0,x1,y1],                           where it lands (default: full frame)
     "x": 0.5 | [[src_t, x], ...], "y": 0.5,            crop centre in the source, 0-1 (keyframes allowed)
     "zoom": 1.0 | [from, to],                          eased push in or out over the layer
     "still": false,                                    freeze the frame at "in"
     "radius": 0, "shadow": false,                      rounded card with a drop shadow
     "dim": [[t, factor], ...]}                         brightness keyframes in output time
  texts:  {"t", "dur", "lines": [...], "style": "box"|"shadow"|"brand", "x": 0.5, "y": 0.2 (centre), "size": 52}
  audio:  {"clip", "in", "t", "dur", "gain_db": 0, "fade_in": 0.02, "fade_out": 0.04}

Landscape sources are cover-cropped to the region, upscaled with a mild unsharp mask.
Captions pop in over 4 frames. Audio is mixed, then loudness-normalised to -14 LUFS.
Outputs: OUT_DIR/<name>.mp4 and <name>_cover.jpg.
"""
import json, os, subprocess, sys
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

FONTS = os.path.join(os.environ.get("INTER_DIR") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "../fonts/inter"), "")  # bundled Inter


def font(weight, size):
    return ImageFont.truetype(FONTS + {"bold": "Inter-Bold.otf", "semi": "Inter-SemiBold.otf",
                                       "medium": "Inter-Medium.otf"}[weight], size)


def probe(p):
    o = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                   "stream=width,height", "-of", "json", p], capture_output=True, text=True).stdout)
    s = o["streams"][0]
    return s["width"], s["height"]


class Source:
    """Sequential frame reader for one layer, resampled to the output frame rate."""

    def __init__(self, path, t_in, dur, fps, still=False):
        self.w, self.h = probe(path)
        n = 1 if still else int(round(dur * fps)) + 2
        self.p = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{t_in:.3f}", "-i", path, "-t", f"{dur + 0.2:.3f}",
                                   "-vf", f"fps={fps}", "-frames:v", str(n), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                                  stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)   # closed early on purpose
        self.last = None

    def next(self):
        b = self.p.stdout.read(self.w * self.h * 3)
        if len(b) == self.w * self.h * 3:
            self.last = np.frombuffer(b, np.uint8).reshape(self.h, self.w, 3)
        return self.last

    def close(self):
        self.p.stdout.close(); self.p.wait()


def interp(keys, t, default):
    if keys is None:
        return default
    if not isinstance(keys, list):
        return keys
    ts = [k[0] for k in keys]; vs = [k[1] for k in keys]
    return float(np.interp(t, ts, vs))


def ease(u):
    return u * u * (3 - 2 * u)


def place(frame, L, u, src_t, out_t, size):
    """Cover-crop the source frame into the layer's region."""
    W, H = size
    x0, y0, x1, y1 = L.get("region", [0, 0, W, H])
    rw, rh = x1 - x0, y1 - y0
    sh, sw = frame.shape[:2]
    z = L.get("zoom", 1.0)
    z = z[0] + (z[1] - z[0]) * ease(u) if isinstance(z, list) else z
    s = max(rw / sw, rh / sh) * z
    cw, ch = rw / s, rh / s
    cx = min(max(interp(L.get("x"), src_t, 0.5) * sw, cw / 2), sw - cw / 2)
    cy = min(max(interp(L.get("y"), src_t, 0.5) * sh, ch / 2), sh - ch / 2)
    M = np.float32([[s, 0, -(cx - cw / 2) * s], [0, s, -(cy - ch / 2) * s]])
    img = cv2.warpAffine(frame, M, (rw, rh), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    if s > 1.25:   # upscaled: give back some crispness
        img = cv2.addWeighted(img, 1.4, cv2.GaussianBlur(img, (0, 0), 1.1), -0.4, 0)
    d = interp(L.get("dim"), out_t, 1.0)
    if d != 1.0:
        img = (img.astype(np.float32) * d).astype(np.uint8)
    return img, (x0, y0, rw, rh)


def card_mask(rw, rh, r):
    m = Image.new("L", (rw, rh), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, rw - 1, rh - 1], r, fill=255)
    return np.asarray(m, np.float32)[..., None] / 255


def render_text(T, size):
    """RGBA image of a caption block, and its top-left on the frame."""
    W, H = size
    style = T.get("style", "box")
    px = T.get("size", 52)
    lines = T["lines"]
    if style == "brand":
        f1, f2 = font("semi", px), font("medium", int(px * 0.6))
        title = " ".join(lines[0].upper())     # letter-spaced wordmark
        sub = lines[1] if len(lines) > 1 else ""
        w1 = f1.getbbox(title)[2]; w2 = f2.getbbox(sub)[2] if sub else 0
        bw, bh = max(w1, w2) + 40, int(px * 1.3 + (px * 1.0 if sub else 0)) + 40
        im = Image.new("RGBA", (bw, bh), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.text(((bw - w1) // 2, 20), title, font=f1, fill=(255, 255, 255, 255))
        if sub:
            d.text(((bw - w2) // 2, 20 + int(px * 1.45)), sub, font=f2, fill=(255, 255, 255, 215))
        sh = im.filter(ImageFilter.GaussianBlur(10)); a = np.asarray(sh)[..., 3]
        shadow = Image.new("RGBA", im.size, (0, 0, 0, 0)); shadow.putalpha(Image.fromarray((a * 0.55).astype(np.uint8)))
        im = Image.alpha_composite(shadow, im)
    else:
        f = font("semi" if style == "box" else "bold", px)
        lh = int(px * 1.32)
        widths = [f.getbbox(l)[2] - f.getbbox(l)[0] for l in lines]
        padx, pady = int(px * 0.42), int(px * 0.2)
        bw = max(widths) + 2 * padx + 40
        bh = lh * len(lines) + 2 * pady + 40
        im = Image.new("RGBA", (bw, bh), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        if style == "box":
            for i, (l, w) in enumerate(zip(lines, widths)):
                x = (bw - w) // 2; y = 20 + i * lh
                d.rounded_rectangle([x - padx, y, x + w + padx, y + lh + 2 * pady], int(px * 0.3), fill=(255, 255, 255, 255))
            for i, (l, w) in enumerate(zip(lines, widths)):
                x = (bw - w) // 2; y = 20 + i * lh + pady + int(px * 0.12)
                d.text((x - f.getbbox(l)[0], y), l, font=f, fill=(12, 12, 14, 255))
        else:
            txt = Image.new("RGBA", im.size, (0, 0, 0, 0)); dt = ImageDraw.Draw(txt)
            for i, (l, w) in enumerate(zip(lines, widths)):
                dt.text(((bw - w) // 2 - f.getbbox(l)[0], 20 + i * lh + pady), l, font=f, fill=(255, 255, 255, 255))
            a = np.asarray(txt)[..., 3].astype(np.float32)
            blur = np.asarray(Image.fromarray(a.astype(np.uint8)).filter(ImageFilter.GaussianBlur(6)), np.float32)
            shadow = np.zeros((bh, bw, 4), np.uint8); shadow[..., 3] = np.clip(blur * 0.8, 0, 255).astype(np.uint8)
            im = Image.alpha_composite(Image.fromarray(shadow), txt)
    cx, cy = int(T.get("x", 0.5) * W), int(T.get("y", 0.2) * H)
    return np.asarray(im, np.float32), (cx - im.width // 2, cy - im.height // 2)


def over(frame, rgba, x, y, alpha=1.0):
    h, w = rgba.shape[:2]
    H, W = frame.shape[:2]
    xa, ya, xb, yb = max(x, 0), max(y, 0), min(x + w, W), min(y + h, H)
    if xa >= xb or ya >= yb:
        return
    src = rgba[ya - y:yb - y, xa - x:xb - x]
    a = src[..., 3:4] / 255 * alpha
    dst = frame[ya:yb, xa:xb].astype(np.float32)
    frame[ya:yb, xa:xb] = (src[..., :3] * a + dst * (1 - a)).astype(np.uint8)


def build_audio(spec, clips_dir, total, out_wav):
    items = spec.get("audio", [])
    if not items:
        return None
    args = ["ffmpeg", "-v", "error", "-y"]
    for a in items:   # one input per item, seeked near its start: sharing an input between filters can stall the graph
        args += ["-ss", f"{max(a['in'] - 1, 0):.3f}", "-i", os.path.join(clips_dir, spec["clips"][a["clip"]])]
    parts = []
    for i, a in enumerate(items):
        k = i; d = a["dur"]; fi = a.get("fade_in", 0.02); fo = a.get("fade_out", 0.04)
        ms = int(round(a["t"] * 1000))
        parts.append(f"[{k}:a]atrim={a['in'] - max(a['in'] - 1, 0):.3f}:{a['in'] - max(a['in'] - 1, 0) + d:.3f},asetpts=PTS-STARTPTS,aresample=48000,"
                     f"aformat=channel_layouts=stereo,afade=t=in:d={fi},afade=t=out:st={max(d - fo, 0):.3f}:d={fo},"
                     f"volume={a.get('gain_db', 0)}dB,adelay={ms}|{ms}[a{i}]")
    mix = "".join(f"[a{i}]" for i in range(len(items)))
    fc = ";".join(parts) + f";{mix}amix=inputs={len(items)}:normalize=0,apad,atrim=0:{total:.3f}," \
                           "loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[out]"
    subprocess.run(args + ["-filter_complex", fc, "-map", "[out]", "-ar", "48000", out_wav], check=True)
    return out_wav


def main(spec_path, clips_dir, out_dir):
    spec = json.load(open(spec_path))
    os.makedirs(out_dir, exist_ok=True)
    W, H = spec.get("size", [1080, 1920]); fps = spec.get("fps", 24)
    bg = np.array(spec.get("bg", [12, 12, 14]), np.uint8)
    layers = spec["video"]
    total = max(L["t"] + L["dur"] for L in layers)
    N = int(round(total * fps))
    texts = [(T, *render_text(T, (W, H))) for T in spec.get("texts", [])]
    masks = {}
    name = spec["name"]
    wav = build_audio(spec, clips_dir, total, os.path.join(out_dir, name + "_mix.wav"))
    out = os.path.join(out_dir, name + ".mp4")
    enc = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(fps), "-i", "-"]
    if wav:
        enc += ["-i", wav, "-c:a", "aac", "-b:a", "192k"]
    enc += ["-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", "-movflags", "+faststart",
            "-shortest" if wav else "-an", out]
    pipe = subprocess.Popen(enc, stdin=subprocess.PIPE)
    open_src = {}
    cover_n = int(round(spec.get("cover_t", 0.5) * fps))
    for n in range(N):
        t = n / fps
        frame = np.empty((H, W, 3), np.uint8); frame[:] = bg
        for i, L in enumerate(layers):
            if not (L["t"] <= t < L["t"] + L["dur"] - 1e-6):
                if i in open_src and t >= L["t"] + L["dur"]:
                    open_src.pop(i).close()
                continue
            if i not in open_src:
                open_src[i] = Source(os.path.join(clips_dir, spec["clips"][L["clip"]]), L.get("in", 0), L["dur"], fps,
                                     L.get("still", False))
            src = open_src[i]
            f = src.last if (L.get("still") and src.last is not None) else src.next()
            u = (t - L["t"]) / L["dur"]
            img, (x0, y0, rw, rh) = place(f, L, u, L.get("in", 0) + (t - L["t"]), t, (W, H))
            r = L.get("radius", 0)
            if L.get("shadow"):
                if ("sh", i) not in masks:
                    sh = np.zeros((H, W), np.float32); sh[y0 + 24:y0 + rh + 24, x0:x0 + rw] = 1
                    masks[("sh", i)] = cv2.GaussianBlur(sh, (0, 0), 28)[..., None] * 0.6
                frame[:] = (frame * (1 - masks[("sh", i)])).astype(np.uint8)
            if r:
                if (rw, rh, r) not in masks:
                    masks[(rw, rh, r)] = card_mask(rw, rh, r)
                m = masks[(rw, rh, r)]
                reg = frame[y0:y0 + rh, x0:x0 + rw].astype(np.float32)
                frame[y0:y0 + rh, x0:x0 + rw] = (img * m + reg * (1 - m)).astype(np.uint8)
            else:
                frame[y0:y0 + rh, x0:x0 + rw] = img
        for T, rgba, (x, y) in texts:
            if T["t"] <= t < T["t"] + T["dur"]:
                k = (t - T["t"]) * fps
                a = min(1.0, (k + 1) / 4)
                sc = 0.9 + 0.1 * ease(min(1.0, (k + 1) / 4))
                if sc < 0.999:
                    h, w = rgba.shape[:2]
                    im = cv2.resize(rgba, (int(w * sc), int(h * sc)), interpolation=cv2.INTER_AREA)
                    over(frame, im, x + (w - im.shape[1]) // 2, y + (h - im.shape[0]) // 2, a)
                else:
                    over(frame, rgba, x, y, a)
        if n == cover_n:
            Image.fromarray(frame).save(os.path.join(out_dir, name + "_cover.jpg"), quality=92)
        pipe.stdin.write(frame.tobytes())
    for s in open_src.values():
        s.close()
    pipe.stdin.close(); pipe.wait()
    print(f"{out}: {total:.2f}s, {N} frames")


if __name__ == "__main__":
    main(*sys.argv[1:4])

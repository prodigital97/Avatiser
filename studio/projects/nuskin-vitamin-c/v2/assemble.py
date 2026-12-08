#!/usr/bin/env python3
"""Cut the v2 reel from per-shot renders with an edit list (EDL), finish it and lay the SFX.

  python3 -I assemble.py EDL.json CLIPS_DIR SFX.wav OUT.mp4

EDL.json: {"shots": [{"clip": "V01-sun-slit", "in": 0.8, "out": 2.8, "speed": 1.0}, ...], "card": 1.5}
Finishing per shot: conform to 25 fps and 1080x1920, optional speed change, light unsharp mask to restore
micro-contrast lost in the model's upscale, and fine temporal grain over the whole cut so the shots sit together and the
AI smoothness reads as film texture. The end card is the placeholder from ../previs/build_animatic.py until the official
logo file arrives.
"""
import json, os, subprocess, sys, tempfile

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "previs"))
from build_animatic import end_card  # noqa: E402

edl_path, clips, sfx, out = sys.argv[1:5]
edl = json.load(open(edl_path))
tmp = tempfile.mkdtemp()
card = os.path.join(tmp, "card.png")
end_card(1080, 1920).save(card)

inputs, chains, labels = [], [], []
for i, s in enumerate(edl["shots"]):
    inputs += ["-i", os.path.join(clips, s["clip"] + ".mp4")]
    sp = s.get("speed", 1.0)
    chains.append(
        f"[{i}:v]trim={s['in']}:{s['out']},setpts=(PTS-STARTPTS)/{sp},fps=25,"
        f"scale=1080:1920:flags=lanczos,unsharp=5:5:{s.get('sharpen', 0.55)}:5:5:0,format=yuv420p[s{i}]")
    labels.append(f"[s{i}]")
n = len(edl["shots"])
dur_card = edl.get("card", 1.5)
inputs += ["-loop", "1", "-i", card]
chains.append(f"[{n}:v]trim=0:{dur_card},setpts=PTS-STARTPTS,fps=25,format=yuv420p[s{n}]")
labels.append(f"[s{n}]")
fc = ";".join(chains) + ";" + "".join(labels) + f"concat=n={n + 1}:v=1:a=0[cat];" \
     f"[cat]noise=c0s={edl.get('grain', 5)}:c0f=t+u,format=yuv420p[v]"
total = sum((s["out"] - s["in"]) / s.get("speed", 1.0) for s in edl["shots"]) + dur_card
inputs += ["-i", sfx]
subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", fc, "-map", "[v]", "-map", f"{n + 1}:a",
                "-c:v", "libx264", "-crf", "14", "-preset", "slow", "-profile:v", "high", "-c:a", "aac", "-b:a", "192k",
                "-t", f"{total:.2f}", "-movflags", "+faststart", out], check=True)
t = 0.0
for s in edl["shots"]:
    d = (s["out"] - s["in"]) / s.get("speed", 1.0)
    print(f"{t:5.2f}-{t + d:5.2f}  {s['clip']}  [{s['in']}-{s['out']}] x{s.get('speed', 1.0)}")
    t += d
print(f"{t:5.2f}-{t + dur_card:5.2f}  end card\nok {out} {total:.2f}s")

#!/usr/bin/env python3
"""Cut the "The Line That Stays" reel from the MAGI-2 clips and still pushes with an edit list, finish it and lay the music.

  python3 -I cut.py EDL.json CLIPS_DIR MUSIC.wav OUT.mp4

EDL.json: {"shots": [{"clip": "V01-reveal", "in": 2.6, "out": 4.6}, ...], "fade_in": 0.3, "fade_out": 0.6}
Each shot keeps only its cleanest window (the Studio Coined 1-2 s rule): trimmed, conformed to 1080x1920 at 24 fps,
lightly sharpened. Fine temporal grain goes over the whole cut so the shots sit together, with a fade from and to
black at the ends.
"""
import json, os, subprocess, sys

edl_path, clips, music, out = sys.argv[1:5]
edl = json.load(open(edl_path))
inputs, chains, labels = [], [], []
for i, s in enumerate(edl["shots"]):
    inputs += ["-i", os.path.join(clips, s["clip"] + ".mp4")]
    chains.append(
        f"[{i}:v]trim={s['in']}:{s['out']},setpts=PTS-STARTPTS,fps=24,scale=1080:1920:force_original_aspect_ratio="
        f"increase:flags=lanczos,crop=1080:1920,setsar=1,unsharp=5:5:{s.get('sharpen', 0.4)}:5:5:0,format=yuv420p[s{i}]")
    labels.append(f"[s{i}]")
n = len(edl["shots"])
total = sum(s["out"] - s["in"] for s in edl["shots"])
fi, fo = edl.get("fade_in", 0.3), edl.get("fade_out", 0.6)
fc = (";".join(chains) + ";" + "".join(labels) + f"concat=n={n}:v=1:a=0[cat];"
      f"[cat]noise=c0s={edl.get('grain', 4)}:c0f=t+u,fade=t=in:st=0:d={fi},fade=t=out:st={total - fo:.3f}:d={fo},"
      f"format=yuv420p[v];[{n}:a]atrim=0:{total:.3f},afade=t=in:st=0:d=0.2,"
      f"afade=t=out:st={total - fo - 0.4:.3f}:d={fo + 0.4}[a]")
subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, "-i", music, "-filter_complex", fc, "-map", "[v]",
                "-map", "[a]", "-c:v", "libx264", "-crf", "14", "-preset", "slow", "-profile:v", "high",
                "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out], check=True)
t = 0.0
for s in edl["shots"]:
    d = s["out"] - s["in"]
    print(f"{t:5.2f}-{t + d:5.2f}  {s['clip']}  [{s['in']}-{s['out']}]")
    t += d
print(f"ok {out} {total:.2f}s")

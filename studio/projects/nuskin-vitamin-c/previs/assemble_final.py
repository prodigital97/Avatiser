#!/usr/bin/env python3
"""Final 8 s cut from the MAGI-2 clip: shots 1-10 as rendered (0-4.56 s), ripple trimmed to its impact (4.56-5.00 s),
hero from MAGI 5.52-7.12 s, a 1.4 s end card, and the SFX track (sfx_cues_final.json).

  python3 -I assemble_final.py MAGI.mp4 SFX.wav OUT.mp4
"""
import os, subprocess, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_animatic import end_card

magi, sfx, out = sys.argv[1:4]
tmp = tempfile.mkdtemp()
card = os.path.join(tmp, "card.png")
end_card(1080, 1920).save(card)
fc = ("[0:v]trim=0:5.00,setpts=PTS-STARTPTS[a];"
      "[0:v]trim=5.52:7.12,setpts=PTS-STARTPTS[b];"
      "[1:v]loop=loop=-1:size=1,trim=0:1.4,setpts=PTS-STARTPTS,fps=25,format=yuv420p[c];"
      "[a][b][c]concat=n=3:v=1:a=0,fps=25,format=yuv420p[v]")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", magi, "-loop", "1", "-i", card, "-i", sfx,
                "-filter_complex", fc, "-map", "[v]", "-map", "2:a", "-c:v", "libx264", "-crf", "16", "-preset", "slow",
                "-c:a", "aac", "-b:a", "192k", "-t", "8.0", "-movflags", "+faststart", out], check=True)
print("ok", out)

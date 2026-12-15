#!/usr/bin/env python3
"""Beauty finishing grade for AI video: make clean AI renders read as photographed, with ffmpeg only.

  python3 -I beauty_grade.py IN.mp4 OUT.mp4 --lut HALD.png [--look clean|warm|film] [--mix 0.45]
                             [--halation 0.10] [--grain 6] [--soften 0.5] [--split]

What each stage fixes (order matters: soften before grain; the film LUT before halation and grain):
  1. soften   gblur at a sub-pixel sigma: removes the over-crisp "AI edge" and the HDR-like micro contrast.
  2. tone     a soft-shoulder curve: highlights roll off instead of clipping, blacks sit just off zero,
              which is the beauty-commercial look (luminous skin, clean but not blown whites).
  3. colour   saturation trimmed a little (AI over-saturates), then a film LUT (HaldCLUT) mixed in
              partially for film-like hue response and skin separation. The mix keeps product colour true.
  4. halation a faint red-orange glow from near-clipped highlights only (>90%), as on film; never the whole
              high-key background, which would turn a cream set pink.
  5. grain    fine temporal luma grain, added last at output size, so the image has a live texture.
--split also writes OUT_split.mp4: the left half of the original beside the right half of the graded frame.
"""
import argparse, subprocess

LOOKS = {  # tone curve (in/out pairs) and saturation per look
    "clean": ("0/0.02 0.25/0.24 0.5/0.5 0.75/0.765 0.9/0.895 1/0.965", 0.94),
    "warm": ("0/0.025 0.25/0.245 0.5/0.505 0.75/0.77 0.9/0.9 1/0.96", 0.92),
    "film": ("0/0.04 0.25/0.25 0.5/0.5 0.75/0.75 0.9/0.875 1/0.94", 0.88),
}

ap = argparse.ArgumentParser()
ap.add_argument("inp"); ap.add_argument("out")
ap.add_argument("--lut", required=True, help="HaldCLUT PNG (e.g. RawTherapee Film Simulation, Kodak Portra 400 NC)")
ap.add_argument("--look", default="clean", choices=LOOKS)
ap.add_argument("--mix", type=float, default=0.45, help="film LUT strength 0-1")
ap.add_argument("--halation", type=float, default=0.25, help="glow from >90%% highlights only")
ap.add_argument("--grain", type=float, default=6, help="luma grain strength (ffmpeg noise units)")
ap.add_argument("--soften", type=float, default=0.5, help="gaussian sigma in px at 1080p")
ap.add_argument("--split", action="store_true")
ap.add_argument("--crf", default="16")
a = ap.parse_args()
curve, sat = LOOKS[a.look]

R, P = "format=rgb24", "format=gbrp"
# Pixel formats are pinned on purpose. haldclut must see packed RGB (rgb24): on planar gbrp it swaps channels.
# blend must see planar RGB (gbrp) on both inputs: left to negotiate it can run in YUV, where a screen blend on the
# chroma planes turns the frame magenta.
g = (f"[0:v]{R},split=2[orig][w];"
     f"[w]gblur=sigma={a.soften},curves=all='{curve}',eq=saturation={sat},{R},split=2[base][forlut];"
     f"[forlut]{R}[fl];[1:v]{R}[clut];[fl][clut]haldclut=clut=first,{R}[filmic];"
     f"[base]{P}[bp];[filmic]{P}[fp];[bp][fp]blend=all_mode=normal:all_opacity={a.mix},{R},split=2[g1][g2];"
     f"[g2]curves=all='0/0 0.9/0 1/1',gblur=sigma=12,"
     f"colorchannelmixer=rr=1:rg=0:rb=0:gr=0.35:gg=0:gb=0:br=0.1:bg=0:bb=0,{P}[glow];"
     f"[g1]{P}[g1p];[g1p][glow]blend=all_mode=screen:all_opacity={a.halation},"
     f"format=yuv420p,noise=c0s={a.grain}:c0f=t,format=yuv420p[fin]")
g += ";[orig]nullsink"
cmd = ["ffmpeg", "-v", "error", "-y", "-i", a.inp, "-i", a.lut, "-filter_complex", g, "-map", "[fin]",
       "-map", "0:a?", "-c:v", "libx264", "-crf", a.crf, "-preset", "medium", "-pix_fmt", "yuv420p",
       "-c:a", "copy", "-movflags", "+faststart", a.out]
subprocess.run(cmd, check=True)
if a.split:  # built from the two finished files, frame-locked, so both halves are the same moment
    sp = a.out.rsplit(".", 1)[0] + "_split.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a.inp, "-i", a.out, "-filter_complex",
                    "[0:v]format=yuv420p,crop=iw/2:ih:0:0[o];[1:v]crop=iw/2:ih:iw/2:0[f];"
                    "[o][f]hstack=inputs=2,drawbox=x=iw/2-1:y=0:w=2:h=ih:color=white@0.8:t=fill[s]",
                    "-map", "[s]", "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", sp], check=True)
    print("split", sp)
print("ok", a.out)

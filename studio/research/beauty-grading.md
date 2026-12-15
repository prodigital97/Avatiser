# Beauty colour grading for AI video: a finish that reads as photographed

Research and a tested tool (Dec 2026). Tool: `studio/tools/beauty_grade.py`, ffmpeg only.

## How beauty films are graded (what we copy)
- **Correct, then create.** White balance and exposure first, using the scopes. Skin sits on the vectorscope's
  skin-tone line. Isolate skin with a qualifier so the creative look never drags it orange or green. Put the look LUT
  **before** the skin fix, not after it. Match shot to shot.
- **Soft highlight roll-off.** This is the signature of beauty work: luminous skin whose highlights fade gently
  instead of clipping. Whites are kept clean by pulling saturation out where it starts to tint them.
- **Restraint.** Light skin smoothing only, keeping definition. A heavy preset flattens skin and makes every frame
  look copied. Teal-and-orange turns skin orange; if colour contrast is wanted, put it in shadows and highlights and
  leave midtone skin alone.
- **Product colour is sacred.** Pinks and blush get a small secondary push so they read well, but the pack colour stays
  true. In practice that means a film LUT mixed in at part strength, never at 100%.

## Why AI footage reads as AI, and the fix for each
| Tell | Fix (stage in the tool) |
|---|---|
| Edges too crisp, HDR-like micro-contrast | sub-pixel gaussian soften (sigma ~0.5 at 1080p), applied before grain |
| Highlights clip or look "digital" | soft-shoulder tone curve; blacks just off zero |
| Over-saturated, clinical neutrals | saturation trimmed 6–12%, film LUT mixed at 30–50% |
| No film response at bright edges | halation: faint red-orange glow from >90% highlights only |
| Dead-clean texture, no life | fine temporal luma grain, added last, at output size |
| Shots drift in colour | one grade on every clip; optionally match each to a reference frame |

The order matters: upscale first, then soften, tone, colour, halation, and grain last. Grain added before an upscale
smears. Don't add grain on top of footage that already has noise.

## Free resources found
| Resource | What it is | Licence | Status here |
|---|---|---|---|
| [cedeber/hald-clut](https://github.com/cedeber/hald-clut) | RawTherapee film-simulation HaldCLUTs (Portra 160/400 NC/VC/UC, Ektar, Fuji Astia, Provia, 400H, Superia…) | GPL-3.0 | **Used.** 1.5 GB, cloned to scratch, not in git |
| [andreavolpato/spektrafilm](https://github.com/andreavolpato/spektrafilm) | Spectral film simulation built from film-stock datasheets: grain, halation, and a `spektrafilm-lut` command that bakes .cube/Hald LUTs (e.g. Portra 400 + Endura print, sRGB in/out) | code GPL-3.0; profiles and LUTs CC BY-SA 4.0 (free commercial use, credit required) | Cloned; **installing it was blocked** by this session's permissions. Next step if approved |
| [JanLohse/spectral_film_lut](https://github.com/JanLohse/spectral_film_lut) | GUI that generates film LUTs from datasheets, with negative and print stages | MIT | Not tried (GUI) |
| [hahnec/color-matcher](https://github.com/hahnec/color-matcher) | Transfers colour statistics from a reference frame (Reinhard, MKL, MVGD) | GPL-3.0 | Not installed (same block). Use: match every AI clip to one real campaign still |
| [Juan Melara print-film LUTs](https://juan-melara.squarespace.com/blog/print-film-emulation-luts-for-download) | Free Kodak 2383 / 2393 and Fuji 3510 print emulation | free download | Host not allowed here |
| [EaryChow/AgX](https://github.com/EaryChow/AgX) | Open filmic view transform (OCIO) | open | Not needed for display-referred AI renders |
| [chickendream](https://github.com/EleonoreMizo/chickendream) | Physically based film-grain generator for VapourSynth | open | Optional upgrade over ffmpeg noise |

## Test results (our footage, Dec 2026)
- **Clips:** HappyWan A4 face close-up, and the NOAK film application shot.
- **Bugs found and fixed in the ffmpeg graph:**
  - **haldclut on planar RGB:** `haldclut` swaps colour channels when its input is planar `gbrp`, so it must be
    fed packed `rgb24`.
  - **blend format:** `blend` can fall back to YUV, where a screen blend on the chroma planes turns the frame
    magenta, so both of its inputs must be `gbrp`.
  - **halation threshold:** a 0.78 threshold caught the whole high-key cream background and tinted it pink. The
    threshold is now 0.9.

  Formats are now pinned in the tool.
- **Stocks, at 45% mix:**
  - **Fuji Astia 100F:** clean, neutral beauty. The default for skincare.
  - **Kodak Portra 400 NC:** soft and warm, for lifestyle and sun.
  - **Portra 400:** golden and heavy.
  - **Provia 100F:** crisp and neutral.
- **At 100%:** skin keeps its pores, edges lose the AI crispness, highlights roll off, and fine grain gives the
  frame life. Grain at 6 is visible on skin at full size, so use 4–5 for close macro work.

## How to use
```bash
python3 -I studio/tools/beauty_grade.py IN.mp4 OUT.mp4 \
  --lut "<hald-clut>/HaldCLUT/Film Simulation/Color/Fuji/Fuji Astia 100F.png" \
  [--look clean|warm|film] [--mix 0.45] [--halation 0.25] [--grain 6] [--soften 0.5] [--split]
```
Grade every clip of a film with the same settings, before the edit's titles and logos (keep graphics clean).

# NOAK Eye'm All Yours Waterproof Sketch Eyeliner: "The Line That Stays"

Concept film (17.1 s, 9:16). Water meets the line and the line doesn't move. Palette: warm ivory, jet black, champagne rose-gold.
Model: the client's own synthetic model (generated on Soul 2.0), used as the face reference for every face still.

## Pipeline
1. **Stills** (`stills.py`, Nano Banana Pro on ArgoLink, 4K 9:16): product master S01 from a 3-panel sheet cut from
   the brand's packshot, branches S02–S11, and the draw clip's reverse-engineered start frame S09 (stage C).
2. **Motion** (`motion.py`, MAGI-2 on ArgoLink, 1080p): one 4 s render per shot (MAGI-2's minimum), the approved still
   as reference 1; Reveal and Draw add the end frame as reference 2.
3. **Cut** (`cut.py` + `edl.json`): clean windows only, 24 fps, light sharpen, grain, fades; mist and end card are
   free camera pushes on stills. Music: the studio's synthesised bed.

## Clip review (what the EDL avoids)
- V02 tip: a grey smoke smudge from about 1.0 to 2.5 s, so it's used from 2.6 s.
- V07 wing macro: the bead becomes a tear running down the cheek after 2.2 s, so it's cut at 2.0 s.
- V04 uncapped: the turn takes the printing away from camera after about 1.6 s, so it's used from 0.0 to 1.4 s.
- V06 draw: the wing builds in one stroke and completes at about 3.5 s. Face, hand and pen stay stable.

## Spend (ArgoLink)
Stills $0.51 (incl. $0.12 billed but lost to dropped downloads, $0.03 unused casting); MAGI-2 8 × 4 s = $2.18.
Total $2.69. See ledger.csv.

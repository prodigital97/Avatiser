# QA of Sun Ritual v1, and what v2 changes

Method: the reference and our render, frame by frame at the same frame numbers (10, 30, 44, 52, 64, 82, 100, 112, 120, 140), plus per-frame measurements at 720×1280:

- sharpness (Laplacian variance)
- mean saturation (HSV)
- tonal range (darkest / brightest pixel)

## Findings on v1

| # | Problem | Evidence | Cause |
|---|---|---|---|
| 1 | Soft, mushy clips | The pump macro at f30 has a sharpness of 3.8; the reference's drop macro scores 185 | MAGI-2 on Poyo returns 16:9. We cropped a 608 px column and upscaled it 1.78× |
| 2 | Over-saturated "AI orange" | Mean saturation 73–147 on product and skin shots; the reference is 15–74, and 15–29 on its clean product shots | Warm "sun" prompts on every shot, plus orange-on-orange sets |
| 3 | Milky, hazy macros | Darkest pixel 31–52 on the bead, foam and press shots; the reference's macros reach 0–12 | Generated haze or glow; no true blacks |
| 4 | Faces read as AI portraits | Our skin shots show an eye and a full profile; the reference never shows a full face (cheek, lips and jaw crops only, a closed lid at the edge at most) | Framing |
| 5 | Skin too smooth | No visible pores in flat areas; the reference has wet sheen, pores and peach fuzz | Prompts |
| 6 | CG product look | Perfect gradients and hard stylised sun; the reference uses one big soft source, a real floor reflection and slight lens softness | Light and grade |
| 7 | Impossible physics on the hands shot | Lotion pearls float in front of the fingers | Prompt allowed it |
| 8 | Foam shot reads as soap | Milky bubble foam; the reference's honeycomb is high-contrast and graphic | Concept |

**Not problems:**
- **Cut rhythm and sound:** frame counts and cut points match the reference exactly.
- **Labels:** they held.

**The reference's "real" comes from:**
- real physics in every shot (liquids, skin, light)
- natural depth-of-field fall-off and occasional motion blur
- neutral, cool whites with colour only in the product's liquid
- true blacks in the macros
- partial body crops
- hard cuts on motion with no effects. The one "effect" is the sound: a riser, ticks 2–3 frames ahead of the cut, a sub swell, a suck-out before the impact, a reverb tail.

## v2 changes

- **Stills:** Kling 4.0 Image, 2K, 9:16 (`build_v2.py`), in place of Seedream.
- **Product shots (B1, B2, B8) are directed in Blender first:** `studio/previs/shots/ritual-B*.json`, rendered with `clayframe.py`.
  - The clay frame is a reference image, so camera, lens, size and light are fixed before any spend.
  - B1 and B8 also get an end-of-move frame, which becomes Wan's last frame. The push-in with dutch roll and the cap landing are directed, not guessed.
  - B1's end frame is a crop and roll of the approved still: free, and identical in every detail.
- **Look:**
  - one large softbox, fill card and rim strip
  - pale cool grey-blue paper, glossy acrylic floor
  - restrained colour, true blacks in the macros
  - real lens softness and grain
- **Skin:** partial crops only (cheek and lips, cheekbone and jaw, fingertip and forearm); unretouched skin with pores and peach fuzz.
- **Video:** Wan 3.0 in native 9:16. Each shot gets a 480P draft (16 credits), then one 1080P final (64 credits per 2 s). No cropping.

## Draft review (Wan 480P)

| Shot | Verdict |
|---|---|
| B1 hero | Pass: the push-in and roll land on the Blender end frame |
| B2 pump | Pass: the pearl swells and drips with real physics |
| B5 beads | Pass: subtle glide |
| B7 press | Pass: press and lift, with a real lotion string |
| B10 hands | **Fail:** extra pearls bubble up in the background. The prompt is changed to hand micro-movement only. |

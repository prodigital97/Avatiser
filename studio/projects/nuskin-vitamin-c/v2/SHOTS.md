# Nu Skin Vitamin C, "Wakes on Contact" v2: shot cards (images first, one MAGI-2 render per shot)

**Why v2:** v1 put 11 cuts into one 7 s MAGI generation, driven by a grey Blender animatic. Each shot got about 0.5 s, and the frames kept only 55–96% of the detail in the stills (Laplacian variance, frame vs key still). MAGI also copied the animatic's CG flatness, including a white highlight dot on the cap. v2 changes this:
- one shot per render, 4 s each, with no animatic;
- the approved still is the first reference image;
- one camera move per shot, slow motion for the liquids;
- the best 1.5–2.5 s of each render is selected and conformed in the edit.

**House style (every card):**
- **Camera:** shot on a large-format cinema camera, premium skincare commercial.
- **Light:** hard warm morning sun through a narrow slit from frame left, with a white bounce for fill. The light pattern never moves; the subject moves through it.
- **Grade:** neutral, with a teal and soft gold accent and fine natural grain.
- **Product lock:** the Nu Skin Vitamin C Serum 15 ml airless pump: teal body, frosted overcap, white pump, about 9 cm × 2.8 cm. Label unchanged, never resized.
- **Serum:** a milky-white lightweight lotion.
- **Face lock:** the approved model (A1).
- **Sound:** generate_audio off, because the SFX are designed in post.

| # | Card | Ref 1 (look and first frame) | Ref 2 | Lens and support | Move | Action beats over 4 s | Keep |
|---|---|---|---|---|---|---|---|
| 1 | **Sun Slit**: pack on the teal acrylic cube | K1b | packshot | 85 mm, motion-control arm | Slow arc 15° right + gentle push-in, ease in and out | The sun slit holds; the frosted cap glows; dust motes drift through the beam | 2.0 s |
| 2 | **First Pearl**: pump macro | K2 | packshot | 100 mm macro, slider | Very slow push-in, 1 cm | 0–1 s her fingertip rests; 1–2.5 s presses the pump; 2.5–4 s a milky pearl swells at the nozzle (120 fps slow motion) | 1.5 s |
| 3 | **Dormant**: dry rosette | K3 | – | 100 mm macro, locked off | None | The pearl falls in slow motion and touches the centre of the closed rosette; the first frond twitches | 1.5 s |
| 4 | **Awakening**: unfurl | K3 (start) | K4 (end state) | 100 mm macro, crane | Slow rise and tilt down | Time-lapse feel: the fronds uncurl outward one by one, olive-brown turning fresh green, the serum pooling at the centre; ends matching ref 2 | 2.5 s |
| 5 | **Gold Inside**: emulsion macro | K5 | – | Probe macro | Slow diagonal drift, up and right | Golden oil beads rise and wobble through the backlit milky serum, slow motion | 1.5 s |
| 6 | **Ritual**: cheek press | K7 | A1 face | 85 mm, slider | Slow push-in | 0–1.5 s eyes closed, a breath; 1.5–3 s two fingertips press and lift from the cheekbone (well below the eye); 3–4 s a soft exhale, chin lifts to the sun | 2.0 s |
| 7 | **Awake**: hero | K8b | packshot | 50 mm, low angle, gimbal | Slow low arc left, settles level | 0–1 s eyes on the lens; 1–2.5 s a closed-lip smile builds; the sun flares through the frosted cap; tiny serum pearls float; she holds still, label to camera | 2.5 s |
| 8 | End card (post) | – | – | – | – | Official logo lock-up | 1.5 s |

Runtime is about 14.5 s. Cost: 7 renders × 4 s × $0.068 = $1.90.

# Anna 3-second hooks (Soul 2.0 start frames)

Character: Higgsfield Soul 2.0 "Anna" (soul_id b878eff5-67cd-4f84-8d0a-24146019ff95). Start frames are 9:16 at 2k, 0.12 credits each.
Products in frame are plain unlabelled stand-ins with a scale lock, so each frame can take any client's real pack with a Seedream swap before animation (same flow as hooks 01–03).
The upper third stays clear for the Instagram-style caption (white boxes, black serif; see exact.py).

Each hook is a 3 s opener: one action that lands by about 2 s, then hard cuts into 7 campaign stills on the reference template.

| # | Frame | Caption (overlay, not rendered) | Motion beat for animation (later) |
|---|---|---|---|
| 1 | Store aisle, hand on a pump bottle, glance back over the shoulder | Creating fake campaigns for beauty brands until they hire me | Plucks the bottle and turns it to camera |
| 2 | Bathroom mirror selfie, dropper bottle by the cheek | This brand doesn't know I made their ad yet | Tilts the bottle to the lens, grin breaks |
| 3 | Night desk, laptop glow, wall of pinned campaign prints | No studio. No photographer. Just this. | Swivels the chair round to camera |
| 4 | Jar at the lens, one eye and a smirk behind it | POV: your product, but make it a campaign | Focus pulls from the jar to her face as she lowers it |
| 5 | Bed of PR boxes, tube held up, laughing | Brands send me products. I send back campaigns. | Tosses the tube up and catches it |
| 6 | Store aisle, finger to lips, serum at the chest | Don't tell the brand. | Winks and lifts the bottle into frame |
| 7 | Window light, fingertips pressing serum on the cheekbone | I turned a ₹499 serum into a luxury ad | One press and blend, eyes stay on the lens |
| 8 | Cafe, phone held to camera showing a campaign image | Made this ad without a photoshoot | Turns the phone closer to the lens; screen content swapped in edit |

Animation will go through Kie/ArgoLink at the model minimum (CLAUDE.md), with the edit window written per clip before rendering.

## Round 1 renders (16 Dec 2026)

Jobs: 1 c753e8d0, 2 285f9b63, 3 a8b21f28, 4 ad98da22, 5 644a55e8, 6 c44866d6 (re-roll; first try 12c6f5d7 had the bottle about twice real size), 7 711e8241, 8 24abee59. Spend 1.08 credits.

Notes from review:
- Soul still printed made-up label text on the stand-ins, so the Seedream swap to the client's real pack is required before animation.
- #3: the pinned prints have made-up lettering; swap our own campaign stills onto the wall (or the whole frame) before animating. She looks at the laptop, not the camera, so the swivel to camera has to be the motion beat.
- #8: the phone screen already shows an orange bottle on a white ledge under blue sky, close to Skinbell Real Light; replace the screen with a real campaign still in the edit. The bottle on the table is large (reads as 200 ml) and gets swapped.
- #2 came out as a kiss pout rather than a held-back grin; it still reads as playful.

## Product swaps (Seedream 5.5 on ArgoLink, jobs/anna_swap.json)

| # | Product | Notes |
|---|---|---|
| 1 | Skinbell UltraSmart SPF 50+ | 13 × 3.5 cm in her raised hand |
| 2 | NOAK Sketch Eyeliner | 13 × 1.2 cm pen replaces the dropper by her cheek |
| 3 | GYK HBC jar + Skinbell on the desk | Wall prints replaced with 9 real Fourthwave campaign stills (refs/wall_prints.jpg) |
| 4 | GYK HBC Hydrating Boba Cream | Closed with the white lid, 7 × 6 cm |
| 5 | Olivia Ultra Protect+ SPF 40 tube | Both orange tubes (hand and bed) |
| 6 | Nu Skin Vitamin C Serum | 9 × 2.8 cm in her fist |
| 7 | Skin Miracle Pure Gold Serum | 11 × 3.5 cm at her collarbone |
| 8 | Skinbell on the table | Phone screen now shows Skinbell_RealLight_09-S9-ledge-angle |

Spend $0.216 (ArgoLink balance after: $0.851). Faces, hands and sets held; large label type is correct on all 8. Fine print (net weight lines) is soft at this size, as usual for Seedream; lock with Nano Banana only if a frame is used as a still.

## Hook 05 animated (MAGI-2, jobs/anna_magi_h5.json)

- Start and end frame are both the Olivia swap frame, so the toss lands back on the readable label. 4 s at 1080p, $0.272 (ArgoLink balance after: $0.579). Edit window used: 0–3.0 s (dip, straight-up toss, catch, back to pose by ~2.5 s).
- Caption moved down to y 1470 (over the PR boxes) because her face sits where the reference captions go.
- Deliverables: 3 s hook alone, and a 7.6 s reel = 3 s hook (90 frames) + 7 Olivia Calm at Noon stills at the "hold" template frame counts (18,18,18,22,18,20,24), audio from Dc1jZCbJWj6 starting at 1.481 s so the drop lands on the first cut at 3.0 s.
  `python3 exact.py hold anna_h5_toss.mp4 0.0 IMAGES full_Dc1j.wav OUT.mp4 --opener-frames 90 --audio-ss 1.481 --text "Brands send me products.|I send back campaigns." --text-y 1470 --stills S02-hidden,S03-label-macro,S10-squeeze,S05-oil-petal,S08-tilt-float,S06-cream-knife,S01`

## Hook 05 v2: push to lens (jobs/anna_h5_end.json, jobs/anna_magi_h5_push.json)

Feedback on v1: her expression looked stuck, and the user asked for a different movement. Cause: start and end frame were the same open-mouth laugh, so MAGI held that face.
- A new Seedream end frame (anna_h5_end_push.png): leaning in, tube pushed toward the lens, closed-mouth grin and a wink ($0.0255).
- MAGI-2, 4 s, with a beat-by-beat performance prompt: the laugh settles and she blinks (0–0.6 s), eyebrows lift and she mouths "look at this" (0.6–1.4 s), pushes the tube toward the lens (1.4–2.2 s), winks (2.2–2.6 s), holds (to 4 s). $0.272. Edit window 0–3.0 s.
- Result: expression changes through laugh, smile, mouthing, wink; the label stays readable through the push; no morphing. Caption at y 1530, below the pushed tube.
- ArgoLink balance after: $0.281.

## Hook 05 on Muse Video 2 (jobs/anna_muse_h5.json, 19 Dec 2026)

Container was reset, so the start frame was re-made from frame 0 of the MAGI-2 v2 clip (re-downloaded from ArgoLink, request 33faab8e). Muse takes a start frame only (end_image is rejected), so the end pose was written into the prompt. 4 s, 720p, 24 fps, $0.0302.
- Good: lively face (laugh, "look at this", big smile), smooth push to the lens, tube label large and readable, identity close.
- Weaker than MAGI-2: 720p; the "wink" came out as a two-eye squint; the small label line reads "With Chamomile Extract" instead of "With Chamomile & Licorice" (no end frame to pin the label); the tube ends very close to the lens.

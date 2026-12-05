# Reference: macro skincare spec ad (Instagram reel DHJTxuigEVj)

An AI spec commercial for a serum brand, made with Midjourney stills animated in Kling. It is 5.83 s long at 30 fps, 720×1280, with stereo audio.

The breakdown below comes from per-frame differences, a full tile of every frame, and a 33 ms audio analysis (loudness, spectral centroid, low/high band share, onsets).

## Shots (frame numbers at 30 fps)

| # | Frames | Length | Picture | Camera |
|---|---|---|---|---|
| 1 | 0–22 | 0.77 s | Hero bottle on a glossy white surface, icy blue-grey backdrop | Push-in, accelerating (frame diff 3→7), camera arcs to reveal the label and rolls into a dutch tilt |
| 2 | 23–40 | 0.60 s | Macro: a drop swells on a pipette over the open bottle neck, pure white | Locked off; the drop never falls (tension) |
| 3 | 41–47 | 0.23 s | Extreme macro: fingertip rubbing foam into skin | Handheld-feel macro |
| 4 | 48–56 | 0.30 s | Face profile, eyes closed, fingertip peeling a mask | Static |
| 5 | 57–72 | 0.53 s | Macro amber droplets on an orange gradient, diagonal | Fast drift (frame diff ≈19, the highest in the film) |
| 6 | 73–92 | 0.67 s | Macro foam honeycomb, red-orange on pink | Slow drift |
| 7 | 93–106 | 0.47 s | Fingertip pressing into a pool of red serum | Static |
| 8 | 107–117 | 0.37 s | Hero wide again on white; the pipette enters from the top right | Static, motion in frame |
| 9 | 118–122 | 0.17 s | Macro: a drop on the pipette touches a water surface, ripple | Fast move |
| 10 | 123–158 | 1.20 s | Hands hold a second product, tilted; gel-bubble background, red drops falling | Slow push |
| 11 | 159–174 | 0.53 s | White card, black wordmark | Perfectly static (frame diff 0) |

## What makes the style

- **Hard cuts only.** No dissolves or whips: every cut is a single-frame jump. The flow comes from **shape matches** (a round drop recurs in shots 2, 5, 6, 7, 9 and 10) and **cutting on motion**.
- **Rhythm.** The average shot is 0.53 s. It starts on a 0.77 s hero, speeds up in the middle (0.23, 0.30 and 0.17 s flashes), then holds 1.2 s on the last product shot before the card.
- **Two looks alternate.** Clean, high-key, clinical product beats (shots 1, 2, 8, 9, 11) alternate with warm, saturated sensory macros (3–7, 10). The product's own colour runs through almost every frame; the backdrop is its cool complement.
- **No supers** apart from the end wordmark, on white, static, silent at the tail.

## Sound (sound design only: no beat grid, no melody)

| Time | Sound | Evidence |
|---|---|---|
| 0–0.63 s | Riser under the push-in | −23 → −13 dB; centroid climbs 900 → 1,800 Hz |
| 0.66 s | Bright transient **3 frames before the cut** (J-cut) | 69% of the energy above 2 kHz; spectral flux spike |
| 0.77–1.4 s | Glassy liquid texture with droplet ticks at 0.79, 0.89 and 1.09 s | Centroid about 3 kHz |
| 1.4–1.6 s | Soft wet squish (skin), the quietest moment | −25 dB |
| 1.65–3.0 s | **Sub swell** under the warm macros, with bloops at 2.04, 2.18 and 2.34 s and pops at 2.57, 2.67 and 2.74 s | −11 dB, centroid 600–1,000 Hz, 60% of the energy below 200 Hz |
| 3.0–3.45 s | Rising squelch (the press), with a click at 3.43 s | |
| 3.76 s | Bright tick | Centroid 4.2 kHz |
| 4.19–4.27 s | **Suck-out silence** just before the impact | −27 dB |
| 4.29 s | Drop impact | 80% of the energy above 2 kHz |
| 4.35–5.2 s | Low rumble plus sparkle, with a hit at 4.55 s | |
| 5.24 / 5.31 s | Chime and whoosh **2 frames before the logo** | |
| 5.47–5.83 s | Reverb tail into silence over the card | −16 → −78 dB |

Overall level: −16 dB RMS, peaks near −1 dBFS.

## How it maps onto SkinBell UltraSmart ("Sun Ritual")

The flow is kept and the content changed. A sunscreen's truths are the white lotion, the translucent orange pack, the sun, a light texture and no white cast. The motif changes from the "red drop" to a "pearl of white lotion". The backdrop changes from icy blue to sky blue, which is the complement of orange and fits sun care.

| Ref | Ours |
|---|---|
| 1 Hero push and orbit | A1: UltraSmart on glossy white, pale sky-blue backdrop, push-in plus dutch tilt |
| 2 Drop on pipette | A2: pearl of lotion swelling at the airless pump nozzle |
| 3 Foam on skin | A3: fingertip sweeps lotion, which thins to a sheer film |
| 4 Mask peel | A4: profile in warm sun, eyes closed; blended lotion has vanished (approved claim: no white cast) |
| 5 Amber droplets | A5: lotion pearls and droplets on an amber-to-peach diagonal, backlit by low sun |
| 6 Foam honeycomb | A6: airy whipped lotion lattice glowing amber (a light-texture cue) |
| 7 Press into serum | A7: fingertip press into a dollop of lotion on a sunlit forearm |
| 8 Wide hero, pipette enters | A8: wide hero on sky blue, the overcap floats in from the top right |
| 9 Drop touches water | A9: pearl from the nozzle meets a fingertip |
| 10 Hands with a second product | A10: hands tilt UltraSmart, sunlit swirled lotion behind, pearls falling |
| 11 Logo card | SkinBell wordmark on white (placeholder until the logo file is supplied) |

- **Sound:** the same cue structure, synthesised with `studio/tools/sfx_design.py` from `sound_cues.json`.
- **Picture:** stills from Seedream (`build_jobs.py stills`). Seven shots get MAGI-2 motion (`build_jobs.py clips`, on Poyo). A3, A4 and A9 stay stills with a virtual push.
- **Edit:** the `SunRitual` composition in `studio/reel/src/RealOrAI.tsx`.

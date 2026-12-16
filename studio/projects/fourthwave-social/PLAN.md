# Fourthwave social: hook reels

Hook-led reels for Fourthwave Studio's own Instagram. Each one opens on a real-feeling moment, then cuts to the campaign
we made, then ends on the Fourthwave card. The format comes from two reference reels (DeugeM6JHQJ, Defdb3eIoWN): about
2 s of handheld in-store pickup under a caption, then 6–7 campaign stills cut on a ~0.55 s pulse. We use the concept,
not their footage, captions or products.

## Hook 01: "Found it in-store. Gave it a campaign." (NOAK Sketch Eyeliner), test, 15 Dec 2026

**Output:** `Fourthwave-Hook01-InStore-NOAK.mp4`. Specs: 1080x1920, 30 fps, 7.4 s, -14.6 LUFS.

| Time | Beat | Source |
|---|---|---|
| 0.0–2.3 s | Phone-POV hand pinches a NOAK pen out of a tester stand and lifts it to camera. Caption "Found it *in-store.*" | MAGI-2 clip, window 0.2–2.5 s |
| 2.3–5.6 s | 6 approved NOAK stills × 0.55 s (hero, tip macro, tilt-float, draw, eye macro, mist portrait), slow push-in. Caption "Gave it a *campaign.*" | NOAK campaign (Dec 2026) |
| 5.6–7.4 s | End card: stacked logo, "Studio-grade beauty content, *without the studio.*", "Get this for your brand", WhatsApp +91 84510 77267 | Fourthwave theme (Cosmoprof film) |

**Sound:**
- NOAK music bed at -15 dB.
- Pen click as it frees from the stand (0.55 s).
- whoosh2 and hit into the montage.
- Shutter on each still cut.
- Logo sting on the end card.
- All effects are earshot renders from the SFX sampler.

### Pipeline and what each step did

1. **Soul 2.0 (Higgsfield, `soul_2`, 9:16, 2k).**
   - Rendered 4 frames: 2 start, 2 end. The pen is a stand-in described physically, with no label.
   - Job ids:
     - start_a `6ea44b25-f0f3-4aff-883a-9bbcede08006` (used)
     - start_b `98d99958-a900-4d48-9134-d51b2f1c0ce9`
     - end_a `9506a762-3e73-4419-bc0d-8cae68fc107e`
     - end_b `35789b8c-bfd5-468f-8981-49fdf1241a39`
   - All four look like real phone photos. Each one invents a different store, though, so two Soul frames can't serve as
     start and end frames of one clip. Only start_a was used.
   - Higgsfield "cinema" was not used: CLAUDE.md limits Higgsfield to Soul 2.0.
2. **Seedream 5.5 swap (ArgoLink).** `jobs/jobs_swap.json`: @image_1 start_a, @image_2 the 3-panel NOAK sheet.
   - All four stand-ins became the real pen in one pass.
   - The NOAK wordmark, looping motif, thin black bands and SKETCH EYELINER are correct.
   - The hand, store, light and grain are kept.
   - No Nano Banana lock was needed.
3. **End frame from the swapped start (Seedream 5.5).**
   - `jobs/jobs_end.json`, framed as "the same moment later", only lifted the pen about 1 cm. Rejected.
   - `jobs/jobs_end2.json` describes the full new composition instead (pen lifted to camera, 3 pens left in the stand,
     same store as @image_1). This worked, with the label crisp.
   - Lesson: for a start→end pair, build the end frame from the swapped start rather than from a second Soul render.
     Write it as a whole new composition, or Seedream barely moves anything.
4. **MAGI-2 (ArgoLink), 1080p, 9:16, 4 s (the minimum).** Start and end frames as reference images.
   - Planned edit window 0.3–2.7 s; used 0.2–2.5 s.
   - Job `00c9f172-c529-4486-8612-2103bea991f7`, 813 s to render.
   - Motion: pinch, lift, slight phone tilt, hold. The label stays readable through the lift, with no morphing or
     extra pens.
5. **Edit.** `hook.py` (captions, montage, end card, SFX mix).
   - No grade on the opener on purpose: the raw phone look against the polished stills is the hook.

```
python3 hook.py CLIP STILLS_DIR BRAND_DIR SFX_DIR MUSIC OUT_DIR --in 0.2 --out 2.5
```

### Cost

| Step | Spend |
|---|---|
| Soul 2.0, 4 frames | 0.48 credits (Higgsfield 87.22 → 86.74) |
| Seedream 5.5, 3 edits | $0.0765 |
| MAGI-2, 4 s at 1080p | $0.272 |
| **Total** | **$0.35 ArgoLink + 0.48 credits** (ArgoLink $2.68 → $2.33) |

The full spend is in `ledger.csv`.

### Repeat for another product (about $0.33 + 0.24 credits)

1. Render 2 Soul start frames with a physical stand-in.
2. Pick one, then run 1 Seedream swap.
3. Run 1 Seedream end frame, written as a new composition.
4. Render 1 MAGI-2 clip at 4 s.
5. Re-run `hook.py` with that brand's approved stills.

## Next hooks

1. **"They sent us one photo."** A WhatsApp-style chat screenshot with one flat phone photo of a product, then
   whip-cuts into the campaign stills and film. Sells the speed and the low input.
2. **"Shelf vs. shoot" split.** The store pickup clip on the left half and the matching campaign still on the right, swapping
   every 0.55 s. Same Soul → Seedream → MAGI opener, no extra generation beyond the opener.
3. **"Which one is real?"** Two near-identical frames (a Soul phone photo and our campaign still) with a poll sticker,
   then the reveal. Built for comments and shares; reuses existing stills.

## v2: pen scale fix (15 Dec)

The client flagged that the pen looked too long in the Soul frame: about 17–18 cm against the hand, when the real
pen is about 13–14 cm.
- **Cause:** the Soul prompt said "like a slim fine-liner", which made the pens long and thin. The swap prompt then
  said "about as long as the hand from wrist to fingertip", which is wrong for this pen and locked the error in.
- **Fix:** tie the size to the hand. "About 13 cm long and 1.2 cm thick, about eleven times as long as it is wide, a
  little longer than her index finger and clearly shorter than her hand from wrist to fingertip; standing in the
  stand, the pen top reaches about her middle knuckles."
- **Soul 2.0:** 2 new start frames, `cd917105-6a16-4ae3-9398-46e9af0c547c` (used) and
  `576faa34-ba6f-460b-a581-dd73b03831cd`. 0.24 credits (86.74 → 86.50).
- **Seedream 5.5:** `jobs/jobs_swap_v2.json` and `jobs/jobs_end3.json`, $0.051. Both worked first try.
- **MAGI-2:** `jobs/jobs_magi_v2.json`, 4 s, job `89939e46-1398-40cd-aa03-cbf256c9fe4f`, $0.272, 816 s. Edit
  window 0.5–2.6 s; the first 0.5 s is a slow hand drift.
- **Output:** `Fourthwave-Hook01-InStore-NOAK-v2.mp4`, 7.1 s, -14.8 LUFS, peak -0.2 dBFS. ArgoLink balance now
  $2.01.
- **Rule for future prompts:** never call a product "slim"; give its length against the hand and its
  length-to-width ratio.

## v3: house hook music (16 Dec)

The client asked for the music from the two hook reference reels on this and all later hooks.
- **Same track:** DeugeM6JHQJ and Defdb3eIoWN use the same track (waveform correlation 0.99). DeugeM6JHQJ starts
  0.533 s further into the song.
- **Bed:** `fw_hook_bed.wav` (7.12 s), made by stitching the two. It isn't committed, because it's a third-party
  track; rebuild it from the reference downloads:
  ```
  ffmpeg -i Defdb3eIoWN.mp4 -vn -ac 2 -ar 48000 B.wav; ffmpeg -i DeugeM6JHQJ.mp4 -vn -ac 2 -ar 48000 A.wav
  ffmpeg -i B.wav -ss 6.272 -i A.wav -filter_complex "[0:a]atrim=0:6.805[a];[1:a]asetpts=PTS-STARTPTS[b];[a][b]acrossfade=d=0.03" fw_hook_bed.wav
  ```
- **Tempo:** 112.5 BPM, so the beat is 0.533 s. The first beat is at 0.11 s and the drop at about 2.78 s.
- **Cut to the beat:** a 2.243 s opener, 6 stills at 0.533 s, and the end card on the beat at 5.44 s.
- **House settings for every hook from now on:**
  ```
  python3 hook.py CLIP STILLS_DIR BRAND_DIR SFX_DIR fw_hook_bed.wav OUT --in <t> --out <t+2.243> \
    --pulse 0.5333 --music-db -1 --fx-db -7 --stills-list a,b,c,d,e,f --name <file>.mp4
  ```
  Then apply -2.2 dB to land at about -14 LUFS, as the references do.
- **Posting:** this is someone else's track. On Instagram, add it from the in-app audio library if it's listed there,
  or post knowing Meta may mute or limit the reel. For paid ads, swap in a licensed track.
- **Output:** `Fourthwave-Hook01-InStore-NOAK-v3.mp4`, 7.12 s, -14.1 LUFS.

## v4: reference hook text, no text on the stills (16 Dec)

- **Hook text:** "Creating fake campaigns / for beauty brands until they / hire me", copied from the reference reel. Black
  condensed serif (Caladea, squeezed to 90% width) on white rounded boxes, one box per line, centred at y 290 so it
  sits above the product.
- **Stills:** no text on the campaign stills.
- **House command for every hook from now on:** the v3 command plus
  `--hook-text "Creating fake campaigns|for beauty brands until they|hire me" --hook-y 290 --no-montage-text`.
- **Output:** `Fourthwave-Hook01-InStore-NOAK-v4.mp4`, -14 LUFS.

## Hooks 02a, 02b and 03: Skinbell ×2 and Nu Skin (16 Dec)

Same pipeline and house style as Hook 01 v4. Before each Soul render, the scale lock gives the product's size against
the hand. After each render, the frames were checked by eye and any that failed were rejected before the swap.

| | Skinbell UltraSmart SPF 50+ (50 g airless pump) | Nu Skin Vitamin C Serum (15 ml airless pump) |
|---|---|---|
| True size | about 13 × 3.5 cm | about 9 × 2.8 cm |
| Reference | crop of skinbell.in `2026/08/1-7.jpg` | `nu/camp/refs/pack.png` |
| Soul 2.0 | `47b2ca79-d68c-49a8-8184-7cb902d2c313` used; `170a5c19-…` rejected (bottles squat and wide) | `47741203-c0fe-4042-8861-282a80bc2c98` used; `42de8458-…` rejected (bottles as big as the hand) |
| Seedream swap and end frame | `jobs/hooks_swap_sb_nu.json`, `jobs/hooks_end_sb_nu.json`; label correct, scale held | same |
| MAGI-2, 4 s | `c9f9e94c-d6e8-4909-b662-91d248cda4e9`, window 0.4–2.643 s | `4626d851-9a6b-4144-b075-ab2ad6d21b71`, window 0.5–2.743 s |
| Montage | 02a Real Light: S4, S2, S7, S5, S3, S9. 02b Summer Scoop: C1, C5, C4, C2, C8, C9 | Film keys K1b, K2, K4, K5, K7, K8b (the story images were skipped because they carry text) |

- **Skinbell:** one opener feeds both campaign reels.
- **Cost:** 0.48 Higgsfield credits plus $0.646 ArgoLink (4 Seedream edits and 2 MAGI-2 clips). ArgoLink balance is
  now $1.365.
- **Outputs:**
  - `Fourthwave-Hook02a-InStore-Skinbell-RealLight.mp4`
  - `Fourthwave-Hook02b-InStore-Skinbell-SummerScoop.mp4`
  - `Fourthwave-Hook03-InStore-NuSkin.mp4`
  - Each is 7.1 s at -14.1 LUFS.

## Long cuts, 13.4 s (16 Dec)

The client asked for longer reels with more images. Summer Scoop is now product-only (the model shot C2-wink is out),
and the audio stays synced.
- **Music loop:**
  - `fw_hook_bed_long.wav` is the 7.12 s bed with the post-drop section, 2.777–7.043 s, repeated.
  - That section is 8 beats, one full four-chord cycle (B, G, E, D by chroma), so it loops cleanly.
  - Each seam uses a 6 ms equal-power crossfade.
  - Loops restart at 7.043, 11.31 and 15.577 s.
- **Timeline:**
  - Opener: 2.777 s, so the first still lands on the drop.
  - Montage: 16 beats (8.533 s), 13 stills. Hero stills hold for 2 beats (`name:2` in `--stills-list`).
  - End card: 4 beats from 11.31 s, the bar where the loop restarts. Total 13.44 s.
- **hook.py:**
  - Places every cut on the frame nearest its beat time, so errors never accumulate.
  - Takes `name:beats`, absolute paths in `--stills-list`, and `--end-dur`.
- **Sync check on 02b:** scene-cut times against measured beat onsets were within ±13 ms. The drop cut was -31 ms,
  under one frame.
- **Stills:**
  - 02b Summer Scoop: C1:2, C5, C3, C4, C6c swatch, C7, Sun Ritual B2 pump, C8:2, B6 ribbon, C6a swirl, B5 beads,
    A8 cap, C9:2. Product only.
  - 02a Real Light: S4, S2:2, Sun Clock A, S7, Sun Clock B, S5:2, Sun Clock C, S8, Sun Clock D (after), S1, S3,
    Sun Clock E, S9:2.
  - 03 Nu Skin: K1b:2, K2, S1, K3, K4:2, K5, S2, K6, ecom 09 flatlay, K7, S4, ecom 08 hero, K8b:2. Feed and story
    images were left out because they carry text.
- **Spend:** none on generation; the edit only.
- **Outputs:** `*-long.mp4`, -14.3 LUFS, peak -3.5 dBFS.
- **House command:**
  ```
  python3 hook.py CLIP STILLS BRAND SFX fw_hook_bed_long.wav OUT --in <t> --out <t+2.777> --pulse 0.53333 \
    --music-db -1 --fx-db -7 --end-dur 2.1333 --hook-text "Creating fake campaigns|for beauty brands until they|hire me" \
    --hook-y 290 --no-montage-text --stills-list "a:2,b,c,...(16 beats)" --name <file>.mp4
  ```
  Then apply -2.2 dB.

## Full-track cuts, 9.4 s, no repeated audio (16 Dec): the current house version

The client asked for the complete reference audio with no looping.
- **Source:** every downloaded reel was cross-correlated against DeugeM6JHQJ. The same track appears in DeugeM6JHQJ
  (6.6 s), Defdb3eIoWN (6.8 s), DeNGL4uoH-Y (7.8 s) and Dc1jZCbJWj6 (9.41 s, correlation 0.99). Dc1jZCbJWj6 has the
  longest complete stretch. The union of all four adds only 0.08 s, so the bed is Dc1jZCbJWj6's audio, whole and
  untouched: `full_Dc1j.wav`, 9.405 s. It isn't committed because it's a third-party track; extract it with
  `ffmpeg -i Dc1jZCbJWj6.mp4 -vn -ac 2 -ar 48000 full_Dc1j.wav`.
- **Beat grid:** 0.215 + k × 0.53333 s. The drop is at k8, 4.481 s.
- **Timeline:**
  - Opener 0–2.348 s (k4).
  - 4 stills at 1 beat each, up to the drop.
  - A hero still on the drop.
  - 6 stills at half a beat each, matching the post-drop 16ths.
  - A 2-beat hero.
  - End card 7.681–9.405 s, ending with the track.
- **Sync check:** scene cuts against measured onsets were all within 25 ms (video leading), under one frame.
- **Stills:**
  - 02b Summer Scoop: C1, C5, C3, C4 | C8 | C7, C6c, B2, B6, C6a, B5 (half beats) | C9:2. Product only.
  - 02a Real Light: S4, Sun Clock A, S7, Sun Clock C | S2 | S8, Sun Clock B, S5, S1, Sun Clock D, S3 (half beats) |
    S9:2.
  - 03 Nu Skin: K1b, K2, S1, K3 | K4 | K5, S2, K6, ecom 09, K7, S4 (half beats) | K8b:2.
- **House command:**
  ```
  hook.py CLIP STILLS BRAND SFX full_Dc1j.wav OUT --in <t> --out <t+2.348> --pulse 0.53333 --music-db -1 --fx-db -7 \
    --end-dur 1.7245 --hook-text "Creating fake campaigns|for beauty brands until they|hire me" --hook-y 290 \
    --no-montage-text --stills-list "<4×1 beat>,<drop hero>,<6×:0.5>,<hero:2>"
  ```
  Then apply -2.2 dB.
- **Outputs:** `*-full.mp4`, -13.9 LUFS.

## Exact rebuilds on the reference template (exact.py)

Measured from the two reference reels (30 fps, ffmpeg scene cuts, frame-exact):
- **Defdb3eIoWN ("pickup", shelf pickup):** 203 frames / 6.767 s. Opener 71 frames, then 7 stills of 18,18,18,22,18,20,18 frames. Cuts at 2.367, 2.967, 3.567, 4.167, 4.900, 5.500, 6.167 s.
- **DeugeM6JHQJ ("hold", product already in hand):** 198 frames / 6.600 s. Opener 60 frames, then 7 stills of 18,18,18,22,18,20,24 frames. Cuts at 2.000, 2.600, 3.200, 3.800, 4.533, 5.133, 5.800 s.
- Both: 8 shots, hard cuts, static stills (no push-in), hook text over the opener only (white boxes about 25–37% down), no end card, and the reel's own audio as the only sound. The cuts follow a ~0.6 s grid, not the 0.533 s beat.

Builds (stills product-only for Summer Scoop):
- 02a Skinbell Real Light: pickup template, sb_pickup from 0.0 s, Defdb audio.
- 02b Skinbell Summer Scoop: hold template, sb_pickup from 1.5 s, Deuge audio.
- 03 Nu Skin: pickup template, nu_pickup from 0.3 s, Defdb audio.

Verified: frame counts 203/198/203; every cut on the reference frame; audio correlation with the reference 0.9998; −14.1 LUFS.

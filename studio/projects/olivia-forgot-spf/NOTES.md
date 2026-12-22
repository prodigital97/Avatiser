# Olivia × BBD Vadodara 2027: "Forgot Something?" (sunscreen)

Reference: instagram.com/reel/DdWJTvMMOsu (thezeestudio_ai, 9.6 s). Story structure only; own model, room, music and sound.
Moved here from bluesky-one-nail-short at the client's request (an Olivia product suits it better); shot timings and reference palettes are in that project's NOTES.md.

Product: Ultra Protect++ Sunscreen SPF 50 (12 × 4.5 cm, turquoise tube, burnt-orange cap). Why: it is the thing you remember only after leaving home; the cap echoes the coral outfit.
Story: ready at the mirror, tube on the ledge → takes her bag and leaves, tube stays → lift opens, calm → "Oh no… sunscreen!" (music cuts) → door slams open, she grabs the tube → card, visit Olivia at Vadodara 2027.

Method (client's request): Soul 2.0 first with the reference reel's measured HEX palette, then Seedream 5.5 to lock the real label.
- Soul `open_s1`: good face, top too red, palette overlap with the reference 44%.
- Soul `open_s2`: lightness 45 vs 46, overlap 57% (rejected Bluesky frame: 27, 40%). Base for the lock. Flaws fixed in the lock: greenish eyes, grey earring, looping strand, tube too big.
Do not add lightening or tan-removal claims.
- Seedream `lock_open` ($0.0255): label exact, colours held (lightness 47, overlap 56%), eyes, earring and strand fixed. The tube kept its old size (almost face height) despite the scale lock; next edit: smaller, muted, softer. Sent to the client for approval of the look and the model.
Next after approval: Soul bases for leaving, lift and return, then Seedream with `lock_open` as the face and outfit reference; 4 Muse clips; voice, music, sound; end card.

## Start frames (four, about $0.13 for the round)
`open_v2`, `leave`, `lift`, `back` = Soul base + Seedream lock, then `start_frames.py WORK` (free): square corners, ledge mark removed, same coral linen in all shots, tighter lift, opening tube muted.
Seedream's text check refused the long "seen from behind" recast twice (not charged); a tube-only edit with the wording that passed for the opening shot worked. `back` was built on the `leave` room, so both share one set.
Order in WORK: soul/ → lock/ → start/.
Next, after approval: Muse 4 s clips with these edit windows: open 0.3–1.9, leave 0.3–2.7, lift 0.2–3.7 (calm, realises, "Oh no… sunscreen!"), back 0.2–2.2.

## Reel v1 (13.0 s, 1080x1920, 30 fps, about -13.5 LUFS, peak -1.5 dBFS)
`python3 build.py WORK OUT.mp4` (picture and sound), `--mix-only` for sound only (`mix.py`).
- Clips: 4 Muse Video 2, sound: 1 music take + 1 effects sheet (Seed Audio 1.5). `audio/*.m4a` are copies of the takes.
- `back` came back 10 s long for a 4 s request (billed as 4 s); the grab is at 3.9-6 s, so the edit cuts from the run to a punch-in on the hand.
- Lift: Muse's own voice, unshifted. First half second at half speed for a longer calm beat; doors are drawn in code; music stops at 5.15 s.
- Outfit pulled to one coral in LAB (`LOOK`), `back` lifted in brightness.
- Known weak points: her look in the lift is more cross than dismayed; nails pink in the mirror shot, red in the grab; looser hair and drop earrings in the lift.
- Event date, venue and stall number still to be confirmed by the client.
Media handed to the owner on 22 Dec 2026 as a local "Avatiser Content" folder (category > brand > style, with a style tracker); clip ids are in assets.json.

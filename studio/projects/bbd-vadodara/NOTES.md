# BBD Vadodara 2027: event promo reel

Brief: recreate the Pinterest reference reel (Lidav Beauty salon promo, https://pin.it/2HBV2ONjN) for
**IKONIC Professional presents BBD Beauty Business Days, Vadodara 2027** (42nd edition, 6 & 7 Jan 2027,
10 AM–6 PM, Regenta Inn by Royal Orchid Hotels, Sayajiganj; free registration & entry).
Pipeline asked for: Soul 2.0 (Higgsfield) → Nano Banana 2.1 / Seedream on ArgoLink for real logos → Muse Video 2 on ArgoLink.

## Reference structure (430 frames @ 30 fps = 14.33 s)
- 0–80: opener, hand holds a phone with an incoming call, finger answers.
- 80–327: 16 montage shots, cuts at 80, 94, 111, 126, 142, 158, 173, 189, 205, 220, 236, 252, 267, 283, 299, 314, 327.
- 327–430: end card (logo + details), fades out.

## Shots (Soul 2.0 job → logo edit → Muse clip)
| # | Shot | Soul job | Logo / text edit (nano-banana-2.1) | Muse edit window |
|---|------|----------|------------------------------------|------------------|
| 0 | Phone incoming call | 57508958 | caller "BBD Vadodara", BBD contact photo | hold 0.5 s + 0–2.17 s (tap at 1.83 s) |
| 1 | Feature wall | 6aa9a299 | BBD logo on the lit wall | 0.8 s + 14 f |
| 2 | Brush bouquet | 7f8fb7a6 | — | 0.6 s + 17 f |
| 3 | Masala chai pour | 8c5e64c0 | — | 0.8 s + 15 f |
| 4 | Excited visitor | b8118928 | BBD tote + "BBD VADODARA" badge, signage cleaned | 0.5 s + 16 f |
| 5 | Hair demo | f9493450 | GYK PROFESSIONAL wall (2nd pass: moved above head) | 0.8 s + 16 f |
| 6 | Nail art | 3633f63f | BLUESKY "Dare to be you" | 0.6 s + 15 f |
| 7 | Facial mask | 49955a3c | — | 0.6 s + 16 f |
| 8 | Makeup demo | 6895e27b | badge "BBD VADODARA" | 0.6 s + 16 f |
| 9 | Brow mapping | c2e95e66 | — | 0.6 s + 15 f |
| 10 | Lash extension | 57b26414 | lash-tile text removed | 0.6 s + 16 f |
| 11 | Chai cheers | f5afea6a | — | 0.5 s + 16 f |
| 12 | Blow-dry | 10dd15fc | dryer text removed | 0.5 s + 15 f |
| 13 | Skincare stall | 90e6ef40 | Olivia header | 0.8 s + 16 f |
| 14 | Handshake | 82745203 | BBD banner, signage cleaned | 0.6 s + 16 f |
| 15 | Ballroom wide | 9a423903 | two BBD "VADODARA 2027" banners | 0.8 s + 15 f |
| 16 | Hair-tools stall | 42e2302b | IKONIC PROFESSIONAL header | 0.6 s + 13 f |

Muse Video 2 clips: 4 s each (model minimum), 720p, start frame only; upscaled to 1080×1920 in the edit.

## End card
Built in code (`build.py`) from crops of the client's own poster, so every logo, date, number, address and the QR
code are exact: IKONIC presents BBD, tagline, Vadodara 2027, dates/time, venue, 75+ brands, free entry, QR,
WhatsApp/stall numbers, web/IG/email, partner strip (Olivia, GYK, Bluesky, ABTC, Beautiful Hearts Fund, B&WSSC, AGBSA).

## Music
Seed Audio 1.5 (original, not the reference track): ringtone 0–2.6 s, beat drop at 2.62 s, ~124 BPM Indian-fusion
pop, fade by 14 s. v2 used, nudged +50 ms so the drop lands on the first cut (2.667 s). Mastered to about −14 LUFS.

## Rebuild
```
python3 -I studio/projects/bbd-vadodara/build.py WORK_DIR OUT.mp4 [--music music_v2.wav] [--music-offset 0.05]
```
Job files: `jobs/bbd_logos_{a,b,c}.json`, `jobs/bbd_muse.json` (paths use `$SCRATCH`). Brand photos, the poster
and audio are not committed.

## Spend
Higgsfield: 17 Soul 2.0 frames = 2.04 credits. ArgoLink: 13 logo edits $0.26 + 17 Muse clips $0.51 + music $0.06 = $0.83.

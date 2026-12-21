# Bluesky × BBD Vadodara 2027: exhibitor announcement

Client reference: a 12.1 s AI reel (tower of bottles → splash burst → stall reveal → brush close-up →
nails admired → black-and-gold "Official Nail Care Partner" poster). Recreated beat for beat with
Bluesky's real products from blueskygelindia.com (Sapphire Serenity GGM05, Blazing Ruby RRC06, cat-eye gel polish).

Output: 12.8 s, 1080×1920, 30 fps, 384 frames, about −14 LUFS. 9:16 only.

| Frames | Beat | Source |
|---|---|---|
| 0–75 | Bottle tower, blue gel drips, fingertip taps, burst into gel splashes (burst on the 1.52 s impact) | nano-banana-2.1 `b_hero` (real bottle refs) → Muse 4 s, window 0.35–2.85 s |
| 75–134 | Punch through the splashes; stall revealed, client gasps | Soul 0ee1fdb7 → nano-banana `e_stall` (Bluesky header, counter, apron, bottles) → `e_stall_splash` → Muse 4 s, 0.3–2.27 s |
| 134–164 | Brush lays sapphire cat-eye gel | Soul 299d7b43 → nano-banana `e_close` (real Sapphire Serenity bottle, black apron) → Muse 4 s, 0.5–1.5 s |
| 164–200 | Client turns her hand to camera; blue glitter swirl wipe 186–200 | Soul c36e1987 → nano-banana `e_admire` → Muse 4 s, 0.25–1.45 s |
| 200–384 | Poster: BBD logo (white, keyed from the event poster), 42nd Edition badge, OFFICIAL NAIL CARE PARTNER, Bluesky lockup, BBD VADODARA 2027, product podium, date/time, venue, free entry, website/IG/WhatsApp | code; `b_logo` hi-res redraw of the site logo, `b_products` podium shot |

Soul ignored "no readable text" (junk lettering on header, bottles, counter); all of it was replaced in the
nano-banana pass. Music: Seed Audio 1.5 take 2 (`audio/music_v2.m4a`): impact 1.52 s, cuts 2.50 / 4.47 / 5.46 s,
break 6.0–6.6 s, poster hit 6.68 s.

## Rebuild
```
python3 -I studio/tools/recover_assets.py studio/projects/bluesky-bbd/assets.json WORK --poster <BBD poster PDF>
# end-card images: copy edits/b_logo.png + edits/b_products.png into WORK/edits, or re-run jobs/bluesky_assets.json
python3 -I studio/projects/bluesky-bbd/build.py WORK OUT.mp4
```

## Spend
Higgsfield 0.36 credits (3 Soul 2.0 frames). ArgoLink: 7 nano-banana edits $0.14 + 4 Muse 4 s clips $0.12 +
2 music takes about $0.05 = about $0.31.

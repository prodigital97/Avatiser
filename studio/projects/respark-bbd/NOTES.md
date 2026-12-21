# ReSpark × BBD Vadodara 2027: exhibitor announcement

ReSpark (https://respark.in), salon & spa management software, exhibiting at IKONIC Professional presents
BBD Beauty Business Days, Vadodara 2027 (6 & 7 Jan 2027, Regenta Inn by Royal Orchid Hotels, Sayajiganj).
Brand: red #EC2527, charcoal, white; logo `Respark_new_logo.png` from the site; tagline "Digitizing Salons, Spas & Clinics".
Stall number and any show offer are not known yet: the end card says "VISIT THE RESPARK STALL";
rebuild with `--stall "Stall No. X"` once known.

## v2 cut (14.6 s, 437 frames) — current
hook 0–35 · stall 35–77 · Online Appointments 77–105 · POS Billing 105–133 · WhatsApp Marketing 133–168 ·
Digital Catalog 168–197 · Membership & Loyalty 197–225 · Inventory 225–253 · Trusted-by wall (12 client logos + 4.8 Google
badge from respark.in) 253–309 · end card 309–437. Music: Seed Audio v4 (128 BPM; impact 1.16 s, drops 5.61 s / 9.12 s).
Feature screens are ReSpark's own product screenshots from the site, composited with nano-banana-2.1
(`jobs/respark_features.json`), animated with Muse 4 s clips (`jobs/respark_muse_features.json`).

## v1 cut (7.7 s, 30 fps, cuts on the music's hits)
| Frames | Beat | Source |
|---|---|---|
| 0–32 | Red spark streak, "EXHIBITOR ANNOUNCEMENT · BBD VADODARA 2027", white flash into the cut | code |
| 32–80 | Push-in on the ReSpark stall in the BBD ballroom; caption "ReSpark is exhibiting at BBD VADODARA 2027" | Soul cdf83674 → nano-banana-2.1 (logo header + real calendar UI on screens) → Muse 4 s, window 0.5–2.1 s |
| 80–114 | Finger taps an appointment on the tablet; BILLING / APPOINTMENTS / WHATSAPP pop | Soul a385a246 → nano-banana-2.1 (calendar UI, one-finger tap) → Muse 4 s, window 0.6–1.75 s |
| 114–231 | End card: ReSpark logo, "is exhibiting at", BBD logo, dates, time, venue, stall pill, respark.in | code |

Music: Seed Audio 1.5 v1 (spark whoosh → impact at 1.07 s, 128 BPM tech-pop, big hit at 3.79 s). About −14 LUFS.

## Rebuild
```
python3 -I studio/projects/respark-bbd/build.py WORK_DIR BBD_LOGO.png OUT.mp4 [--stall "Stall No. 12"]
```
Jobs: `jobs/respark_logos.json`, `jobs/respark_muse.json` (paths use `$SCRATCH`). Logos, screenshots and audio not committed.

## Spend
v2 additions: Higgsfield 0.6 credits (5 Soul); ArgoLink 5 edits $0.10 + 5 Muse $0.15 + music $0.06 = $0.31.
Higgsfield 0.24 credits (2 Soul frames). ArgoLink: 2 edits $0.04 + 2 Muse clips $0.06 + music $0.03 = $0.13.

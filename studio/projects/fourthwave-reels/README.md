# Fourthwave Studio reels

Hook reels built from the studio's own client clips with `studio/tools/clip_reel.py`. Each uses the clips' own voice and sound design, so there is no third-party music. The concepts come from `ref-analysis.md`.

**Clips** (uploaded 5 Dec, kept outside the repo as `v1`–`v5.mp4`):

| Key | File | What |
|---|---|---|
| sun_ugc | v1 = hf_20260418_000012_…_2.mp4 | Sunscreen UGC (Olivia Ultra Protect+ SPF 40), rooftop terrace, 9:16, speech |
| dryer_ugc | v2 = hf_20260415_231212_…_1.mp4 | Hair-dryer UGC talking head, 3:4, speech and dryer noise |
| iron_film | v3 = hf_20260618_205334_….mp4 | IKONIC Pro Titanium Shine 3.0 straightener film, 16:9, sound design |
| dryer_film | v4 = hf_20260618_210245_….mp4 | IKONIC Dynamite dryer film, 16:9, 10 s |
| dryer_film2 | v5 = hf_20260618_211003_….mp4 | IKONIC Dynamite dryer film with the spec card, 16:9 |

## The "Client: here's one photo" series (current)

There are five separate reels, one per client clip. Each clip plays **uncut and in its original order**, behind the same 4.4 s UGC hook, which follows the Lois Lillian reference ("Client: … / Me: no problem"):

| Time | Picture | Text |
|---|---|---|
| 0 to about 2.5 s | The studio host at her desk, filmed by a phone propped in front of her (`host2.mp4`): she reads the brief on her phone and laughs into her hand. The client's single plain packshot sits on a card below. | Client: three short lines |
| about 2.5–4.2 s | Jump cut: she looks into the lens with a slow smirk and a nod | "Me: …" |
| from about 4.2 s to the end | The client clip in full, with its own sound. The 16:9 films are reframed to 9:16 shot by shot. | "Made from that one photo." for 1.5 s |

| Reel | Clip | Card | Client line / Me |
|---|---|---|---|
| series-1-sunscreen-ugc | sun_ugc | p_tube | "…one photo of our sunscreen. Can you make a UGC ad from it?" / "say less." |
| series-2-dryer-ugc | dryer_ugc | p_ugcdryer | "…one photo of our hair dryer. Need a creator review by Friday." / "on it." |
| series-3-straightener-film | iron_film | p_iron | "Our straightener on a white background. Make it feel premium." / "no notes." |
| series-4-dryer-launch | dryer_film | p_ikdryer | "One packshot of our new dryer. Can it be a launch film?" / "easy." |
| series-5-dryer-specs | dryer_film2 | p_ikdryer | "Same dryer photo. Now we need a film that sells the specs." / "watch this." |

Each reel uses a different slice of the host clip, so the five hooks aren't identical.

`build_series.py` writes the `series-*.json` edit lists. To render one: `python3 -I studio/tools/clip_reel.py series-1-sunscreen-ugc.json CLIPS_DIR OUT_DIR`.

**Current host clip:** `host2.mp4` is Veo 3.1 Fast on Kie (`jobs_hook_video_v3_kie.json`, 60 credits plus 5 for the 1080p version), animated from `H2-host-start.png`. That still is Seedream 5.5 from the model's face photo and a studio scene, and was the frame chosen after the realism tests (`jobs_hook_v3.json`, `kie_flux_v3.json`, `jobs_flux_more.json`, `jobs_flux_working.json`, `jobs_seedream_working*.json`; all costs are in `ledger.csv`).

**First host version** (Poyo, `jobs_hook.json`, `jobs_hook_video.json`; 99 credits in total):

| File | Source | Credits |
|---|---|---|
| `host.mp4` | Veo 3.1 Fast, 8 s, 9:16, from `H-host-start.png` | 36 |
| `H-host-start.png` | Seedream 5.5 still, cropped to remove a stray hand at the top | 7 |
| `p_*.png` | Kling 4.0 Image, using crops from the clips as references; each product alone on white | 14 each |

On `p_iron`, Kling scrambled the lettering. It was painted out, so the straightener in the card has no lettering rather than a misspelled name.

## Earlier cut-and-mix versions (superseded)

`r1-can-you-tell`, `r2-heres-a-photo` and `r3-a-or-b` mixed several clips into one reel. They are kept for reference only.

**Wan version of the hook:** `host_wan.mp4` is Wan 3.0 on Kie (`jobs_hook_video_wan.json`, 5 s at 1080p, 160 credits), from the same `H2-host-start.png`. Run `python3 build_series.py wan` to write `series-wan-*.json`: the same five reels with the hook slices re-timed for this clip. `jobs_hook_video_magi.json` (MAGI-2) was refused with "model currently unavailable" and never ran.

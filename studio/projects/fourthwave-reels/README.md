# Fourthwave Studio reels

Three hook reels cut from the studio's own clips with `studio/tools/clip_reel.py`. They are edits only, with no generation and no spend. Each uses the clips' own voice and sound design, so there is no third-party music. The concepts come from `ref-analysis.md`.

**Clips** (uploaded 5 Dec, kept outside the repo as `v1`–`v5.mp4`):

| Key | File | What |
|---|---|---|
| sun_ugc | v1 = hf_20260418_000012_…_2.mp4 | Sunscreen UGC (Olivia Ultra Protect+ SPF 40), rooftop terrace, 9:16, speech |
| dryer_ugc | v2 = hf_20260415_231212_…_1.mp4 | Hair-dryer UGC talking head, 3:4, speech and dryer noise |
| iron_film | v3 = hf_20260618_205334_….mp4 | IKONIC Pro Titanium Shine 3.0 straightener film, 16:9, sound design |
| dryer_film | v4 = hf_20260618_210245_….mp4 | IKONIC Dynamite dryer film, 16:9, 10 s |
| dryer_film2 | v5 = hf_20260618_211003_….mp4 | IKONIC Dynamite dryer film with the spec card, 16:9 |

**The reels:**

| Reel | Hook formula | Length |
|---|---|---|
| `r1-can-you-tell` | **Realism reveal.** "Can you tell this ad is AI?" over the UGC creator. Then "The creator. The terrace. The tube in her hand." and "Not one frame was filmed." Then a fast cut to the cinematic films and the end card. | 11.2 s |
| `r2-heres-a-photo` | **Brief to film meme.** A still packshot on a card: "Brand: here's a product photo. Need a launch film by Friday." Then "Fourthwave: say less." and a hard cut into 9 cinematic shots, cut on the sound-design hits. | 11.7 s |
| `r3-a-or-b` | **Comment bait.** Split screen: A (UGC) over B (cinematic). "Which ad makes you want the hair dryer?" A plays with sound, then B. "Comment A or B". | 9.7 s |

The 16:9 films are cropped to 9:16 shot by shot, with each crop centred on the product (`x` in the JSON). Cuts sit on the films' own cuts and sound hits, so each shot keeps its own whoosh or impact. Captions stay between 10% and 80% of the frame height, clear of Instagram's interface.

To re-render: `python3 -I studio/tools/clip_reel.py r1-can-you-tell.json CLIPS_DIR OUT_DIR`.

# Assets to video: commercials from an asset kit, without a still per scene

> **Status: not adopted.** After the 1080p NOAK test the user decided not to use this method going ahead; keep this as
> research only. Production stays on the still-first pipeline.

*Fourthwave Studio research, Dec 2026. Test case: NOAK Sketch Eyeliner, `studio/projects/noak-sketch-eyeliner/a2v.py`.*

## Verdict

- **Use HappyWan in reference mode, on ArgoLink (`happywan`).**
  - HappyWan is Alibaba's Wan 4. It takes up to 50 reference images, 10 videos and 10 audio clips in one request (70 in all), names each in the prompt as `@Image 1`, `@Video 1`, `@Audio 1`, and renders 2–45 s at 480p, 720p or 1080p in 21:9, 16:9, 4:3, 1:1, 3:4 or 9:16. [1]
  - Reference images are free. Only output seconds are billed, plus the length of any reference videos. [1]
  - It's the model that can compose a shot from separate ingredients: a product packshot, a face, a set plate and props. Today's flow paints that composition first as a still.
- **Why ArgoLink rather than Kie:**
  - Kie also lists it (`happywan/video`, same modes, references written `Image1`). [3]
  - Kie charges the official $0.05 / $0.10 / $0.20 per second, against ArgoLink's $0.029 / $0.058 / $0.116, which is 42% less. [1][2]
  - In this session Kie's key returned 401.
  - The user has directed ArgoLink for these projects. CLAUDE.md still says "Kie for every other generation", so that rule needs updating if this becomes the standard.
- **Use `happywan` (standard tier), not `happywan-prime`.** Prime is the same model rendered sooner, at $0.054 / $0.108 / $0.216 per second. [1]
- **Don't use Wan 3.0 (`wan-3`).** It's the previous generation, capped at 30 s, at the same price. [1]
- **Kie's older Wan 2.7 R2V, VACE-style routes and Wan Animate aren't needed:** HappyWan supersedes them.
- Higgsfield stays Soul 2.0 stills only.

## What changes

| | Still-first (current) | Asset-driven (HappyWan reference mode) |
|---|---|---|
| Steps per shot | Soul or Seedream still → Nano Banana label lock → image-to-video | Prep the kit once, then one video call per shot (or one call per film) |
| Images generated | 1–3 per shot, plus re-rolls | None per shot. At most one set plate per *location*, only when no real plate exists |
| Cost, 10 s 9:16 film | ~$0.03–0.09 of stills per shot, plus MAGI-2 4 s × $0.068 = $0.27 per shot. NOAK's 8 clips came to $2.18 | 10 s × $0.058 = **$0.58** at 720p, or $1.16 at 1080p, with no still spend |
| Control over the first frame | Exact: you approve the frame before any motion | Indirect: composition is set by the prompt and manifest, so the first take may need re-rolls |
| Label fidelity | Locked on the still, then kept (or lost) by the video model | Comes straight from the real packshot and a label close-up. Risk rises when the pack is small or turns away |
| Identity | Face carried in each still | Face carried by one reference across every shot and call |
| Continuity across shots | Per-shot, so drift between clips | One call can render several shots with hard cuts, sharing face, light and props [4] |
| Fixes | Re-roll the still, then the clip | Re-roll the shot, or edit mode on the flawed seconds (billed as output plus input) [1][4] |

**Rule of thumb:** use reference mode by default.
- **Keep first-frame mode for label-critical hero frames.** Use it for the one or two shots where the pack must read pin-sharp from frame 0, such as the hero packshot and the end card. There, approve a label-locked still and send it as `start_image`.
- **The two modes can't be mixed in one request.** `start_image`/`end_image` and `reference_*` are mutually exclusive. [1][3]

## The pipeline

1. **Build the asset kit** with `studio/tools/a2v_prep.py`. Use real photos only, and put one subject on each card.
   - **Product:** `pack IN OUT [--crop] [--keep x0,y0,x1,y1,width]`. It keys the plain studio background to flat 18% grey (sRGB 119), keeps the white print on the pack, and centres the product on a 3:4 card with a 2048 px long side. `--keep` strips drop graphics printed behind the pack, such as NOAK's brush stroke.
   - **Product detail cards:** one per angle that matters: a label close-up, a tip or applicator close-up, the open state, the back. Cut them from the brand's own sheet. Never use a generated sheet, because it invents the label.
   - **Character:** the approved casting photo (or the client's model) cropped chest-up with `face`. Use the same wardrobe, hair and make-up the film needs. Add a three-quarter angle if one exists. Never use a collage: the model can't tell subjects apart inside one. [5][6]
   - **Set plate:** `plate IN OUT --ratio 9:16`, one empty plate per location, with no product or people.
     - Use a real location photo, a crop of an approved earlier frame, or a stock plate.
     - Generate a plate only when none exists, and then once per location, not once per scene.
   - **Props and textures:** a swatch, satin, marble, a water splash. One per card.
   - **Optional:**
     - an `@Audio` beat to time motion to (free);
     - an `@Video` motion reference for the camera rhythm. It is billed by its length, so trim it to 2–3 s first.
2. **Write the shot list** (below). Give every shot its planned edit window, and render each at HappyWan's 2 s minimum. Go to 3 s only for a two-beat action or a move with real travel (CLAUDE.md spend rule).
3. **Write each prompt** from the template below. Run `python3 studio/tools/argo_run.py JOBS.json --estimate` for the cost with no spend, and check the balance.
4. **Run one shot first,** at 720p and the minimum length (`--only LABEL`). Review it for:
   - label legibility;
   - pack shape and scale;
   - face match;
   - set and light;
   - motion.
   Fix the manifest or prompt, then run the rest.
   - 480p is cheaper still ($0.029/s), but too soft to judge a label. Use it only to block motion.
5. **Choose per shot or one call.**
   - **Per-shot calls** give the most control and the cheapest re-rolls.
   - **One multi-shot call** puts all shots in one request with a cut schedule ("hard cuts at 00:02, 00:05, 00:08"). It costs the same seconds and holds continuity better across cuts, but one bad shot means re-rolling, or editing, the whole call. [4]
   - Compare `M-all` against the per-shot set on the NOAK test.
6. **Finish:**
   - Set `generate_audio: false` so the music bed and sound design are added in the edit.
   - Cut to the edit windows.
   - If the label drifts in an otherwise good shot, fix the seconds affected:
     - edit mode on those seconds (`omni_reference_task_type: "edit"`, with the packshot and label cards as references and "keep everything else identical"); [1][4]
     - or, for a static pack, a tracked composite of the real packshot (`studio/tools/pack_composite.py` per frame).
   - Upscale or interpolate only the approved master, once. [5]

## Asset specs

| Card | Source | Spec | Prompt role |
|---|---|---|---|
| Product, whole | Brand packshot on a plain background | One product, label to camera, on flat 18% grey, 3:4, 2048 px long side, product ≈80% of the height, no props or graphics | owns shape, colours, materials, logo, proportions |
| Product, label | Real close-up crop of the label | Label fills the card, sharp, on grey | owns the exact printing |
| Product, detail | Real crop: tip, cap, pump, texture | One detail per card | owns that detail |
| Character | Casting or client photo | Chest-up, one person, even light, campaign wardrobe and make-up, unretouched | owns face, hair and wardrobe; ignore pose and background |
| Set plate | Location photo or crop | Output ratio, empty, lit in the campaign light family | owns set and palette; ignore framing |
| Prop or texture | Real or approved crop | One object per card | owns that object |
| Motion ref (optional) | Any clip, trimmed to 2–3 s | MP4, 2–45 s, ≤100 MiB; billed | owns camera rhythm only |
| Beat (optional) | The music bed | WAV/MP3, 2–45 s, ≤15 MB; free | owns tempo only |

All assets are HTTPS URLs. `argo_run.py` uploads local files given as `{"file": path}` (`/v1/media/uploads`, free; links last 7 days). Images: JPEG or PNG, ≤20 MiB. [1]

## Prompt template

Order: global look → reference manifest → cut schedule (multi-shot only) → shot → prop routing → continuity locks.
- **No negative prompt.** HappyWan has no negative-prompt field, so exclusions go in the body. [5]
- **Seed:** HappyWan takes no seed. [1]

```text
[LOOK] Premium <category> commercial, <ratio>, <camera and lens family>, crisp micro-contrast, fine natural film grain,
no smoothing, no AI sheen. Light: <one motivated rig from the campaign>; the light stays fixed. Palette: <3 colours
from the packaging>.
Reference manifest: @Image 1 owns <product: shape, colours, materials, logo>. IGNORE the grey background.
@Image 2 owns <the exact label printing: describe it>. IGNORE the grey background.
@Image 3 owns <the person: face, hair, wardrobe>. IGNORE the background and her pose.
@Image 4 owns <the set and palette only>. IGNORE its framing.
[Multi-shot only] Hard cuts at 00:0X, 00:0Y; no dissolves. [00:00-00:0X] SHOT 1 ... [00:0X-00:0Y] SHOT 2 ...
Shot: <lens, distance, aperture, fps>. <Subject, placement, label to camera>. Camera: <one move>. Beats with times
if there are two.
Prop routing (multi-shot): <where the product is, and in what state, in each shot>.
Continuity locks: <product true size, never resized or duplicated, printing sharp and readable whenever it faces
camera>; <face exactly as in the reference, unretouched skin, natural hands, five fingers>; one camera move per shot;
no morphing, no new objects, no extra people, no text or logos other than the product's own printing; no music, no voices.
```

The rules behind it:
- **Give every reference one job and say what to ignore** ("owns … IGNORE …"). [4][5][6]
- **Never put two subjects in one card.** [5][6]
- **Use one camera move per shot.** [4]
- **State the product's true size** (the beauty-campaign-director scale lock).
- **Name the logo and label as references, with "zero distortion".** [5][6]
- **Keep the references in one medium:** don't mix illustration and photo. [5]

## Shot-list format

```text
label     secs  edit window  action (one camera move)                      refs
A1-hero   2     0.3-1.8      capped pen on satin, slow push-in             capped, label, plate
A2-uncap  3     0.4-2.6      two beats: cap lifts away, tip ink bead       uncapped, tip, capped, plate
A3-draw   3     0.5-2.8      two beats: tip meets lash line, wing flick     model, uncapped, label
A4-payoff 2     0.4-1.9      eyes open to the lens, crisp wing             model, plate
```

## Cost model

`cost = (output seconds + reference-video seconds) × rate`. Reference images and audio are free, failed jobs aren't billed, and rates are per second. [1]

| Tier | 480p | 720p | 1080p |
|---|---|---|---|
| `happywan` (ArgoLink) | $0.029 | $0.058 | $0.116 |
| `happywan-prime` (ArgoLink) | $0.054 | $0.108 | $0.216 |
| HappyWan on Kie (official list) | $0.05 | $0.10 | $0.20 |

NOAK test (10 s across 4 shots):
- 480p: $0.29
- 720p: $0.58
- 1080p: $1.16
- The single-call `M-all` alternative costs the same.
- One 2 s test shot: $0.116 at 720p.

For comparison, the still-first NOAK film cost $2.18 in MAGI-2 alone, plus about $0.40 of stills.

## Test result (NOAK A1-hero, 11 Dec 2026)

- **Render:** one shot, 2 s, 720p, 9:16, `happywan`, references = capped pen card + label card + satin plate.
  - Billed $0.116 as estimated; took 267 s.
  - Output: 720×1280 at 24 fps, 2.04 s.
- **Result: pass.** The pen came straight from the grey card with no still:
  - Its NOAK wordmark, loop logo and "SKETCH EYELINER" are correct and readable through the whole push-in.
  - Its proportions, black bands and polished rose-gold all hold.
  - Set and palette came from the plate, and no grey leaked in.
  - The light matches the brief, and there is one clean push-in.
- **Notes for the next shots:**
  - The cap top sits just out of frame at the start. Say "the whole pen in frame" when the end of the pen matters.
  - A dark strip at the foot of the frame came from the plate's base (black marble in the source still). Crop plates to exactly what the set should contain.

## Known failure modes and fixes

- **Label drift or garbled fine print.**
  - Keep the pack large (at least 20–30% of the frame) and frontal in label-critical seconds.
  - Pass a label close-up card and describe the printing in the manifest.
  - For hero packshots, use first-frame mode from a label-locked still.
  - Fix stray seconds with edit mode or a composite.
- **Product resized or duplicated.** State the true size and "never duplicated"; route the prop shot by shot in multi-shot calls. [4]
- **Face drift.** Use one clean chest-up reference, with no second face anywhere in the kit; keep the shot close and short (2–3 s).
- **Style contamination from the plate** (people or objects copied in). Use an empty plate and write "owns set and palette only; IGNORE …". [5]
- **Grey background leaking into the set.** The manifest says IGNORE the grey background. If it still leaks, put the product card on a mid-tone of the campaign palette instead of grey.
- **Too many moves.** Use one camera move per shot, with physical verbs (slide, push, lift), not adjectives. [4]
- **Mixing modes.** `start_image`/`end_image` plus `reference_*` is rejected with a 400. [1][3]

## Sources

1. ArgoLink, HappyWan model page and API reference: https://argolink.io/en/models/happywan (fetched 2026-12-11). Also https://argolink.io/llms.txt for the catalogue, Wan 3.0 and HappyWan Prime.
2. ArgoLink, "HappyWan API Pricing: 9 Providers Compared": https://argolink.io/en/blog/happywan-api-pricing
3. Kie, HappyWan Video API: https://docs.kie.ai/market/happywan/video.md (and Wan 2.7 R2V: https://docs.kie.ai/market/wan/2-7-r2v.md)
4. awesome-happywan-prompts, Guide 02 (45 s consistency, cut timestamps, prop routing): https://github.com/YiJing233/awesome-happywan-prompts/blob/main/guides/02-45s-consistency-and-prop-routing.md
5. awesome-happywan-prompts, Guide 03 (reference manifest, mode pitfalls, credit-saving pipeline): https://github.com/YiJing233/awesome-happywan-prompts/blob/main/guides/03-70-reference-manifest-and-pitfalls.md
6. Third-party prompt guides, secondhand and consistent with the above:
   - https://www.eachlabs.ai/blog/happywan-prompting-guide
   - https://www.martini.film/models/happy-wan/prompting-guide
   - https://molyin.com/guide/wan-3.0
   - https://pixeldojo.ai/guides/wan-3-0-prompting-guide
   - Alibaba Model Studio, Wan 3.0 prompt guide: https://help.aliyun.com/en/model-studio/wan3-video-generation-prompt-guide

## Test 2: all four NOAK shots at 1080p ($1.16)

The full pen frame fixed A1's cropped cap; cropping the marble off the plate removed the dark strip.
- **A1-hero: partial.** The wordmark, loop logo and full-pen framing hold. Small black square tabs float on the barrel
  edges in every frame, probably from the black stripe in the label-macro reference. Fix: drop `label` from A1's refs
  (the capped packshot already carries the label), or crop the stripe out of that card.
- **A2-uncap: strong.** The cap lifts, the felt tip shows real fibres, and the ink bead forms as written. The lifting
  cap briefly shows invented, mirrored "NA" printing; start the edit after the cap leaves the frame (~0.6 s), or
  add a cap-only reference card.
- **A3-draw: good.** Correct grip, the tip stays on the outer lash line, and the wing reads clean. The barrel text
  under her fingers garbles ("NOP…"); it is soft and small, so a composite fix is optional.
- **A4-payoff: half.** Ignoring "no product in frame", it opened with the pen drawing the inner corner near the nose,
  then drops it for a strong eyes-open payoff in the last ~0.8 s. Only that tail is usable. Fix: no `uncapped`
  anywhere in the request, "both hands rest out of frame; the liner is already finished", and nothing from the
  application shot in the wording.
- Takeaway: each reference image leaks its marks into the shot. A card for one subject must carry nothing else, and
  every shot gets only the cards it needs.

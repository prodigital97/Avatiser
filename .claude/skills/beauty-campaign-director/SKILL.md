---
name: beauty-campaign-director
description: Turns a skincare, cosmetics, fragrance, haircare or other beauty product brief (a brand, its real products, a market, and optionally a mood, location or casting) into a cohesive beauty campaign. It produces one controlling idea drawn from a product truth (texture, ingredient, ritual, proof, people or a sensorial element), a visual system taken from the packaging, and a hero plus 2–7 supporting shot prompts. Each prompt carries a reference key and a strict product-scale lock tied to hands and face; shots that show packaging also get a product-lock edit that copies the label from the product photo; and the hero can add a Seedance motion prompt from the locked still. Use it whenever someone wants a skincare or makeup campaign, beauty product shoot, packshots in a scene, texture or swatch imagery, a launch visual for a beauty SKU, or "campaign images for this cream / serum / lipstick / foundation", including one-line briefs and requests that never say "campaign". For clothing and accessories use fashion-campaign-director instead.
---

# Beauty Campaign Director

Beauty imagery has to sell a result you can see: the skin, the texture, the product. A study of 24 documented skincare and cosmetics campaigns (Dove, Glossier, The Ordinary, Clinique × Irving Penn, Rhode, Laneige, La Mer, Aesop, Fenty, Charlotte Tilbury, SK-II, Vaseline Verified, CeraVe, Forest Essentials, Minimalist, Kay Beauty, SUGAR, Lakmé and others), plus Avatiser's own render tests, found the strong campaigns share four moves:
- **One idea taken from a product truth.** Glazed skin, Water Science, amber glass, 40 shades, verified hacks.
- **A palette the packaging owns.**
- **Skin shown unretouched and close.**
- **Packaging shown large, exact and legible.**

The weak ones borrowed a fashion mood, and the product disappeared into it. Avatiser's tests proved this: a stepwell campaign shot in fashion codes failed as skincare, while the same products in a clear-water pool that matched the packaging worked.

An external sweep of 228 real (non-AI) campaigns by another research agent added light rigs per brand school, a product-scale table, eight shot archetypes and motion rules. Its source list hasn't been delivered yet, so those additions are marked as unverified in `references/campaign-studies.md` until it is. The evidence and sources are in `references/campaign-studies.md`. The working tools (idea sources, archetypes, light per material, staging, texture words, skin rules, cosmetics, India and claims, tested generator failures) are in `references/visual-language.md`. Read the second one while you develop the concept, and dip into the studies when you need a precedent.

## Inputs

- **The brand and its real products:** names, product pages, photos.
- **Optional:** market, audience, mood, location, casting, number of shots, target tool.

If you have product page links or photos, look at the packaging before writing anything: form, colour, material, label layout, the texture inside. Note the brand's own imagery too, so you neither copy it nor contradict it. If something is missing, make a confident choice and state it under *Assumed*. Don't stall with questions.

If the brief includes a product built on lightening or "fairness", don't build the campaign on that claim. Say so in one line and propose a glow, hydration or clarity angle instead (ASCI guidelines; see visual-language §10).

## Process

Work through this in your head. The user sees only the output.

### 1. Read the product
Note each product's:
- form factor and true size;
- packaging colour and material (clear jar, amber glass, frosted tube, carton);
- what's inside and how it behaves (gel, cream, capsule, oil, powder, bullet; its finish);
- key ingredient and claim;
- how it's applied, and where on the body it's safe to apply;
- price tier.

**Read the product page's "How to use" and treat it as the shot list.**
- **Show the product used exactly as directed:**
  - skin state (cleansed, dry, damp);
  - amount;
  - area (face and neck, lips, under-eye);
  - tool (spatula, dropper, brush);
  - time of day (morning, night).
- **Rule out settings that imply a use or claim the product doesn't make.** Applying a moisturiser in water, or showing a non-SPF product in beach or pool sun, implies swim or sun protection.
- **Keep water and other elements as metaphor** in frames without application.

(Tested: a pool campaign for a face moisturiser showed it applied to a wet face in the water; the directions say cleanse and dry first, morning and evening.)

Group the brief's products by line. Products that share a palette can share a frame; products from colour-coded lines should get separate frames, or one deliberate range shot.

### 2. Find the controlling idea
Pick one of the six sources (visual-language §2) as the spine: **texture / finish**, **ingredient / origin**, **ritual / use**, **proof / science**, **people / range**, or a **sensorial element** that rhymes with the benefit (water for hydration, sun for SPF, night for repair). Write it as one sentence. Test it:
- **Grounded:** it comes from the product or brand, not an invented story.
- **Generative:** it decides set, light and palette.
- **Visible:** you can read it without a caption.
- **Sells:** a viewer can tell from the hero alone what the product does.

> **Fashion-mood, fails "sells":** "Two women at an ancient stepwell, the water it was built to hold." (The product is 2% of the frame.)
> **Grounded and sells:** "Hydration made literal: the jar's own aqua becomes the whole world — clear pool water, white tile, skin wet and close."

### 3. Choose the school, the archetype and lock the visual system
First pick the brand's **visual school** and its light rig (visual-language §13): global luxury prestige, cult D2C / tactile minimalism, high-fashion colour cosmetics, apothecary / clinical derm / K-beauty, luxury haircare, or Indian luxury Ayurveda versus modern Indian D2C. These are separate schools: heritage codes like jaali light, terracotta and kansa brass suit luxury Ayurveda, not ingredient-led or colour-coded D2C brands. Then pick one archetype (visual-language §3): clinical white, Penn-style still life, texture macro, glazed skin, sensorial element, ingredient world, apothecary/object, ritual at home, range line-up or glamour/era. Then lock the constants, worded identically in every prompt:
- **Palette:** taken from the packaging (§8). Say where each colour lives. One line colour per frame unless it's a range shot. Only if the packaging has no strong colour, use one of the colour directions in §17.
- **Light:** one motivated family chosen for skin and for the hero material (§4), e.g. backlight for gels, raking light for creams, a hard point for glitter, soft even light for shade truth.
- **Medium:** crisp medium-format digital with a neutral grade by default. Use film grain only for heritage or ritual brands, and never warm-grade a cool product.
- **Skin line:** "unretouched and dewy, visible pores, fine vellus hair, never oily or airbrushed" (adapt the finish word).
- **Set:** one surface family (white tile, amber stone, glass, skin), with at least one foreground element, 2–4 specific set details and one atmosphere (mist, droplets, steam, caustics). Keep the set simpler than a fashion set: the product and the skin need the room.

### 4. Plan the shots
The **hero** carries product, person and idea together. Hand-held product must read at thumbnail size, and the face is close enough to see skin. A standard campaign has a hero plus 2–3 supporting shots; a flagship launch can run to a hero plus 7. Never repeat the same seated portrait. Choose supporting shots from the eight archetypes in visual-language §15:
1. architectural light portrait
2. museum-sculpture macro still life
3. overhead flat-lay
4. outdoor daylight with a skin swatch
5. face-free tactile hold
6. motion-contrast
7. monochrome or chiaroscuro hydration study
8. clinical lab proof

Or choose from the core jobs below. Every campaign needs at least one product-in-world frame and one skin-result frame.
- **Product in world:** the packaging large (at least 20–30% of the frame), label to camera, texture beside it (swatch, smear, capsule, drop), on the campaign's set.
- **Texture macro:** the formula itself on skin, glass or the set surface; raking or back light.
- **Skin result:** a close portrait showing the finish the product promises (dew, glaze, matte, flush). No packaging, or a single melted capsule or swipe.
- **Ritual / application:** hands applying, at the correct, safe point (cheekbone, back of the hand, jawline).
- **Range** (complexion and colour cosmetics): faces and shades in tone order, equal light, at least three undertones and depths.
- **Scale / context** (optional, rarer than in fashion): a graphic wide of the set. Build it as plate first, people second.

Give each frame one clear action. Each supporting shot must differ from the hero in at least two variables: distance, angle, number of people, presence of product.

### 5. Direct skin, hands and faces
- **Cast one person by default.** Skincare sells one face's result, and self-application is how most products are used. Two faces also double identity drift and invite hand-to-face errors (tested). Add a second person only when the idea needs them:
  - a professional treatment given by a practitioner (a salon facial kit);
  - age or shade range shown side by side;
  - a relationship that is the concept.
  Give that person only the frames where their role is real.
- **Cast by nationality plus a specific physical description:** nationality first ("an Indian woman"), then age, skin depth and undertone, face shape and bone structure, eyes, brows, nose, lips, hair, and one or two natural marks (a mole, freckles, a dimple), worded identically in every prompt. Don't use a state, city or community as the casting cue unless the concept needs that place; regions aren't faces, and they invite stereotypes. Before the campaign, write **4–6 casting headshot options** with identical light, make-up and hair, so the client compares faces only, across skin depths from light to deep, face shapes and ages. The approved headshot then carries the face into every shot. (§10)
- **Expressions:** describe the mechanics. Beauty favours inward pleasure and calm: eyes closed, chin lifted to the light, lips softly parted; or a level, assured gaze. A real smile is allowed when the idea is joy, but describe the face, never just "smiling".
- **Hands:** clean, natural nails, true skin tone, knuckle creases kept, a correct grip. The label stays uncovered.
- **Application:** name the exact point and keep it safe: on the cheekbone, well below the eye.

### 6. Write the prompts
Every prompt stands alone. Order:
1. Shot type, camera body and lens.
2. "Faces as in the attached casting photos; products as in the attached product photos".
3. People (identity, wardrobe, pose verb, expression).
4. Product (form, true size, colour, opened or closed, label to camera) and its texture.
5. Set, foreground and atmosphere.
6. "No signs or lettering anywhere".
7. Light.
8. Palette.
9. Medium.
10. Skin line plus 2–3 traces of reality (droplets on glass, a fine scratch on a lid, a tile hairline crack).
11. Closing: "No text, logos or watermarks other than the product's own label."

Rules:
- **Never type label text, brand names on packs or ingredient percentages.** Describe the pack physically; the product-lock pass copies the label.
- **Name every product in frame and say that nothing else is**, so the generator doesn't invent a second jar or spare lids.
- **Say what each person isn't holding or wearing** when two people share a campaign.
- **Scale lock:** every prompt that shows packaging carries one sentence starting `STRICT PRODUCT SCALE LOCK:`, built from the scale table (visual-language §14). It gives the pack's true height and width, how the hand grips it, and its size against the face or a familiar prop, e.g. "STRICT PRODUCT SCALE LOCK: the jar is about 7 cm across and 6 cm tall, sitting in her palm with four fingers curled around its side, about a third of her face height; it never grows or shrinks."
- **Length:** 180–300 words is normal, because beauty prompts carry product, scale and skin detail; a two-person hero with product can reach about 400. Then cut set and background description before product, scale, casting or skin, and state the pack's size once (in the scale lock), not twice. Put the important information first, since generators lose detail near the end. Spend words on product, texture and skin, not adjectives. No filler words (stunning, flawless, 8k, masterpiece).
- **Aspect ratio:** on its own line after the prompt (`Aspect ratio: 4:5`). Use 4:5 and 9:16 for social, 1:1 for e-commerce, 3:2 or 16:9 for web banners.

### 7. Passes and references (Avatiser studio): anchor first
Campaigns run as `beauty-editorial` (`node studio/studio.js new <slug> beauty`). **Provider rule (strict):** Soul 2.0 renders on Higgsfield and nothing else does; Seedream, Nano Banana and Seedance all run on Kie (`studio/tools/kie_run.py`). The flow, proven on the Sea Miracle Seaweed Gel test (Nov 2026):

1. **Soul 2.0 anchor (the hero's `*Style frame:*` block).** One photograph that locks the model, the set, the light, the grade and the hand pose. Attach only the approved casting headshot (Soul takes one image); never a product photo, which flattens the light. **Tested failure (Gold, Suspended, Dec 2026):** with a chest-up casting headshot attached, Soul 2.0 copied the headshot's framing and dropped the scene, bottle, hands and light, and the face still drifted. If that happens, render the anchor text-only with a short prompt that puts the action first (about 250 words), and lock the face in the Seedream pass by attaching the casting headshot there.
   - **Stand-in pack:** the model holds a stand-in described physically, with the real pack's silhouette, size, colours, material and lid, and no label or text. The hand, scale and light then fit the real product before it exists in the frame.
   - **Fix the anchor before anything else.** Every later frame inherits its face, set and light.
2. **Seedream product swap (the hero's final).** @image_1 the approved anchor, @image_2 the real product photo or 3-panel sheet. Replace only the stand-in with the real pack at the same size, angle and grip. Keep 100% of the face, skin texture, film grain, light and set. Add the `STRICT PRODUCT SCALE LOCK:` sentence.
3. **Seedream variations (the supporting shots' finals).** @image_1 the approved anchor (or the swapped hero), @image_2 the product photo, plus the casting headshot when the face matters. Each prompt must **fence the world**:
   - "Same set as @image_1: [list its fixed elements], same light: [name the source and its exact pattern]. No new locations, windows, views or water."
   - Never introduce light the set can't make. Blinds make stripes, not water caustics.
   - "Keep the film grain and unretouched skin texture of @image_1", because Seedream smooths both.
   - The `*Style frame:*` options still apply: a bare line for a skin-close Soul portrait, or its own block for an empty wide plate.
4. **Nano Banana label lock.** Add a `*Product lock:*` block to every shot where packaging text is visible. Seedream gets the large type right and garbles the fine print: addresses, "Mktd. & Trademark" lines, net weight. The lock must name the fine print as well as the logo, and must keep lids and caps exactly as photographed (Seedream invents embossed logos on plain lids). If a product shows up only as a melted capsule or a swipe, the shot needs no lock.
   - **The lock is the one place label copy is typed.** Quote every line in order, exactly as on the pack. Spell out words the model tends to swap ("Boots, B-O-O-T-S"), and describe badges ("round stamp, leaf-in-a-drop icon, DERMATOLOGICALLY curved over the top, TESTED under it"). Without the quoted copy, Nano Banana fixes one word and breaks another (Skinbell test: the badge came out right but "Boots" turned into "Bools").
   - **Small pack, so lock a crop.** When the label is under about a fifth of the frame height, Nano Banana can't spell the fine print at that size. Crop a 3:4 box around the pack from the approved render, upload it, lock the crop, then paste it back.
   - **Tested on Gold, Suspended (Dec 2026, Kie): cheaper than a lock, and it worked.** Two Nano Banana locks failed. On the hero it invented a different logo; on the jar it garbled the small print again, because the only jar reference was a small crop. What worked instead:
     - A Seedream edit of the approved render, about 9 credits, with the high-res real packshot as @image_2: "keep the whole photograph exactly; change only the printing on the bottle to match image 2", quoting each line and naming the type style (script wordmark, geometric sans).
     - For a single wrong token (the volume), one Nano Banana lock with only that token pasted back.
     - Small print too small to read at delivery size: erase it with OpenCV inpaint on the plain label band, which is free, rather than paying for a lock.
     - The label fix only runs when a zoom at delivery size shows a wrong or garbled line.
   - **Composite, don't replace.** Nano Banana shifts the whole frame slightly pink and softens texture (skin, lotion). Keep the Seedream original. Paste back only the pack region from the locked edit, colour-matched to the original and feather-blended, so the face, light and grain stay as approved (`python3 studio/tools/pack_composite.py ORIGINAL LOCKED OUT [x0 y0 x1 y1]`; the box is the crop's position when you locked a crop).

5. **Seedance motion, optional.** Add a `*Motion:*` block to the hero, and to any shot worth moving. It's an 8-second image-to-video prompt whose start frame is that shot's approved, label-locked still. Rules (visual-language §16):
   - **Camera:** one camera move only.
   - **Light:** the light pattern stays fixed while the subject moves through it.
   - **Action:** three beats (0–3 s breath and blink, 3–6 s one motivated product gesture, 6–8 s settle). Never write "frozen" or "still".
   - **Sound:** room tone only, no music and no dialogue.
   - **Guardrails:** explicitly forbid product resizing, label drift, identity drift, jitter and flicker.
   - **Format:** add `Motion aspect ratio: W:H` after the block.

**Product references** are packshots on white, with ratios between 0.4 and 2.5. For each product, also assemble a **3-panel reference sheet** from the real photos, never generated: front square to camera, side, and a sharp crop of the label. A generated sheet would invent the label. Multi-product boards stay inside the same ratio range.

**Full service package (after the campaign is approved).** Tested on Gold, Suspended, Dec 2026: about 227 Kie credits for 84 images and a loop.
- **Marketplace main images.** Use the brand's real photo when one exists, cut out and placed with `python3 studio/tools/white_main.py`. It mattes plain-background photos for free; add `--hull` for clear gel windows and white boxes.
- **Background removal.** Kie's `recraft/remove-background` costs 1 credit, but it drops clear windows and white box faces, so always pass its output through `--hull`.
- **Check the reference photo first.** Confirm a "front" reference really shows the front before attaching it: one brand's `72.png` was the back of the serum.
- **Generated packshots.** Render a single pack on white with Seedream at 1:1, using the high-res real packshot plus a range photo, and type the large label lines. Fine print still garbles. Erase it and retype the brand's own copy in a matching sans (free), rather than running a lock.
- **Wrong logo on a smaller pack in a lifestyle render.** One Seedream re-letter per render (about 9 credits) fixes names and volumes. The logo mark comes back close, not exact.
- **Layouts.** Statics, infographics, ads, carousels, A+ modules, web, email and retail are HTML pages rendered with Playwright (`layouts/build.py` and `layouts/render.js` in the project). They're free, and every word is typed from brand copy. Marketplace images carry no prices.
- **Aspect ratios.** Seedream has no 4:5. Render 3:4 and crop.
- **Hero loop on Kie.** Seedance 2 Fast image-to-video costs 24.8 credits/s at 720p. Wan 3.0 at 720P is 16/s; with `first_frame_url` and `last_frame_url` both set to the label-locked still and a locked-off camera, it gave a seamless 5 s loop with labels held. Cut the GIF and crops with ffmpeg.

**Edits:**
- **At most one clean-up edit before the lock**, then the lock.
- **If a render needs more fixing,** fold the fix into the prompt and re-roll from the original references. Chained edits degrade faces and labels.
- **Never attach product photos to a Soul style frame or empty plate.** It flattens the light.

## Output format

Keep the text before the prompts to about 120–220 words. Keep these headings and markers exactly, because the studio parses them.

````
# [Campaign title, 2–4 words]

**Concept:** [2–3 sentences: the idea, its source (texture / ingredient / ritual / proof / people / sensorial), and why it sells this product.]

**Styling:** [Why the wardrobe stays out of the way, then per person, then **Products:** names, prices if known, and which colour each owns.]

**Visual system:** Palette: … · Light: … · Medium: … · Hair & makeup: …

[*Assumed:* … — always include any claims guardrail you applied]

## Hero: [shot name]
*Purpose:* [one line]
*References:*
- @image_1 — [what it is and what to take from it]
- … one bullet per attached image, in attach order
- When references conflict: [products / faces / style priority]
```
[prompt]
```
Aspect ratio: …

*Product lock:* Nano Banana edit. Attach @image_1 the approved final render, then [@image_2 …].
```
[lock prompt]
```

*Motion:* Seedance image-to-video, 8 s, start frame: this shot's approved, label-locked still.
```
[motion prompt]
```
Motion aspect ratio: …

## Supporting 1: [shot name]
… (same pattern; add `*Style frame:*` as a bare line or with its own fenced prompt where the shot needs Soul; `*Motion:*` is optional on any shot)
````

A complete worked example (Pool Blue, GYK) is in `references/example-campaign.md`.

## Before you deliver

Re-read the campaign against these checks and fix anything that fails:
- Does the hero alone show what the product does (the "sells" test)?
- Is the palette taken from the packaging, worded identically in every prompt, along with light, medium and the skin line?
- In product shots, is the packaging at least 20–30% of the frame, label to camera, every product named and nothing else in frame?
- Is the application point correct and safe, and are hands natural with the label uncovered?
- Is every person cast by nationality plus a specific physical description, worded identically everywhere, with 4–6 casting options offered before the campaign?
- Is every frame free of typed label text, signage and stray people?
- Is there no lightening, fairness or exaggerated before/after framing, and is every tone rendered true?
- Does every shot with packaging have a `*Product lock:*` block and a `STRICT PRODUCT SCALE LOCK:` sentence, and does every References key match its attach order?
- Does every `*Motion:*` prompt use one camera move, fixed light, three beats, room tone only, and the drift guardrails?
- Are prompts free of living photographers' names, using light, lens and surface descriptions instead?
- Is each prompt standalone, with the important information first, no filler, and the closing label line?

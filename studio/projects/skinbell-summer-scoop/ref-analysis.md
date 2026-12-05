# Reference: dessert-styled lip-care spec campaign (Instagram reel DfmuKxXseeb)

A creator's speculative image campaign for a lip-care brand: the lip balm tube and lip mask jar are styled as ingredients of a pastry and s'mores dessert. The reel shows the stills one after another. It is 13.55 s long, 1080×1920 at 60 fps (813 frames), with a licensed music track and no sound design. The caption asks people to comment "PROMPT" to get the prompts, a lead magnet.

**Method:**
- every frame decoded at 60 fps
- per-frame difference (mean absolute luma difference at 54×96) to find every cut and any motion
- a key frame from each shot
- the hook's screen activity measured separately

## Structure

| # | Time (s) | Length | Picture |
|---|---|---|---|
| Hook | 0.00–4.20 | 4.20 | A laptop on red velvet in a dark red room shows the campaign gallery, which scrolls in short flicks at 0.30, 0.82, 1.30, 1.72 s and so on (about every 0.47 s, on the beat). A white serif caption floats above, tilted about 2°: "Creating mock campaigns for brands untill they hire me" |
| 1 | 4.20–5.25 | 1.05 | Top-down flat lay: tube and jar nestled with croissants in brown satin, oxblood surround |
| 2 | 5.25–6.33 | 1.08 | Beauty close-up: model bites the tube, winking and scrunching her nose, hands framing her face, gold rings |
| 3 | 6.33–7.33 | 1.00 | Two jars levitating, chocolate pouring into the open top jar, peach backdrop |
| 4 | 7.33–8.37 | 1.04 | Tube lying in a butter swipe on a croissant pile, frame-filling |
| 5 | 8.37–9.38 | 1.01 | Extreme macro: the tube nozzle oozing vanilla balm, maroon backdrop |
| 6 | 9.38–10.47 | 1.09 | Triptych of three horizontal bands: chocolate texture with an applicator / hand holding the jar on mustard / swatch on an applicator |
| 7 | 10.47–11.48 | 1.01 | Tube sandwiched between croissants, a fork lifting butter |
| 8 | 11.48–12.55 | 1.07 | Chocolate drizzle over the jar sitting on ice-cream scoops in a sundae bowl |
| 9 | 12.55–13.55 | 1.00 | The s'more: tube between graham crackers with toasted marshmallow and chocolate, peach backdrop |

**Motion:** every shot after the hook is a perfectly still image (frame difference 0 within each shot). All cuts are hard, about 1.03 s apart: two beats at about 116 bpm. The only motion in the whole reel is the gallery scrolling on the laptop screen.

## What makes it work

1. **The product becomes an ingredient.** It never just sits next to food. It is spread on, poured over, sandwiched in and dripped on, so the pack carries the dessert's appetite appeal: "good enough to eat".
2. **The palette comes from the pack.** The tube's butter yellow and the jar's cocoa brown decide every prop: croissant, butter, chocolate, vanilla ice cream. The backdrops (oxblood, peach, mustard) are darker or lighter shades of the same warm family, so the nine images read as one set in a 3×3 grid.
3. **Food-photography craft.**
   - one big soft key with crisp speculars
   - glossy liquids caught mid-pour
   - crumbs and textures sharp
   - true shadows
   - the labels always front-on and legible
4. **Shot-type rhythm.** Flat lay, then a human beauty shot, then levitation, then a frame-filling close-up, then a macro, then a triptych, then the close-ups and pours, then the signature hero. No two neighbouring shots share a camera height or scale.
5. **The hook is the creator's frame, not the brand's.** The laptop with the scrolling grid plus a self-aware line ("until they hire me") makes it a portfolio piece, and the "comment PROMPT" call to action drives engagement.

## SkinBell UltraSmart: "Summer Scoop"

The pack is a translucent orange bottle with a sunflower-yellow label, and the lotion is white. In the same way, that sets a summer-dessert world:
- mango, apricot, blood orange and citrus curd
- vanilla ice cream and sorbet
- shortbread, torched meringue, apricot syrup
- backdrops in deep rust (our oxblood), apricot (our peach) and sunflower yellow (our mustard)

The white lotion plays the reference's butter and balm: swooshed, poured, oozing and swatched.

| Ref | Ours |
|---|---|
| Hook: laptop, scrolling grid | H0: laptop on rust velvet, our nine images scroll on the screen in beat-length flicks (composited, not generated). Caption: "Making sunscreen look / good enough to eat (don't)" |
| 1 Flat lay, croissants in satin | C1: bottle in tangerine satin with blood oranges and a scored mango cheek, a dot of lotion |
| 2 Model bites the tube | C2: laughing, winking close-up, the bottle held under her chin, a dot of lotion on her cheekbone. **Not in her mouth:** a sunscreen near the mouth is a brand-safety issue |
| 3 Levitating jars, chocolate pour | C3: two bottles floating, white lotion pouring onto the open pump |
| 4 Tube in a butter swipe on croissants | C4: bottle across a palette-knife swoosh of lotion over mango, apricot and orange |
| 5 Nozzle macro oozing balm | C5: the airless pump head oozing a pearl of white lotion, rust backdrop |
| 6 Triptych | C6: lotion swirl in an orange glass dish / hand holding the bottle on sunflower yellow / dollop on a spatula on apricot |
| 7 Sandwiched, fork | C7: bottle on vanilla ice cream between butter biscuits, a spoon of mango sorbet |
| 8 Chocolate drizzle on scoops | C8: apricot syrup over the overcap and sorbet scoops in a sundae bowl (never over the label) |
| 9 S'more | C9: shortbread sandwich of torched meringue and orange curd, the bottle leaning on it |

**Copy and claims:** none on the images, so no claims are made. The only text is the hook caption, which also covers the obvious brand-safety point: it says "(don't)" eat it. The model never puts the product in her mouth.

**Pipeline:**
- `build.py`: Kling 4.0 Image on Poyo for product shots (pack photo as the reference, 2K, 14 credits); Seedream 5.5 for the no-product shots (7 credits).
- `studio/tools/poyo_run.py` runs the jobs and writes `ledger.csv`.
- **Label lock:** Kling scrambles the label whenever the bottle lies horizontally (4 of 4 such shots); upright and diagonal bottles hold (7 of 7).
  - C3, C7 and C9 were re-shot with the bottle on a diagonal.
  - For C2 (the face is the keeper) and C6b, Nano Banana Pro was asked to re-letter only the label. It replaced the whole bottle with an upright one instead, so neither result was usable.
  - What worked instead is `labels.sh`, using `studio/tools/label_transplant.py`: C8's correct front-on label is rotated 90°, fitted, and relit with the target's own cylinder shading. It is free and exact.
- `reel.json` with `studio/tools/spec_reel.py`: the triptych, the 3:4 feed set, the 9:16 story set, the 3×3 grid, the hook (screen composite plus scroll) and the reel at the reference's cut times.

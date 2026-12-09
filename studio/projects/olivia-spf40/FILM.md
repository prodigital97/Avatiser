# Olivia Ultra Protect + SPF 40: "Calm at Noon" concept film

The film follows the Studio Coined BYREDO *Bal d'Afrique* method:
1. Lock one master still.
2. Branch every other still from it.
3. Animate each still with one isolated motion.
4. Cut each clip down to its cleanest second.

It runs on ArgoLink:
- **Stills:** Nano Banana Pro, $0.03 per image at 4K.
- **Clips:** Kling 3.0, first frame or first plus last frame, $0.1512 per second at 1080p.

Prompts are in `stills.py` and `motion.py`, word for word.

## 1. Product read (oliviabeauty.in, Dec 2026)

**Product**
- **Name:** Ultra Protect + Sunscreen with Chamomile and Licorice, SPF 40.
- **Price and size:** ₹315 for 50 g, ₹465 for 100 g.
- **Pack:** a soft-touch aqua-turquoise squeeze tube with a crimped top end. It stands on a glossy orange cap, which looks like a flip-top. Front label: white Olivia script logo, orange "ULTRA PROTECT +" band, chamomile-and-licorice illustration and a round SPF 40 badge.
- **Assumed scale:** about 13 cm × 4 cm.
- **Inside:** titanium dioxide plus chemical filters, chamomile extract, licorice extract, jojoba oil and glycerin. Described as "lightweight, non-greasy, quick-absorbing". Shown here as a smooth white cream; please confirm the texture.

**Directions:**
- Apply a generous, even amount to face and neck at least 15 minutes before sun.
- Let it absorb before make-up.
- Reapply every 2–3 hours, or after sweating.
- It is **not** water-resistant.

**Claims guardrail:**
- **What we show:**
  - broad-spectrum UVA and UVB protection;
  - soothing chamomile;
  - hydrating jojoba;
  - a lightweight feel.
- **What we never show:**
  - the page's "brightens" or "evens tone" lines, which we leave out under ASCI;
  - tan removal;
  - before-and-after framing.
- **Water:** no swimming or pool scenes, because the product isn't water-resistant.
- **Skin tone:** rendered true, with no lightening.

## 2. Art direction

**Controlling idea: calm at noon.** The sun is at its hardest, yet everything in frame stays soft and unbothered: chamomile, oil, skin. The idea comes from the product's two truths: sun protection and a soothing ingredient.

**Ingredient-to-prop translation** (as BYREDO turned violet and blackcurrant into props):
- Chamomile becomes the meadow mound and the petals.
- Licorice becomes dried root sticks, one snapped to show its yellow core.
- Jojoba becomes a golden oil drop.
- Sun becomes the hard noon spot plus floating pollen.
- Formula becomes a palette-knife swipe and the pearl at the nozzle.

**Colour bible:** taken from the pack.
- Turquoise tube.
- Sun-orange cap.
- Chamomile white and yolk yellow.
- Licorice brown.
- One warm peach-sand cyclorama, the brand's own background colour.

**Light:** one rig in every frame, pasted verbatim (the `RIG` block):
- soft overhead softbox key;
- one crisp noon-sun spot from upper left;
- a thin warm apricot rim from the rear;
- a unified peach cast.

Gisou's lesson (keep one palette, vary how hard the light is) is built in. The rig carries both soft and hard light, and each shot leans on one of them.

**Lenses:** 65 mm at f/2.8 for product shots and 100 mm macro at f/2.8 for texture and skin. Nothing else.

**Fix to the BYREDO prompts:** the light rig is kept separate from the material blocks (`TUBE`, `CREAM`, `SKIN`, the chamomile and licorice blocks). Shots without the tube therefore never inherit tube-surface language.

## 3. Stills (13, plus 1 discarded take)

| # | Still | Family | Mode | Attach | Note |
|---|---|---|---|---|---|
| S01 | Hero on the chamomile mound | 1 World | 1 Anchor | pack | 2 takes; B chosen for real depth (soft foreground, grass, split licorice) |
| S02 | Hidden in chamomile | 1 Reveal | 3 Edit | S01 | Start frame for the reveal |
| S03 | Label macro | 2 Pack | 3 Edit | S01, pack | |
| S04 | Cap macro, low angle | 2 Pack | 3 Edit | S01, pack | |
| S05 | Oil drop on a petal | 3 Sensory | 2 Variant | S01 | No product |
| S06 | Palette-knife cream swipe | 3 Sensory | 2 Variant | S01 | No product; the Gisou tool move |
| S07 | Petals in the sunbeam | 3 Sensory | 2 Variant | S01 | Atmosphere bridge and outro |
| S08 | Dutch-tilt float | 4 Physics | 2 Variant | S01, pack | |
| S08b | Oil streaks on the floating tube | 4 Physics | 3 Edit | S08, pack | The streaks cross the logo slightly, as BYREDO's juice did; the label still reads |
| S09 | Bee on the nearest chamomile | 5 Living | 3 Edit + locks | S01, pack | Take 1 zoomed out. Re-rolled with "keep the exact framing … do not zoom out" so it pairs with S01 |
| S10 | Squeeze: pearl at the nozzle | 5 Ritual | 2 Variant | S01, pack | The hard action frame, made first |
| S11 | Hold: same grip, no cream | 5 Ritual | 3 Edit | S10 | Made backwards from S10 |
| S12 | Cheekbone blend, tight crop | 5 Payoff | 2 Variant | S01 | Gisou's tight-crop rule: no full face, so no identity drift |

## 4. Motion (Kling 3.0, 1080p, 24 fps, audio off; sound is designed in post)

Every prompt uses the same six blocks:
1. Frame anchor.
2. Hero static lock.
3. One physical action, with timed beats where there are two.
4. Camera constraint.
5. Label integrity.
6. Look and anti-artifact guardrails.

| Clip | Frames | Length | The one thing that moves |
|---|---|---|---|
| K01 Reveal | S02 → S01 | 5 s | Breeze parts the chamomile, slow push-in |
| K02 Petal drift | S07 | 4 s | Petals and pollen in the beam |
| K03 Oil on petal | S05 | 4 s | The drop swells and glides to the centre |
| K04 Turn | S08 | 4 s | The tube rotates a few degrees in mid-air |
| K05 Oil on tube | S08b | 4 s | A drop lands; the streaks keep flowing |
| K06 Bee landing | S01 → S09 | 5 s | The bee enters from the right and lands |
| K07 Knife | S06 | 4 s | The knife drags with resistance; the cream curls |
| K08 Squeeze | S11 → S10 | 4 s | Fingers squeeze; the pearl emerges |
| K09 Blend | S12 | 4 s | Fingertips press the stripe into a sheer veil |
| K10 Label light | S03 | 4 s | Only a flower shadow and the sun highlight move |

## 5. Edit (about 15 s, cuts of 1.2–2 s, the cleanest window of each clip)

The order is reveal, then atmosphere, then ingredient physics as a match cut (oil on the petal leads into oil landing on the tube), then pack, then life, then texture, then ritual, then skin. It ends on petals as the outro, so the loop returns to the meadow. The final trims are in `edl.json`.

Total spend is in `ledger.csv`.

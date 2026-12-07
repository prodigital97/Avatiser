# Reference: "Claude to Blender" product-twin reel (poncedeleon.studio, 7 Dec 2026)

Source: https://www.instagram.com/reel/DgpLQv2h9Nu/ (55 s, 1080×1920). A creative director's own test on a skincare tube; the caption says it isn't affiliated with the brand. The video isn't committed.

## What Marco says (burned-in captions, verbatim)

> I just figured out a way to keep product proportions and sizes consistent by connecting Claude to Blender. Here's how I did it. Hi, I'm Marco. I'm a creative director with over 12 years of experience. And in my early days with AI, I kept running into the same problem with proportions and sizes. But today, I figured out a way to keep everything consistent while saving time and tokens. Connect Claude to Blender. Don't worry, you don't need to know any 3D modeling for this. Send it your product photos, references, and measurements, and ask it to create a 3D version of them with props in the exact scene you want. Once you get the rough render, send it to Nano Banana along with the prompt to get the final look. I went a step further and connected it to my Brand OS with 12 predefined campaign concepts so you don't have to worry about the light, the props, the scenes, and all the boring details.

Caption: "AI kept changing the size of my products between shots, so I stopped asking it to guess. Claude builds the product in Blender at its real size, the rough render goes into Nano Banana, and the AI only adds the look."

## His four steps (on-screen)

1. **Inputs.** He gives Claude 4 product photos and a "Sizes (mm)" note, with the request "Build a 3D version of each product".
2. **Scene build.** Claude writes a Blender Python script (`01_Blue_Hour.py`):
   - `CM = 0.01` and metric units, so every size is in real centimetres;
   - Cycles at 128 samples with denoising, and the AgX view transform;
   - props as simple guide blocks (`GUIDE_A`, labelled "A · carton", "A · bottle") placed at true scale. The props seen are a nail brush, a cherry, a plinth and a fishbowl.
3. **Rough render.** The tube carries its real label artwork, with plain studio light.
4. **Finish.** Nano Banana gets image 1 (the render) and the prompt "Keep image 1 exactly. Add soft daylight, glass…". Only the light, materials and atmosphere change.

He also has 12 predefined concepts (blue-hour plinth, fishbowl with a betta fish, bubbles on white, red liquid pour, petri-dish macro and others), so each new product drops into a ready scene.

## How it maps to our pipeline

| His step | What we have | Gap |
|---|---|---|
| Real-size twin | `clayframe.py`, `airless_pump_bottle()` | One pack shape so far; sizes are estimated from photos |
| Props in the exact scene | `shots/*.json` (plinth, props, sun, camera) | Fine as is |
| Rough render | Clay (matte grey) only | **Wrap the real label artwork** and render materials. This is our README's listed next step |
| "Keep image 1 exactly" finish | Seedream / Nano Banana edits on Kie | We send generations, not renders. The finish also redraws labels, so paste the label back from the render with `label_restore.py` |
| 12 concepts | Beauty skill archetypes, `campaigns.json` | No ready-made scene files per concept |

What it would fix in our work: product-scale drift (we currently rely on `STRICT PRODUCT SCALE LOCK` wording and re-rolls), approximate logos (the Pure Gold bolt-S mark), the 3-hands and wrong-volume re-rolls, and about 37 credits of serum re-letters on the Pure Gold package.

What it doesn't fix: faces, skin and hands. For model shots the pack is still placed by the generator. A twin render at the matching angle is a better product reference than a flat packshot, and the label is pasted back afterwards.

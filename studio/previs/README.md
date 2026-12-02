# studio/previs: Blender clay frames

Each shot is described in a small JSON file (`shots/*.json`): backdrop, plinth, props, product position, sun lights and camera (lens in mm, position and target in metres).

`clayframe.py` builds the shot headless in Blender (`pip install bpy==5.3.0`) with the product modelled at **real size**. It renders:

| File | What it is | Used for |
|---|---|---|
| `<shot>_clay.png` | Matte-grey frame with real shadows from the planned lights | Composition and light reference for the image model |
| `<shot>_guide.png` | The same frame with the label zone, thirds and Reels safe zones, plus lens, camera and light notes | Director's check before any spend |
| `<shot>_shot.json` | Lens, camera height and distance, lights, label-zone pixel box, product height | Prompt wording, and the `--box` for `studio/tools/label_restore.py` |

```bash
python3 studio/previs/clayframe.py studio/previs/shots/liquid-sun-hero.json out/ --samples 64 --res 1080x1920
```

On a 4-core CPU, a 1080×1920 frame takes about 1 minute at 64 samples, or about 10 s at 540×960 for drafts.

**Product twins:** `airless_pump_bottle()` is SkinBell UltraSmart: 13 cm tall, 3.5 cm wide, 9 cm label body, translucent overcap. Add a function per pack shape.

**Next step:** wrap the real label artwork on the twin and render a product-only beauty pass with a transparent background, so the pack in the final image is a render, not a generation.

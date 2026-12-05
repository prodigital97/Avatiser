# "Shot on 35mm film or made with AI?": spec reel of the Every Two Hours shoot

This reel uses the format of reel DfmuKxXseeb, analysed in `../../skinbell-summer-scoop/ref-analysis.md`:

- **Hook (4.2 s):** a laptop shows the campaign gallery, which scrolls in short flicks on the beat, with a serif question above it.
- **Stills:** nine of them, about 1.03 s each, with hard cuts on the reference's cut times. Shot 6 is a three-band triptych.

The pictures are the shoot's own frames (IMG_7406–7416). They are cropped only: no grade, no grain, no retouch, because the point of the reel is that they read as real film. Two frames were near-duplicates (7408 of 7416, 7415 of 7406), so the sharper of each pair is used, which leaves nine.

| # | Shot | Source |
|---|---|---|
| 1 | Bottle on the whitewashed ledge, sunglasses, cobalt sky | 7416 |
| 2 | Eyes closed, a stroke of lotion on the cheek, bottle at the chin | 7411 |
| 3 | Walking down the white steps | 7413 |
| 4 | Hands: pump and a dot of lotion on a fingertip | 7410 |
| 5 | Profile, applying, bottle in hand | 7415 |
| 6 | Triptych: lotion dots on the jaw / fingertip and pump / sunglasses on the ledge | crops of 7414, 7407, 7412 |
| 7 | Looking up, two dots of lotion, bottle raised | 7414 |
| 8 | Walking toward the camera | 7409 |
| 9 | Bottle and sunglasses on the ledge, three-quarter view | 7412 |

**The only new image is the hook's laptop** (`jobs.json`: Seedream 5.5, 7 credits). It sits on the same whitewashed ledge under the same sun. Its screen was generated as chroma-key green, so `studio/tools/spec_reel.py` can do three things:
- find the angled screen's true corners;
- warp the gallery into it;
- keep the camera notch on top.

**Build:**

```
python3 studio/tools/spec_reel.py reel.json STILLS_DIR OUT_DIR [--audio WAV]
```

Name the stills in `STILLS_DIR` as listed in `reel.json`.

**Audio:** the preview uses the reference reel's soundtrack, which belongs to someone else. Post the silent cut with a licensed track.

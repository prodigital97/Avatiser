"""Sun Ritual v2: rebuilt after QA (qa-v1.md). The look follows the reference's realism, not the v1 'AI orange':
soft large-source studio light, cool neutral whites, restrained saturation with colour only in the product and lotion,
true blacks in the macros, partial skin crops (no eyes, no full faces), real lens behaviour. Product shots are framed
from Blender clay frames (studio/previs/shots/ritual-B*.json). Stills: Kling 4.0 Image 2K. Video: Wan 3.0 1080P 9:16.

  python3 build_v2.py stills  CLAY_URLS.json            -> jobs_v2_stills.json   (B8-end is made after B8 is approved)
  python3 build_v2.py b8end   B8_START_URL
  python3 build_v2.py clips   STILLS_RESULTS.json [480P|1080P]
"""
import json, sys

PRODUCT = "https://d2ol7oe51mr4n9.cloudfront.net/user_34RquSMrzmMt9lWEZH7LYB2OCR6/910551f6-1b0b-47cd-8d83-d8721bbfb06e.png"
PROD = ("{p} is the real product, the SkinBell UltraSmart SPF 50+ PA+++ sunscreen: a translucent orange airless pump bottle with a "
        "translucent orange overcap and a yellow label; copy its shape, colours and every word and mark of the label exactly from {p}, "
        "never invent or change any text. ")
CLAY = ("{c} is a matte grey clay previs of this exact shot: match its camera position, lens, framing, product size and position, "
        "and the direction and softness of its light exactly; replace the clay with real materials. ")
SCALE = "STRICT PRODUCT SCALE LOCK: the bottle is about 13 cm tall and 3.5 cm wide; it never grows or shrinks. "
STUDIO = ("A real high-end skincare commercial photograph, not CGI, not an illustration. Soft light from one very large softbox at "
          "camera left plus a white fill card at right and a thin rim strip behind; seamless pale cool grey-blue paper backdrop, "
          "almost white, gently graded darker at the top; a glossy white acrylic floor with a soft, slightly blurred reflection. "
          "Neutral, true colour: clean cool whites, the product's orange natural and not oversaturated. ")
MACRO = ("A real macro photograph shot on a 100 mm macro lens at f/4, razor-thin plane of focus with a natural fall-off into creamy "
         "blur, a real studio light source, true deep shadows and clean highlights, restrained natural colour, no haze, no glow. ")
SKIN = ("Real, unretouched skin of a South Asian woman with a medium wheatish complexion and a warm undertone: visible pores, fine "
        "peach fuzz catching the light, tiny natural irregularities and faint redness, a natural sheen; never smoothed, never waxy, "
        "never airbrushed. ")
REAL = ("Real lens behaviour: slight softness toward the frame edges, gentle chromatic fringing on hard highlights, fine natural "
        "sensor grain. Real-world imperfections: micro scratches and faint fingerprints on the plastic where visible. No added text, "
        "no logos other than the product label, no watermark.")

# name: (refs, prompt). refs: "clay" = the Blender frame, "product" = the pack photo.
SHOTS = {
 "B1-hero": (["clay", "product"], STUDIO + "Shot: the bottle stands upright on the glossy floor, overcap on, label facing the camera, "
   "turned a few degrees, seen from a low camera with an 85 mm lens; it fills about 45% of the frame height with calm space above. "),
 "B2-pump": (["clay", "product"], "A real high-end skincare macro photograph on a near-white seamless background, soft large-source "
   "light. " + MACRO + "Shot: the top of the bottle with its overcap off: the orange airless pump head and collar, and a single glossy, "
   "round pearl of white lotion swelling at the nozzle opening, catching a soft highlight, about to fall. The label is out of frame. "),
 "B3-sweep": ([], MACRO + SKIN + "Shot: an extreme close crop of the lower cheek and the corner of the lips only, the eyes and nose "
   "out of frame. A fingertip with a short natural nail sweeps a stroke of white sunscreen lotion across the cheek; the lotion is "
   "thick and creamy at the fingertip and thins to a sheer, almost invisible film behind it, with a few tiny air bubbles in it. "),
 "B4-blend": ([], MACRO + SKIN + "Shot: an extreme close crop of the cheekbone and jaw from the side, a closed eyelid and lashes just "
   "at the top edge, no full face. Two fingertips press and blend lotion into the skin; most of it has already vanished into the "
   "skin with no white cast, leaving only a soft dewy sheen and a last thin trace at the fingertips. "),
 "B5-beads": ([], MACRO + "Shot: pearls of white lotion and small perfectly clear droplets of different sizes resting on a glossy "
   "amber acrylic surface on a strong diagonal from lower left to upper right; the surface falls from deep burnt amber in the "
   "foreground to soft peach in the out-of-focus distance. Backlit, every pearl and droplet has a crisp bright rim, a real refraction "
   "and a small caustic. "),
 "B6-ribbon": ([], MACRO + "Shot: a thick glossy ribbon of white lotion folding over itself in soft loops on a dark burnt-amber "
   "surface, lit from behind and one side so its folds have bright specular edges and deep shadows between them; dramatic contrast, "
   "the background falls to near black-amber. "),
 "B7-press": ([], MACRO + SKIN + "Shot: an extreme close crop of an index fingertip with a short natural nail pressing straight down "
   "into a glossy dollop of white lotion on the inner forearm; the lotion squashes and spreads outward in a soft, thick ring around "
   "the fingertip. Only the fingertip, the lotion and the skin are in frame. "),
 "B8-cap": (["clay", "product"], STUDIO + "Shot: a wide, calm frame from a locked-off camera: the bottle stands upright in the centre, "
   "overcap off so the orange pump head shows, label facing the camera, small in the frame. The translucent orange overcap is caught "
   "in mid-air at the top right, tipped, falling toward the bottle, with a faint motion blur. "),
 "B9-touch": (["product"], "A real high-end skincare macro photograph on a near-white seamless background, soft large-source light. "
   + MACRO + SKIN + "Shot: the orange pump head of the bottle from the reference, overcap off, at the top of the frame; a single "
   "round pearl of white lotion has just left the nozzle and touches a fingertip held just below it, the skin dimpling softly. "),
 "B10-hands": (["product"], "A real high-end skincare commercial photograph, soft daylight from a large window, natural colour. "
   + SKIN + "Shot: a close shot of two hands holding the bottle tilted toward the camera on a diagonal, overcap on, label facing the "
   "camera and readable, fingers natural and relaxed with short natural nails. Behind it, out of focus, a glossy swirl of white "
   "lotion; a few pearls of lotion fall in the background behind the bottle, never in front of the hands. The bottle fills about 55% "
   "of the frame height. "),
}


def still(name, refs, prompt, clay_urls):
    urls, tags = [], {}
    for r in refs:
        urls.append(clay_urls[f"ritual-{name}_clay"] if r == "clay" else PRODUCT)
        tags[r] = f"@image_{len(urls)}"
    head = (CLAY.format(c=tags["clay"]) if "clay" in tags else "") + (PROD.format(p=tags["product"]) if "product" in tags else "")
    body = {"model": "kling-4-0/image", "input": {"prompt": head + prompt + (SCALE if "product" in tags else "") + REAL,
            "image_urls": urls, "aspect_ratio": "9:16", "resolution": "2k", "count": 1}}
    j = {"label": f"{name} v2", "stage": "final", "body": body}
    if "product" not in tags:
        j["product"] = False
    return j

# Wan 3.0 image-to-video, native 9:16. 2 s is the minimum and enough: the edit uses 0.17-1.2 s of each.
# B1 and B8 also get a last frame (the end of the Blender move), so the camera / cap motion is directed, not guessed.
CLIPS = {
 "B1-hero": "Smooth dolly push-in toward the bottle that accelerates, while the camera slowly rolls into a slight dutch tilt, "
   "ending on the last frame. The bottle itself never moves; its label stays sharp and unchanged.",
 "B2-pump": "Locked-off macro. The pearl of white lotion on the nozzle slowly swells and trembles, its highlight sliding across it; "
   "it does not fall. Nothing else moves.",
 "B3-sweep": "Locked-off macro. The fingertip sweeps the lotion slowly across the cheek, spreading it thinner; the skin moves "
   "naturally under the finger.",
 "B4-blend": "Locked-off macro. The two fingertips press and blend in small slow circles and the last trace of lotion melts into the "
   "skin, leaving a dewy sheen.",
 "B5-beads": "Slow, smooth macro camera glide along the diagonal toward the upper right over the droplets; the droplets stay still, "
   "their highlights shift as the camera moves.",
 "B6-ribbon": "Locked-off macro. The glossy ribbon of lotion slowly settles and folds a little further over itself under its own weight.",
 "B7-press": "Locked-off macro. The fingertip presses slowly down into the dollop of lotion, which squashes and spreads outward in a "
   "soft ring around it.",
 "B8-cap": "Locked-off camera. The orange overcap falls from the top right, straightens and drops neatly onto the bottle, seating on "
   "it, ending on the last frame. The bottle never moves; its label stays sharp and unchanged.",
 "B9-touch": "Locked-off macro. The pearl of lotion on the nozzle slowly swells under the fingertip. Nothing else moves.",
 "B10-hands": "Very slow push-in. The hands hold the bottle steady with tiny natural movements of the fingers; the soft background "
   "stays as it is, nothing new appears. The label stays sharp and unchanged.",
}
TAIL = (" Real camera footage of a high-end skincare commercial, real-world physics, natural colour, fine film grain. No new objects, "
        "no added text, no logos other than the label.")


def clip(name, first, res, last=None):
    i = {"prompt": CLIPS[name] + TAIL, "first_frame_url": first, "resolution": res, "aspect_ratio": "9:16", "duration": 2,
         "audio": False}
    if last:
        i["last_frame_url"] = last
    return {"label": f"{name} wan{res}", "stage": "draft" if res == "480P" else "final", "body": {"model": "wan/3-0-video", "input": i}}


if __name__ == "__main__":
    stage = sys.argv[1]
    if stage == "stills":
        clay = json.load(open(sys.argv[2]))
        jobs = [still(k, r, p, clay) for k, (r, p) in SHOTS.items()]
        json.dump(jobs, open("jobs_v2_stills.json", "w"), indent=1)
        print(len(jobs), "jobs -> jobs_v2_stills.json")
    if stage == "clips":          # argv: STILLS_RESULTS.json RES LASTS.json [names...]
        urls = {k.replace(" v2", ""): v["url"] for k, v in json.load(open(sys.argv[2])).items()}
        res, lasts = sys.argv[3], json.load(open(sys.argv[4]))
        names = sys.argv[5:] or list(CLIPS)
        jobs = [clip(n, urls[n], res, lasts.get(n)) for n in names]
        out = f"jobs_v2_clips_{res}.json"
        json.dump(jobs, open(out, "w"), indent=1)
        print(len(jobs), "jobs ->", out)

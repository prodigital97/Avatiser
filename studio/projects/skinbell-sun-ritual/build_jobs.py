"""Skinbell UltraSmart 'Sun Ritual': the styling flow of a 5.8 s macro skincare spec ad (see ref-analysis.md),
rebuilt on sunscreen truths (white lotion, translucent orange pack, lightweight, no white cast, sun).
Clean high-key product beats alternate with warm sensory macros; every shot carries a round 'pearl' motif.
Stage 'stills' -> Kie Seedream. Stage 'clips' -> MAGI-2 (Poyo) from the approved stills."""
import json, sys
PRODUCT = "https://d2ol7oe51mr4n9.cloudfront.net/user_34RquSMrzmMt9lWEZH7LYB2OCR6/910551f6-1b0b-47cd-8d83-d8721bbfb06e.png"
REF = ("Reference 1 is the real product, the SkinBell UltraSmart SPF 50+ PA+++ sunscreen: a translucent orange airless pump bottle "
       "with a translucent orange overcap and a yellow label; copy its shape, colours and every word and mark of the label exactly "
       "from reference 1, never invent or change any text. ")
SCALE = "STRICT PRODUCT SCALE LOCK: the bottle is about 13 cm tall and 3.5 cm wide; it never grows or shrinks. "
CLEAN = ("Look: a high-key, minimal skincare commercial. Seamless pale sky-blue backdrop fading to near-white at the bottom, a glossy "
         "white surface with a soft mirror reflection, soft diffused daylight from upper left plus a gentle warm rim light, airy and "
         "crisp. ")
WARM = ("Look: an extreme macro skincare commercial, 100 mm macro lens, razor-thin focus, a warm sun palette of tangerine, amber, "
        "peach and ivory, backlit by low warm sun. ")
REAL = ("Shot on a real camera on a real set, not CGI: true translucency, real liquid and cream physics, natural depth of field, "
        "fine film grain, true colour. No added text, no logos other than the product label, no watermark.")
SKIN = ("Real skin: golden wheatish South Asian skin with a warm golden undertone, visible pores, fine peach fuzz, natural texture, "
        "never smoothed, never waxy. ")
P = True  # product in frame
SHOTS = [
 ("A1-hero", P, CLEAN + "Shot: a low camera just above the table. The bottle stands upright in the centre with its overcap on, turned a "
   "few degrees to the left but with the label facing the camera and fully readable. The bottle fills about 40% of the frame height; "
   "lots of calm pale-blue space above it. "),
 ("A2-pump", P, "Look: a high-key, minimal skincare commercial on a pure white background, soft diffused light. Shot: an extreme macro "
   "side view of the top of the bottle with its overcap off: the orange airless pump head fills the upper half of the frame and a single "
   "glossy, perfectly round pearl of white sunscreen lotion swells from the nozzle, about to fall. Only the orange shoulder of the bottle "
   "is visible at the bottom edge; the label is out of frame. "),
 ("A3-skin", False, WARM + SKIN + "Shot: an extreme macro of a fingertip sweeping a stroke of white sunscreen lotion across the skin of "
   "a cheek; warm sun rakes across from the side, the lotion is glossy where it is thick and thins to a sheer, invisible film at its "
   "trailing edge. Only the fingertip and the skin fill the frame. "),
 ("A4-face", False, WARM + SKIN + "Shot: a tight side profile of a young woman's face, eyes closed, chin lifted toward warm sun, "
   "relaxed. Two fingertips gently blend a thin streak of white lotion along her cheekbone; where it is blended it has already vanished "
   "into the skin with no white cast. Hard warm sun, soft shadow under the jaw, dark hair pulled back. "),
 ("A5-beads", False, WARM + "Shot: an extreme macro on a diagonal: glossy pearls of white lotion and small clear droplets of different "
   "sizes are scattered across a smooth satin surface that runs from deep amber at the lower left to pale peach at the upper right; "
   "backlit by low sun, every pearl glows at its rim and throws a tiny warm caustic. Strong diagonal composition, beads in sharp focus "
   "on one plane, the rest melting into soft bokeh. "),
 ("A6-veil", False, WARM + "Shot: an extreme macro of an airy, whipped lotion texture: a fine lattice of thin, glossy lotion walls "
   "around tiny round air cells, like delicate foam, backlit by warm orange sun against a pale peach background so the thin walls glow "
   "translucent amber and ivory. Shallow focus across the lattice on a slight diagonal. "),
 ("A7-press", False, WARM + SKIN + "Shot: a macro of an index fingertip with a short natural nail pressing straight down into a glossy, "
   "round dollop of white sunscreen lotion resting on sunlit skin of a forearm; the lotion squashes and spreads outward in a soft ring "
   "around the fingertip, showing its light, creamy texture. "),
 ("A8-cap", P, CLEAN + "Shot: a wide, calm frame. The bottle stands upright in the centre with its overcap off and the orange pump head "
   "visible, label facing the camera and readable, filling about 30% of the frame height. The translucent orange overcap floats into "
   "the frame from the top right corner on a diagonal, upside down, descending toward the bottle. "),
 ("A9-touch", False, "Look: a high-key, minimal skincare commercial on a pure white background, soft diffused light, 100 mm macro lens. "
   + SKIN + "Shot: an extreme macro: the tip of an orange airless pump nozzle at the top of the frame releases a single round pearl of "
   "white lotion that has just touched a fingertip held below it; the skin of the fingertip dimples softly under the pearl. "),
 ("A10-hands", P, "Look: a bright, sunlit skincare commercial. " + SKIN + "Shot: a close shot of two hands holding the bottle tilted "
   "toward the camera on a diagonal, overcap on, label facing the camera and readable. Behind it, filling the background, an out-of-focus "
   "macro of glossy swirled white lotion lit by bright sun, full of sparkling glints. Three small pearls of lotion fall from the top edge "
   "of the frame. The bottle fills about 55% of the frame height. "),
]

def job(label, product, prompt):
    if product:
        return {"label": f"{label} still", "stage": "final", "body": {"model": "seedream/5-5-image-to-image", "input": {
            "prompt": REF + prompt + SCALE + REAL, "image_urls": [PRODUCT], "aspect_ratio": "9:16", "size": "2K", "output_format": "png"}}}
    return {"label": f"{label} still", "stage": "final", "product": False, "body": {"model": "seedream/5-5-text-to-image", "input": {
        "prompt": prompt + REAL, "aspect_ratio": "9:16", "size": "2K", "output_format": "png"}}}

if sys.argv[1] == "stills":
    jobs = [job(*s) for s in SHOTS]
    json.dump(jobs, open("jobs_stills.json", "w"), indent=1)
    print(len(jobs), "jobs -> jobs_stills.json")

# MAGI-2 on Poyo (POST https://api.poyo.ai/api/generate/submit, {"model": "magi-2", "input": {...}}):
# 1080p only, 4-30 s, aspect_ratio must be "auto" with images. Sound comes from sound_cues.json, so audio is off.
# A3, A4 and A9 stay stills: on screen for 0.17-0.3 s, a virtual push reads as motion.
CLIPS = {
 "A1-hero": "Smooth, accelerating push-in toward the bottle while the camera arcs a few degrees to the right and rolls into a "
   "gentle dutch tilt. The bottle stays still and upright on the table; its label stays sharp and unchanged.",
 "A2-pump": "Locked-off extreme macro. The pearl of white lotion at the nozzle slowly swells, trembles and stretches, about to fall, "
   "but never falls. Nothing else moves.",
 "A5-beads": "Slow diagonal camera glide toward the upper right across the warm satin surface; the pearls of lotion and droplets "
   "drift and roll gently on the diagonal, catching glints of sun.",
 "A6-veil": "Slow macro drift across the airy lotion texture; tiny air cells gently swell and a few pop, the glowing walls shift.",
 "A7-press": "Locked-off macro. The fingertip presses slowly down into the dollop of lotion, which squashes and spreads outward in a "
   "soft ring, then the fingertip begins to lift.",
 "A8-cap": "Locked-off camera. The translucent orange overcap glides down on a diagonal from the top right toward the bottle, "
   "turning slowly in the air. The bottle never moves; its label stays sharp and unchanged.",
 "A10-hands": "Very slow push-in. The hands hold the bottle steady while three pearls of white lotion fall slowly from the top of "
   "the frame past it and the sun glints sparkle on the lotion behind. The label stays sharp and unchanged.",
}
TAIL = (" High-end skincare commercial, real-world physics, true colour, fine film grain. No new objects, no added text, "
        "no logos other than the label.")
if sys.argv[1] == "clips":       # argv[2] = results.json of the stills run
    urls = {k.replace(" still", ""): v["url"] for k, v in json.load(open(sys.argv[2])).items()}
    jobs = [{"label": f"{k} magi", "body": {"model": "magi-2", "input": {"prompt": p + TAIL, "image_urls": [urls[k]],
             "duration": 4, "resolution": "1080p", "aspect_ratio": "auto", "generate_audio": False}}} for k, p in CLIPS.items()]
    json.dump(jobs, open("jobs_clips_poyo.json", "w"), indent=1)
    print(len(jobs), "jobs -> jobs_clips_poyo.json; MAGI-2 on Poyo at $0.08/s = $%.2f" % (len(jobs) * 4 * 0.08))

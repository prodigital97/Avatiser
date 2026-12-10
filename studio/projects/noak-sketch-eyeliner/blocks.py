"""Shared prompt blocks for the NOAK stills (stills.py) and social package (social.py)."""

# Global studio rig: verbatim in every mode-1 and mode-2 prompt.
RIG = ("Background: the same seamless warm ivory studio cyclorama with a faint paper texture and a soft vertical "
       "gradient, lighter at the top. Lighting: a soft diffused overhead softbox as the key with gentle top-down "
       "falloff; a tall narrow strip softbox at camera left reflecting as one long clean gradient highlight on any "
       "metal; a thin warm rose-gold rim light from the rear separating the subject from the background; a unified "
       "warm ivory colour cast across the entire scene; no lighting source visible in frame.")
CAM65 = ("Shot on a 65mm lens, f/4, low ISO, 0-degree front angle, ultra-clean composition, high-resolution editorial "
         "beauty product photography. The overall aesthetic is minimal, graphic, clean and premium.")
CAM100 = ("Shot on a 100mm macro lens, f/4, low ISO, ultra-clean composition, high-resolution editorial beauty "
          "photography. The overall aesthetic is minimal, graphic, clean and premium.")
CAM85 = ("Shot on an 85mm portrait lens, f/2.8, low ISO, eye level, high-resolution editorial beauty photography. "
         "The overall aesthetic is minimal, graphic, clean and premium.")
END = " No text, logos or watermarks anywhere other than the product's own printing."

# Material physics: only where the subject is in frame.
PEN = ("The product is exactly the eyeliner pen in the attached product sheet: a slim cylindrical pen with a "
       "polished champagne rose-gold metallic barrel, a thin black band where the cap meets the body and another near "
       "the base, the white serif NOAK wordmark printed vertically along the barrel, a thin white looping line motif "
       "near the top of the cap, and small white capitals near the base, all copied exactly from the sheet. Uncapped, "
       "it shows a ridged black ferrule and a fine pointed black felt sketch tip. STRICT PRODUCT SCALE LOCK: the pen "
       "is about 14 cm long and 1 cm wide, like a slim fine-liner pen; it never grows or shrinks. Polished metal with "
       "soft gradient reflections and a warm rose-gold sheen, crisp edges, no blown-out hotspots, a grounded soft "
       "contact shadow. Only this one pen in frame. ")
INK = ("The liner is a jet-black, ultra-pigmented line with a satin-matte finish and a crisp, razor-sharp tapered "
       "edge. ")
WATER = ("Clear water droplets with true refraction and bright pinpoint highlights bead up on the surface without "
         "spreading. ")
FACE = ("an Indian woman in her late twenties with warm olive-tan medium skin and a golden undertone; an oval face "
        "with high, defined cheekbones and a softly tapered jaw; almond-shaped hazel-brown eyes; full, softly arched "
        "dark brows; a straight slim nose; full lips with a defined cupid's bow; a few faint freckles across the "
        "nose; dark brown hair pulled into a sleek centre-parted low bun with two loose face-framing strands and a few "
        "flyaways at the crown. ")
LOOK = ("Make-up: a sharp graphic jet-black winged liner on the upper lid, softly groomed brows, nude glossy lips, "
        "dewy skin. Wardrobe: an ivory silk-satin shirt open at the collar, a thin gold herringbone chain, small gold "
        "huggie hoops. ")
SKIN = ("Unretouched skin: visible pores, fine vellus hair catching the rim light, natural tone variation, tiny real "
        "marks; never airbrushed. ")
SAME_FACE = ("She is exactly the woman in img1: identical face, bone structure, features, eye colour, brows, skin tone "
             "and undertone, hair and styling. Take only her identity from img1, not its pose or flat light. ")


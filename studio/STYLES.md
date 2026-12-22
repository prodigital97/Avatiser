# Style library

One section per ad style, so it can be tried on any product or category. Start a test with:

    python studio/tools/new_test.py "Skincare - Serum" "Brand Product" forgotten-item-story

Working steps, prices and provider rules are in `AGENTS.md`. Add a section here when a test gives a style worth repeating.
Cost is what the delivered project spent in total, test images included.

## forgotten-item-story: Forgotten Item Story
- **Idea:** she gets ready, leaves the product behind, remembers it in the lift, runs back for it. Ends on "Forgot something?".
- **Suits:** small daily products that go in a handbag: sunscreen, lip colour, perfume, compact, hand cream.
- **Length and shots:** 13 s, 4 clips plus an end card drawn in code. Mirror 1.6 s, leaving 2.4 s, lift and spoken line 3.6 s, run and grab 2.4 s, card 3 s.
- **How:** measure the reference reel's colours per shot, Soul 2.0 photo with that palette and a blank stand-in product, Seedream 5.5 puts in the real product and the woman, Muse Video 2 (4 s each).
- **Sound:** tense ticking beat that stops dead when she remembers, then returns with the door.
- **Watch for:** product too big in frame, nail colour and earrings changing between shots, an angry look instead of a worried one.
- **Cost:** about $0.35. **Example:** `studio/projects/olivia-forgot-spf`

## creator-talking-reel: Creator Talking Reel
- **Idea:** a creator talks to her phone and shows a routine step by step, with captions and pop-ups.
- **Suits:** product sets and routines: skincare steps, hair care, nail kits.
- **Length and shots:** 45 s, 12 shots, end card in code.
- **How:** choose the model and make a character sheet in each outfit, Soul 2.0 photos, Seedream 5.5 for face, outfit and product, Muse Video 2. Muse speaks the line itself, then `voice_swap.py` and `lip_retime.py` put the approved voice on it.
- **Sound:** voiceover plus light funk pop, about 122 BPM.
- **Watch for:** face drifting from the character sheet, lip sync, place names (give the voice model a phonetic spelling and check by listening).
- **Cost:** about $3.19 with all tests; the parts used in the final about $1.20. **Example:** `studio/projects/olivia-routine`

## splash-stall-reveal: Splash and Stall Reveal
- **Idea:** a tower of bottles bursts into liquid, which opens onto the brand's stall, a close-up of use, then a poster.
- **Suits:** liquid or colourful products and exhibitor announcements: gel polish, serum, shampoo.
- **Length and shots:** 12.8 s, 4 clips plus a poster drawn in code.
- **How:** product hero from real bottle photos, Soul 2.0 stall and close-ups, image edit for real logos, Muse Video 2.
- **Sound:** glass shimmer, then a big hit on the burst (1.5 s) and another on the poster.
- **Watch for:** junk lettering on headers and bottles; replace it in the image edit.
- **Cost:** about $0.26. **Example:** `studio/projects/bluesky-bbd`

## feature-demo: Feature Demo
- **Idea:** hook, stall or scene, then one short shot per feature, a trust wall and an end card.
- **Suits:** software, devices and tools with several features.
- **Length and shots:** 14.6 s, 7 clips, about 1 s per feature.
- **How:** Soul 2.0 scenes with blank screens, image edit puts the real screenshots on them, Muse Video 2 with one camera move.
- **Sound:** 128 BPM, cuts on the hits.
- **Watch for:** screens must stay sharp; get permission for client logos.
- **Cost:** about $0.44. **Example:** `studio/projects/respark-bbd`

## fast-montage: Fast Montage
- **Idea:** a phone call opener, then 16 half-second shots and an end card.
- **Suits:** events, salons, launches and large ranges.
- **Length and shots:** 14.3 s, 17 clips, cuts about every 15 frames.
- **How:** Soul 2.0 frames, image edit for real logos, Muse Video 2, cuts copied from the reference frame by frame.
- **Watch for:** garbled signs in backgrounds; every event detail is typed in code, never by a model.
- **Cost:** about $0.83. **Example:** `studio/projects/bbd-vadodara`

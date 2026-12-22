# Olivia four-step routine reel (for BBD Vadodara 2027)

Reference: instagram.com/reel/DUkmqVwkiZg, 44.5 s creator routine reel. We keep the structure and timing only: own script, voice, music, set and wardrobe.
Structure: 0-10.3 talk to camera with six hands offering products, 10.3 sip "hydration break", 12.1 mirror laugh + focus-mode menu overlay, 13.9 headband,
14.7 pouch + four products pop up, 18.1 cleanser (6 cuts), 21.9 serum (4), 25.9 moisturiser (6), 32.4 blinds + sunscreen (6), 38.1 all four on a tray, 41.5 end card.

Products (all in stock on oliviabeauty.in, Dec 2026): Skin Purifying Face Wash 220, Clear Boost Serum 650 (stands in for the sold-out toner), Skin Sync Pink Strobe Cream 199, Ultra Protect++ SPF 50 360.
CTA: Visit Olivia at Vadodara 2027.

## Model
Anna was dropped by the client (doesn't read Indian). Casting of 21 Dec 2026, Soul 2.0, job ids:
1 3c82a63b-0ded-41e9-85be-bda553d4c714 · 2 7c401445-3cce-4a45-aaa8-2fd12726750b · 3 f77ed138-c978-406e-8c1b-fe076d08ab47
4 dffb1d1a-bf83-49cc-8f86-679a5ee25437 · 5 bda670a1-6b1f-4a6a-9504-9000253ea6a7 · 6 fd8c92bf-840e-4a69-9855-6a49a9a63a68
Round 2 (brief: Indian, fair skin, model features):
A 64259bf6-979f-45e6-a506-03c799d2dcbf · B efab1dd2-ff35-4437-a65f-4a8a9ab75be9 · C b010ce2b-cb7e-4dd4-aed2-e4fda780d445 · D b29ab0c2-fbcf-4f18-9255-3afc768eac1c (recommended)
Round 3 (softer brows, light make-up, daylight):
E b995891e-6650-4f57-80ca-d00d098553c7 · F da452e2b-70fb-411e-8e2e-ea9408f96640 · G ddaf98c9-c1b8-4367-9aea-65a2e223a2ca
H a8870323-a896-4ae5-82e2-7544ecb88cff (recommended) · I 1457009f-b2a0-4039-b2ef-11b25669f04b · J 70c8845b-4b61-4073-beca-df9cf1155e89
**Pick: H** (model/H_portrait.jpg). Character sheet model/H_sheet.jpg, made on Muse Image 2 (jobs/make_sheet.py).

## Frames
Client direction: don't swap the face into Anna's frames, generate every shot fresh with the face as reference. jobs/make_shots.py writes 28 Muse Image 2 jobs (sheet + portrait + packshots as references, $0.004 each); it replaces make_frames.py, which now only supplies the pack descriptions.
Findings: Muse Image 2 copies the Olivia labels accurately when the pack is generated in the shot, but returns the input unchanged when asked to add a pack to an existing frame. Face swaps on it went tan with brown lips; Nano Banana 2.1 swaps kept Anna's darker hands and legs. Fresh generation fixed both.
Frames are not committed (regenerate from shots.json). 

## Clips and edit
jobs/make_clips.py: 28 Muse Video 2 clips (720p, $0.90, no retakes). Talking shots a1, a2, j use reference mode with the voice slice; their audio lines up with the slice at 0.0 s offset, so clips start at 0 and the clean voiceover sits on top.
build.py cuts 44.9 s at 1080x1920, 30 fps: cuts from b to i5 snap to the music's half-beat (0.2456 s, phase 0.2045); routine voice lines run at 1.07x. Focus menu, product pop-ups, captions and end card are drawn in code.
Avoided moments: g2 1.0-2.2 s (dropper passes near the eye), i3 0.3-0.6 s (label blur). h1 has white specks on the throat, removed in fix_neck(). h2 after 2 s shows a mark on the forearm (not used).
Render: build.py WORK OUT --part i/4 (four in parallel), then --join 4. Needs scipy (cutouts) and opencv-python-headless. Cutouts: jobs/cutouts.py.
Event details on the end card come from the BBD poster: 6 & 7 January 2027, Regenta Inn by Royal Orchid Hotels, Sayajiganj, Vadodara. Label the post as AI-generated content.

## Audio
audio/vo_v1.m4a (Seed Audio 1.5, word-perfect), audio/music_v1.m4a (44.9 s electro-funk, ends on a hit). Both independent of the model's face.

## Version 2 (after client feedback, Dec 2026)
Version 1 rejected: stills look AI-made (even beige light, everything sharp, posed framing, perfect skin and brows, staged room), lip sync off, too many shots. The audio is approved; keep it.
Plan: 12 clips; Soul 2.0 photo first (jobs/make_soul_test.py), then face and product edits; character sheet in both outfits (white blouse, peach robe); a dedicated lip-sync model for the talking shots.
Soul test 1 (s1-s3): phone-camera wording, hard sun patches and a lived-in room fix the AI look. Still to fix: faces differ between frames, cream in s2 reads as a sticking plaster, the room changes.
Face match test (jobs/make_face.py, Muse Image 2, 2 images, $0.008): keeps the photo's light, room and grain; skin stays fair; brows, eyes and hair move to H. Shot 1 reads as H, shot 3 only partly. Not fixed by the edit: the gesturing hand and the blue headband tint.
Face check (jobs/face_match.py): the edited Soul photos do NOT match H (0.63 and 0.50; unrelated casting women score 0.56-0.65; version 1 frames, generated from H's reference, 0.34-0.41). Editing keeps the original woman's bone structure. Next: generate from H's reference and use the Soul photo only for light, room and camera feel.
Face test 2 (jobs/make_hface.py, 2 Muse images, $0.008): failed. h1 came back as the Soul photo almost unchanged (0.73); h3 is a new photo, realistic and closer by eye, but 0.53. Cause: the Soul photo in the references contains another face. Next: H portrait and sheet as the only face in the references, headless crops of the Soul photos for room, light and clothes.
Face test 3 (jobs/make_sd55.py, Seedream 5.5 on ArgoLink, 2 images, $0.063): works. 0.38 and 0.39 from H, realistic phone look kept. Recipe: H portrait + sheet as the only face, faceless crops of the Soul photos for room and clothes, iPhone wording. Awaiting the user's approval; then character sheets in both outfits.
Character sheets in both outfits (jobs/make_sheets2.py, Seedream 5.5, $0.051): model/H_sheet_blouse.jpg and H_sheet_robe.jpg, with pores, redness and small marks. Distance to H: smiles 0.38-0.39, neutral and talking 0.45-0.48, turned 0.44-0.53 (H's portrait is a front-on smile, so other angles score higher). Awaiting the user's approval.

## Version 2 pipeline (user's choice, 22 Dec 2026)
1. jobs/make_base.py: 11 Soul 2.0 photos ($0.0057 each) with natural light and unlabelled stand-in packs. The API queue can be slow: collect by request id (assets.json), never resubmit.
2. jobs/make_swap.py: Seedream 5.5 puts in H (outfit sheet + portrait), the outfit and the real pack, light unchanged ($0.03 each). Batch 1 (06, 08, 10): light and pose kept, packs good. Distance to the outfit sheet 0.41, 0.33, 0.37 (base photos 0.44-0.58); to H's portrait 0.48-0.52.
To fix in batch 1: 06 fingers cover FACE WASH; 08 small print under Serum garbled, headband sits like a towel; 10 cream edge looks cut out, hand darker than the face.
All 11 Soul base photos are in. 09 looks sad (change the expression to a happy one in the Seedream pass); 11 tube is upside down with a braided headband; paintings and earrings differ between shots.
Nano Banana 3 vs Seedream 5.5 (22 Dec): NB3 refused 5 of 6 requests on content review (free), including 2 of 3 after stating that both women are AI-generated; stopped there. The one result (08) follows the headband and outfit better but tidies the hair and brightens the photo; distance to the sheet 0.37 vs Seedream 0.33; both garble the smallest label print. Seedream stays the main model.
Swap batch 2 (Seedream 5.5, 6 images, $0.217), each re-rolled from its Soul base with a headband close-up as an extra reference: 03 0.42, 06 0.31, 07 0.33, 08 0.32, 10 0.39, 12 0.33 from the robe sheet. Awaiting approval as start frames. Small leftovers: 06 a finger covers SK of SKIN; 08 the tiny green-band text; 12 hoops larger than elsewhere. Next: 02, 04, 05, 09, 11, then 01 from the approved 02, then one test clip.
Swap batch 3 (Seedream 5.5, $0.27 incl. re-submitted 02 and 11): 03 re-rolled 0.38, 04 0.30, 05 0.34, 09 0.32, 11 0.32 pass; 02 passes against its own blouse sheet (0.37) but is the weakest match (0.45 to the robe sheet; frown, browner hair). My 95 s timeout killed the first 02 and 11 requests; they showed as uncharged at first but were billed later ($0.071 wasted). Never put a short timeout on argo_run.py: run it in the background. Video test prepared, not run: Seedance 2.0 Mini talking 5 s 720p with reference audio ($0.32), Muse Video 2 face wash 4 s ($0.03). Kie key still 401.
User decision (22 Dec): Muse Video 2 only for all video in this reel, no Seedance.
Muse video test ($0.068): the clip's audio is our track bit for bit, but the lips run 0.1-0.2 s ahead of it. Fix, free: studio/tools/word_align.py (pocketsphinx, offline) gives sound times, a mouth strip gives the mouth times, studio/tools/lip_retime.py re-times the picture. 02 pairs: 0.56:0.45,1.28:1.21,1.50:1.44,2.07:1.86,2.74:2.60,4.36:4.10,4.72:4.60. After it m/p/v and "actually" land; "keep" never closes. Likeness in motion: talking 0.41-0.42 (borderline), face wash 0.33. Face wash: the falling gel misses the palm, so use 2.0-3.8 s only.
User on the video test: emotion does not match, lip sync still off, gel falls beside the palm, shot 2 is not H. Confirmed: shot 2 kept the Soul woman's mouth and jaw (mouth/face 0.27 vs H 0.41 smiling, frown). Fix prepared, not run: jobs/fix_photos.json (02 from a base with the head blanked; 06 with the squeeze already done).
Fix photos ($0.059): blanking the Soul face works. 02 now 0.27 to the blouse sheet, 0.38 to the H portrait (was 0.37 / 0.51), cheerful; 06 0.32, label fully clear, gel in palm. Use the blanked-head base for shot 1 too. jobs/fix_clips.json ready (A our voice, B Muse's own voice, face wash), awaiting approval.
**Talking-shot method that works (Muse only, $0.038 per 5 s):** 1) cheerful start photo that is really H; 2) no reference audio: Muse speaks the line itself, with the lip shapes for m/b/p, f/v and "so/show/you" written into the prompt; 3) word_align.py on Muse's audio and on the approved voice; 4) lip_retime.py puts the approved voice on Muse's picture (pairs = approved time : Muse time). Shifts were 0.1 s or less because the pacing is close. All closures land. With reference audio (version A) the shapes were right but up to 0.125 s off. Likeness 0.30-0.32, face wash 0.33-0.35. In the face wash clip the smaller label lettering softens as the tube moves.

## Version 2 build (approved by the user: "build all the shots and the final edited reel")
jobs/make_v2.py writes the shot 1 photo (Seedream 5.5), 8 silent clips and 3 talking clips (Muse Video 2). $0.408 in all, no retakes. Clips go to WORK/clips2; the t* clips are re-timed to the approved voice (tools/voice_swap.py + lip_retime.py). t12 was trimmed by 0.44 s first; t02b pairs: 0.18:0.32,0.27:0.48,0.43:0.60,0.62:0.98,0.88:1.45,0.98:1.56,1.26:1.93,1.36:2.03.
build_v2.py: 13 cuts (12 shots plus a punch-in on "So, let's go!"), same audio, captions and end card as version 1. Changes: focus menu below her face, logo pop removed, real strobe cream tube pops up in shot 10.
Likeness in motion 0.27-0.42 from the outfit sheets (s05 looking up is the highest, 0.423).
Version 2 delivered (Olivia-Vadodara-2027-Reel-v2.mp4, 44.9 s, -14 LUFS). Spoken lines checked on the final file. Awaiting the user's review, the stall number and confirmation of the event details.
Client: "Vadodara" was mispronounced (heard as Badodara). Fixed with tools/voice_line.py: 4 takes in the approved voice ($0.046); take 3, prompted as Vuh-doh-duh-raa, replaces everything from "Visit" on (audio/closing_line_v2.m4a = WORK/audio/lj_v2.wav). For Indian place names, always give the voice model a phonetic spelling and check with a blind listen.

## Seedream 5.5 realism test (tumbler shot, $0.055, jobs/make_realism_test.py)
Idea from a page of long "describe a real phone photo + HEX values" prompts.
- B, Seedream only (H sheet + portrait, long scene description with skin flaws, light, phone lens traits, clutter, HEX): most real skin, closest to H (best distance to the robe sheet 0.348; reel frame 0.374). Room is invented, so it changes per image; skin a little warmer and gaze not to camera.
- A, Soul base + HEX and lens detail: no gain (0.410), larger hoops, white handle; HEX pushed the tumbler and robe colour. HEX in B did not hold the tumbler colour either: do not rely on HEX for product colours.
- One image each, so a lead, not proof. Not tested yet: a shot with a labelled product, and the same room across several shots.

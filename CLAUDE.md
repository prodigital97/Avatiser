# Avatiser / Fourthwave Studio: standing rules

## Generation provider rule (strict)

- **Higgsfield (the Higgsfield MCP connector) is for Higgsfield Soul 2.0 image generation only.** Use it for nothing else: no Seedream, Nano Banana, Seedance, Kling, Veo, Wan, upscales, reframes, presets, Marketing Studio or any other Higgsfield model or app. Its read-only calls (`balance`, `estimate_image_cost`, `jobs_wait`, `show_generation_by_ids`, `media_upload`/`media_confirm` for the casting headshot Soul needs) are allowed in support of a Soul 2.0 render.
- **Soul 2.0 can also run on the user's own Higgsfield API key** (`api.higgsfield.ai`): `python3 studio/tools/higgs_soul.py JOBS.json OUT_DIR --ledger ...`, about $0.0057 per 1080p image. The Soul-only rule applies here too.
- **ArgoLink (argolink.io) is for every other generation:** Seedream, Nano Banana label locks, all video, music and voice. Run jobs with `python3 studio/tools/argo_run.py JOBS.json OUT_DIR --ledger <project>/ledger.csv`.
- **Video is Muse Video 2.** Don't use Seedance or another video model unless the user asks for it.
- If a model isn't available on ArgoLink, stop and ask the user. Don't fall back to Higgsfield. (Kie was used before; its key stopped working in Dec 2026.)
- Check the balance and give a cost estimate before spending on either provider (`python3 studio/tools/argo_run.py --balance`, `--estimate`).
- **Keys:** on the user's computer they're in `studio/.env`; in a Claude cloud session the proxy adds them. Never ask for a key in chat and never commit one.

## Spend discipline: render the shortest clip the edit needs

Video is billed per second and the edit keeps only 1–2 s of each clip, so length is the main cost lever.
- **Default every clip to the model's minimum length** (Muse Video 2: 4 s; Kling 3.0: 3 s; MAGI-2: 4 s; Wan/HappyWan: 2 s; Seedance: 4 s).
- **Go one step longer only when the beats need it, and say why in the job list:** a two-beat action (grip then squeeze), or a start-to-end-frame move with real travel (a reveal, a landing). Don't add seconds for "handles" or safety.
- **Before rendering, write each clip's planned edit window** (e.g. "use 0.5–1.8 s"). If the window fits inside the minimum, render the minimum.
- This overrides longer defaults in skills and templates (e.g. the 8 s Seedance motion block in beauty-campaign-director).

## Ask before generating, and work in small batches

- **Ask the user before every generation round** (images or video): say what will be made, how many, on which model and the cost. An approval covers only what was described; ask again for retakes or extras.
- **Never generate a full set of images at once.** Make a small first batch (one to four), show it, and continue only after the user approves the look.

## Style tests

- The user tests ad styles across product categories. Styles are in `studio/STYLES.md`; start one with `/style-test` or `studio/tools/new_test.py`.
- Test folders ("1 By Category/…"), brand files and media stay on the user's computer and are git-ignored. Commit only the system: tools, styles, rules, prompts and notes.
- On Windows, call `python` where these docs say `python3`.

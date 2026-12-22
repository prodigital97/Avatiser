# Avatiser / Fourthwave Studio: rules for any coding agent

This file is for any AI agent working in this repo (Google Antigravity, Gemini, Codex, Claude Code…).
Read it first, then `HANDOVER.md` for where the work stands. Claude Code reads `CLAUDE.md`; the rules below are the
same, updated for the provider switch to ArgoLink.

## Repo and branch
- Repo: https://github.com/prodigital97/Avatiser
- **Active work branch: `claude/amazing-albattani-4ifhg8`.** Everything from Dec 2026 is on it and not yet merged to `main`.
  Keep working there, or merge it into `main` first if the owner asks. Don't rewrite its history.
- Commit job files, build scripts, notes, ledgers and small audio. **Never commit** API keys, `.env`, client brand photos,
  client posters, third-party audio or heavy generated media (`.gitignore` covers renders).

## Generation providers (strict)
| Provider | Use it for | How |
|---|---|---|
| **Higgsfield** | **Soul 2.0 images only** (`soul_2`, 9:16, 2k, ~0.12 credits each). Max 8 concurrent jobs. Saved character "Anna": soul_id `b878eff5-67cd-4f84-8d0a-24146019ff95`. | `python3 studio/tools/higgs_soul.py JOBS.json OUT_DIR --ledger …` (key: `HF_KEY`, about $0.0057 per 1080p image), or the Higgsfield MCP server. No other Higgsfield model. |
| **ArgoLink** (`https://argolink.io/v1`) | Everything else: Nano Banana 2.1 logo/label edits, Seedream 5.5, Muse Video 2, MAGI-2, Seedance, Kling, Seed Audio 1.5 music | `python3 studio/tools/argo_run.py JOBS.json OUT_DIR --ledger studio/projects/<slug>/ledger.csv` (key: `ARGOLINK_API_KEY`) |
| Kie (`api.kie.ai`) | Legacy runner `studio/tools/kie_run.py`; its key returned 401 in Dec 2026, so the owner moved to ArgoLink | `KIE_API_KEY` |

- **Video is Muse Video 2.** The owner doesn't want Seedance or another video model unless they ask for it.
- **Ask before every generation round** (what, how many, which model, cost) and start with one to four images. Continue only after the owner approves the look.
- If a model isn't on ArgoLink, stop and ask the owner. Don't fall back to another Higgsfield model.
- **Before spending:** check balances (`python3 studio/tools/argo_run.py --balance`, Higgsfield balance) and give a cost estimate
  (`argo_run.py JOBS.json --estimate`). When the owner asks for a price comparison, compare; don't render.
- Log every spend in the project's `ledger.csv`.

## Spend discipline: render the shortest clip the edit needs
Video is billed per second and edits keep 0.5–2 s of each clip.
- Default every clip to the model's minimum: Muse Video 2 = 4 s, MAGI-2 = 4 s, Kling 3.0 = 3 s, Wan/HappyWan = 2 s, Seedance = 4 s.
- Go longer only when the beats need it, and say why in the job file.
- Write each clip's planned edit window (e.g. `"edit_window": "use 0.5–1.8 s"`) before rendering.

## Production pattern that works (Dec 2026)
1. **Soul 2.0** frames (people, sets, stalls) with "No readable text anywhere" and empty areas where logos go.
2. **Nano Banana 2.1** (`nano-banana-2.1`, $0.02, `/v1/images/edits`): attach @image_1 the frame plus the real logo or
   screenshot. Say "Keep everything else in @image_1 exactly the same". It fixes garbled AI text too.
3. **Muse Video 2** (`muse-video-2`, $0.00756/s, 720p, 24 fps, `start_image` only; `end_image` rejected), 4 s, with one camera
   move and a guardrail line: logos and screens stay sharp, no new text, faces keep identity.
4. **Seed Audio 1.5** for original music (`POST https://argolink.io/api/v3/contents/generations`, $0.002/s). Find the beat
   onsets and cut on them. Never reuse a reference reel's audio.
5. **End cards are built in code** (PIL) from the client's real logos/poster crops. Never let a model type event details.
6. Edit with ffmpeg at 1080x1920 / 30 fps, loudness about −14 LUFS. Copy the reference reel's cut frames when given one.

## Style tests
The owner tests ad styles across product categories. Styles are in `studio/STYLES.md`; start one with the `/style-test` workflow or
`python studio/tools/new_test.py "<category>" "<brand product>" <style>`. Test folders, brand files and media live in the numbered
folders at the top ("1 By Category" and so on), stay on the owner's computer and are git-ignored.

**Realistic people with a real product (approved method, Dec 2026):** measure the reference's colours per shot → Soul 2.0 photo with that
palette and a blank stand-in product → Seedream 5.5 puts in the real product and the chosen woman, light unchanged → Muse Video 2.
Examples: `studio/projects/olivia-forgot-spf/jobs`. Music and effects: `jobs/make_audio.py` there. Spoken lines: see `olivia-routine/NOTES.md`.

## Studios
Beauty & cosmetics = **Fourthwave Studio**; everything else = **Avatiser** (see `studio/BRANDS.md`).
Skills for campaigns: `.claude/skills/beauty-campaign-director`, `.claude/skills/fashion-campaign-director` (plain SKILL.md files,
mirrored for Antigravity in `.agent/skills/`).

## Working style the owner expects
- Act; don't stall with questions. Make sensible choices and state them.
- Check every generated frame before animating it (logos legible, hands, product scale, no garbled text).
- Deliver the file, then a short summary with what was spent.
- Run Python on downloaded or untrusted files with `python3 -I`. On Windows call `python` (not `python3`) and run shell scripts from Git Bash.

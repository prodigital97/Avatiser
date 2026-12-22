# Handover: Avatiser / Fourthwave Studio → Google Antigravity

Handed over 21 Dec 2026 from a Claude Code cloud session. Rules for agents: `AGENTS.md`.

## 1. Connect (one time)
**Windows:** paste this in PowerShell. It puts the system in `Documents\Avatiser Content` and checks Python, ffmpeg and the keys. Run it again to update.
```powershell
irm https://raw.githubusercontent.com/prodigital97/Avatiser/claude/amazing-albattani-4ifhg8/handover/setup-windows.ps1 -OutFile "$env:TEMP\avatiser-setup.ps1"; powershell -ExecutionPolicy Bypass -File "$env:TEMP\avatiser-setup.ps1"
```
**Mac or Linux:** `git clone -b claude/amazing-albattani-4ifhg8 https://github.com/prodigital97/Avatiser "Avatiser Content" && cd "Avatiser Content" && bash handover/bootstrap.sh`

Then open the `Avatiser Content` folder in Claude Code or Antigravity. `CLAUDE.md`, `AGENTS.md`, the skills and the `/style-test`,
`/beauty` and `/campaign` commands load from it.

**Keys** go in `studio/.env` (git-ignored); the tools read it automatically:
`ARGOLINK_API_KEY` (images, video, sound), `HF_KEY` (Soul 2.0 photos), `KIE_API_KEY` and `POYO_API_KEY` (legacy, optional).

**Windows:**
- Run the bootstrap from Git Bash: `"C:\Program Files\Git\bin\bash.exe" handover/bootstrap.sh`. The `bash.exe` on PATH is WSL's.
- Use `python` wherever these docs say `python3`; `python3` on Windows is usually a Microsoft Store stub.
- Poster PDFs need Poppler (`winget install oschwartz10612.Poppler`, then reopen the terminal), or pass the poster as a JPG to `--poster`.
- End cards use the Inter fonts bundled in `studio/fonts/inter` (OFL), so nothing needs installing. `INTER_DIR` overrides them.

## 2. Balances at handover
- Higgsfield: about **3.52 credits** (Lite plan).
- ArgoLink: **$1.06** on 22 Dec 2026.

## 3. Finished work (latest first)
| Project | Folder | Deliverable | Status |
|---|---|---|---|
| Olivia "Forgot something?" sunscreen reel (13 s, 9:16) | `studio/projects/olivia-forgot-spf` | Story film, end card for Vadodara 2027 | Delivered for review. Offered: redo the lift clip with a more worried look ($0.03). Event details and stall number to confirm. |
| Olivia 4-step routine reel v2 (44.9 s, 9:16) | `studio/projects/olivia-routine` | Creator talking reel with model H | Delivered |
| Bluesky × BBD Vadodara "Official Nail Care Partner" reel (12.8 s, 9:16) | `studio/projects/bluesky-bbd` | Beat-for-beat remake of the client's reference: bottle tower bursts into gel splashes, stall reveal, brush close-up, nails admired, glitter swirl into a black-and-gold poster | Delivered |
| ReSpark × BBD Vadodara exhibitor video v2 (14.6 s, 9:16) | `studio/projects/respark-bbd` | Hook, stall, 6 features with real ReSpark screens, "Trusted by" wall, end card | Delivered. **Stall number unknown**: rebuild with `--stall "Stall No. X"` when known. Ask ReSpark to OK the client-logo wall. |
| BBD Vadodara 2027 promo reel (14.33 s) | `studio/projects/bbd-vadodara` | Frame-exact remake of the Pinterest reference: phone-call opener, 16 Muse shots with real partner logos, poster-built end card | Delivered |
| Fourthwave social hooks + Anna hooks | `studio/projects/fourthwave-social` (`ANNA_HOOKS.md`, `exact.py`) | NOAK, Skinbell, Nu Skin hooks; Anna hook 05 on MAGI-2 and Muse | Delivered |
| Earlier: IKONIC, Skin Miracle, Nu Skin, Olivia, NOAK, Cosmoprof film, presenter casting, Nail Supplies plan | `studio/projects/*`, `studio/research/*` | see each folder's notes | Delivered |

## 4. Rebuild any finished video
Generated media isn't in git. Each new project has an `assets.json` (ArgoLink video ids, Higgsfield CDN frames, site images,
poster crop boxes) plus the music as `.m4a` in the repo:
```bash
python3 studio/tools/recover_assets.py studio/projects/bbd-vadodara/assets.json work/bbd --poster <BBD poster PDF>
python3 -I studio/projects/bbd-vadodara/build.py work/bbd out/BBD-Vadodara-2027-Reel.mp4

python3 studio/tools/recover_assets.py studio/projects/respark-bbd/assets.json work/respark --poster <BBD poster PDF>
python3 -I studio/projects/respark-bbd/build.py work/respark work/respark/logos/bbd.png out/ReSpark-BBD.mp4 [--stall "Stall No. 12"]

python3 studio/tools/recover_assets.py studio/projects/bluesky-bbd/assets.json work/bluesky --poster <BBD poster PDF>
# end card also needs work/bluesky/edits/b_logo.png + b_products.png: re-run jobs/bluesky_assets.json (about $0.06) if you don't have them
python3 -I studio/projects/bluesky-bbd/build.py work/bluesky out/Bluesky-BBD.mp4
```
Tested end to end on 21 Dec 2026. The BBD poster PDF is the client's file (`BBDVadodara2027A5PrintAGBSA.pdf`); it isn't committed.
Higgsfield CDN and ArgoLink downloads may expire eventually; keep your own copy of the final MP4s.
The Nano Banana-edited stills weren't kept, but the Muse clips already contain them. Re-animating a shot means redoing its edit
(job files in `jobs/`).

## 5. Open items waiting on the owner
- ReSpark: stall number; any show offer; permission for client logos.
- Fourthwave presenter casting: shortlist A2 / C2 / D2 / E2 / F1, A2 recommended. Not picked yet.
- Anna hooks: animate the other seven (MAGI-2 vs Muse Video 2 decision); optional Muse reference-video test.
- Olivia full reel: needs `Fourthwave-All-Images.zip` and the music re-uploaded (lost when the old container reset).
- Older: Cosmoprof sound redo, Nail Supplies sample, Astia grade test (`studio/tools/beauty_grade.py`), GYK hook.

## 6. Tool map
| Tool | Purpose |
|---|---|
| `studio/tools/argo_run.py` | ArgoLink jobs (images, videos), `--balance`, `--estimate`, `--upload`, ledger |
| `studio/tools/recover_assets.py` | Rebuild a work folder from `assets.json` |
| `studio/projects/*/build.py` | Per-project edit: cuts, captions, end card, music |
| `studio/projects/fourthwave-social/exact.py` | Frame-exact reel builder from reference templates |
| `studio/tools/beauty_grade.py` | Beauty colour grade (Fuji Astia about 45%) |
| `studio/tools/kie_run.py`, `poyo_run.py` | Legacy providers |
| `node studio/studio.js new/compile/render/status <slug>` | Campaign engine (see `studio/README.md`) |
| `.claude/skills/*` (mirrored in `.agent/skills/`) | Beauty and fashion campaign directors |

Job files use `$SCRATCH` as the work-folder placeholder: `sed "s#\$SCRATCH#$PWD/work#g" jobs/x.json > /tmp/x.json`.

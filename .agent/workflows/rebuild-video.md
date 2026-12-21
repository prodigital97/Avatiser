---
description: Recover assets and rebuild a finished project video (bbd-vadodara or respark-bbd)
---
1. Ask which project and for the client poster PDF path if the project's assets.json has poster_crops.
2. `python3 studio/tools/recover_assets.py studio/projects/<slug>/assets.json work/<short> --poster <poster>`
3. Run the project's `build.py` exactly as shown in HANDOVER.md section 4 (add `--stall` for ReSpark if the owner gives a stall number).
4. Check the output length and frame count with ffprobe and show the owner the file.

# Avatiser / Fourthwave Studio: standing rules

## Generation provider rule (strict)

- **Higgsfield (the Higgsfield MCP connector) is for Higgsfield Soul 2.0 image generation only.** Use it for nothing else: no Seedream, Nano Banana, Seedance, Kling, Veo, Wan, upscales, reframes, presets, Marketing Studio or any other Higgsfield model or app. Its read-only calls (`balance`, `estimate_image_cost`, `jobs_wait`, `show_generation_by_ids`, `media_upload`/`media_confirm` for the casting headshot Soul needs) are allowed in support of a Soul 2.0 render.
- **Kie (api.kie.ai) is for every other generation:** Seedream, Nano Banana Pro label locks, Seedance and all other video, Kling, Flux, upscales. Run jobs with `python3 studio/tools/kie_run.py JOBS.json OUT_DIR --ledger studio/projects/<slug>/ledger.csv`. The session proxy injects the Kie key; never ask for it in chat.
- If a model isn't available on Kie, stop and ask the user. Don't fall back to Higgsfield.
- Check the balance and give a cost estimate before spending on either provider (`mcp__Higgsfield__balance`, `python3 studio/qa/qa.py balance`).

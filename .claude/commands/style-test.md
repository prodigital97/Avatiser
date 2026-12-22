---
description: Test an ad style on a product (makes the folder and brief, then proposes the first small batch with its cost)
argument-hint: <category, brand and product or link, style name or reference reel link>
---
Request: $ARGUMENTS

1. Read `AGENTS.md`, then `studio/STYLES.md`. If no style is named and there is no reference link, suggest the two best fits for the product and ask which one.
2. If there is a product link, read its name, size and price, and look at the pack photos.
3. Run `python studio/tools/new_test.py "<category>" "<brand product>" <style> --brand "<brand>" --ref "<link>"` and fill in `BRIEF.md`.
4. For a reference reel, note its cuts, shot order, light and measured colours. Never reuse its audio.
5. Check the balance, then propose a first batch of one to four images: what, how many, which model, total cost. Generate only after the owner says yes.
6. Keep images, clips, sound, job files and the final in the test's folder. Log spend in a `ledger.csv` there.
7. When it's finished, update the row in `Style Tests.csv` and the result in `BRIEF.md`. If the owner likes a new style, add it to `studio/STYLES.md`.

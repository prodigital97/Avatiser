---
description: Resume Avatiser / Fourthwave Studio work from the handover
---
1. Run `git status` and `git log --oneline -5`; make sure the branch is `claude/amazing-albattani-4ifhg8` and up to date (`git pull --ff-only`).
2. Read `AGENTS.md` and `HANDOVER.md` in full.
3. Load keys: `set -a; . studio/.env; set +a`. Check `python3 studio/tools/argo_run.py --balance` and the Higgsfield balance.
4. Summarise for the owner, in a few lines: balances, the open items in HANDOVER.md section 5, and ask which to pick up.
5. For any new video, follow the production pattern in AGENTS.md: estimate first, minimum clip lengths, edit windows, ledger entries, commit job files and notes (no media).

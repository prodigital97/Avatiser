#!/usr/bin/env bash
# Connect a machine to the Avatiser repo for Google Antigravity (or any agent) and check the toolchain.
# Usage: bash handover/bootstrap.sh            (inside a clone)
#        curl -fsSL <raw url of this file> | bash   (clones into ./Avatiser)
set -euo pipefail
REPO_URL="${REPO_URL:-https://github.com/prodigital97/Avatiser.git}"
BRANCH="${BRANCH:-claude/amazing-albattani-4ifhg8}"

if git rev-parse --show-toplevel >/dev/null 2>&1 && [ -f "$(git rev-parse --show-toplevel)/AGENTS.md" ]; then
  cd "$(git rev-parse --show-toplevel)"
else
  [ -d Avatiser/.git ] || git clone "$REPO_URL" Avatiser
  cd Avatiser
fi
git fetch origin "$BRANCH"
git checkout "$BRANCH" 2>/dev/null || git checkout -b "$BRANCH" "origin/$BRANCH"
git pull --ff-only origin "$BRANCH"
echo "repo: $(pwd)  branch: $(git branch --show-current)  head: $(git log -1 --format='%h %s')"

ok=1
command -v python3 >/dev/null || { echo "MISSING python3"; ok=0; }
command -v ffmpeg  >/dev/null || { echo "MISSING ffmpeg  (macOS: brew install ffmpeg)"; ok=0; }
command -v pdftoppm >/dev/null || echo "optional: pdftoppm for poster PDFs (macOS: brew install poppler)"
command -v node >/dev/null || echo "optional: node for studio/studio.js"
python3 -c "import PIL, numpy" 2>/dev/null || python3 -m pip install --user pillow numpy

[ -f studio/.env ] || { cp studio/.env.example studio/.env; echo "created studio/.env: add ARGOLINK_API_KEY there"; }
set -a; . studio/.env; set +a
if [ -n "${ARGOLINK_API_KEY:-}" ]; then python3 studio/tools/argo_run.py --balance || true
else echo "ARGOLINK_API_KEY not set yet (studio/.env)"; fi

[ "$ok" = 1 ] && echo "Ready. Open this folder in Antigravity and run the /resume workflow (or read HANDOVER.md)."

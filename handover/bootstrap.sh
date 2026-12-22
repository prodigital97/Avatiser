#!/usr/bin/env bash
# Connect a machine to the Avatiser repo for Google Antigravity (or any agent) and check the toolchain.
# Usage: bash handover/bootstrap.sh            (inside a clone)
#        curl -fsSL <raw url of this file> | bash   (clones into ./Avatiser)
# Windows: run it from Git Bash ("C:\Program Files\Git\bin\bash.exe"), not the WSL bash.exe on PATH.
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
# Windows has "python" (python3 is often a Microsoft Store stub that does nothing)
PY=""; for c in python3 python py; do "$c" -c "import sys; assert sys.version_info >= (3, 9)" 2>/dev/null && { PY=$c; break; }; done
[ -n "$PY" ] && echo "python: $PY ($("$PY" --version 2>&1))" || { echo "MISSING Python 3.9+"; ok=0; PY=python3; }
command -v ffmpeg  >/dev/null || { echo "MISSING ffmpeg  (macOS: brew install ffmpeg · Windows: winget install Gyan.FFmpeg)"; ok=0; }
command -v pdftoppm >/dev/null || echo "optional: pdftoppm for poster PDFs (macOS: brew install poppler · Windows: winget install oschwartz10612.Poppler) or pass the poster as a JPG"
command -v node >/dev/null || echo "optional: node for studio/studio.js"
"$PY" -c "import PIL, numpy, cv2, scipy" 2>/dev/null || "$PY" -m pip install --user -r studio/requirements.txt

[ -f studio/.env ] || { cp studio/.env.example studio/.env; echo "created studio/.env: add ARGOLINK_API_KEY there"; }
set -a; . <(tr -d "\r" < studio/.env); set +a   # tolerate Notepad CRLF line endings
if [ -n "${ARGOLINK_API_KEY:-}" ]; then "$PY" studio/tools/argo_run.py --balance || true
else echo "ARGOLINK_API_KEY not set yet (studio/.env)"; fi

[ "$ok" = 1 ] && echo "Ready. Open this folder in Antigravity and run the /resume workflow (or read HANDOVER.md)."

#!/usr/bin/env bash
set -euo pipefail

BRANCH="feature/codespaces-dev-environment"

if ! git rev-parse --is-inside-work-tree >/dev/null 2>&1; then
  echo "ERROR: Run this command inside the roblox-ai-content-factory repository."
  exit 1
fi

CURRENT_BRANCH="$(git branch --show-current)"
if [[ "$CURRENT_BRANCH" != "$BRANCH" ]]; then
  echo "ERROR: Expected branch '$BRANCH' but found '$CURRENT_BRANCH'."
  echo "Switch to the project work branch first; this script will not update main."
  exit 1
fi

if [[ -n "$(git status --porcelain)" ]]; then
  echo "ERROR: Local changes detected. Commit or safely stash them before updating."
  exit 1
fi

echo "1/4 — Updating the approved project branch..."
git pull --ff-only origin "$BRANCH"

echo "2/4 — Refreshing local Python package..."
python -m pip install -e .

echo "3/4 — Running ready workstation tasks for the latest episode..."
python -m factory run --max-tasks 12

echo "4/4 — Showing latest episode status..."
python -m factory status

echo "UPDATE COMPLETE — no new episode was created and nothing was uploaded or published."

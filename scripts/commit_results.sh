#!/usr/bin/env bash
# Commit paper-trader results back to the default branch. No secrets. Safe if nothing changed.
# Copies results aside first so a reset to origin/main cannot throw away this job's output.
set -u
LABEL="${1:-results}"
git config user.name "paper-trader"
git config user.email "41898282+github-actions[bot]@users.noreply.github.com"

RESULT_FILES="session.json state.json trades.log runtime_cache.json recap.md bot.stdout heartbeat smoke-session.json"
STASH_DIR=$(mktemp -d /tmp/paper-results.XXXXXX)
for f in $RESULT_FILES; do
  if [ -e "$f" ]; then
    mkdir -p "$STASH_DIR/$(dirname "$f")"
    cp -a "$f" "$STASH_DIR/$f"
  fi
done
if [ -d smoke-out ]; then
  cp -a smoke-out "$STASH_DIR/smoke-out"
fi

git fetch origin
DEFAULT_BRANCH=$(git symbolic-ref refs/remotes/origin/HEAD 2>/dev/null | sed 's@^refs/remotes/origin/@@')
DEFAULT_BRANCH="${DEFAULT_BRANCH:-main}"
# Move to the latest default branch without keeping the trigger SHA.
# Discard only git-tracked checkout state; job output lives in $STASH_DIR.
git checkout -B "$DEFAULT_BRANCH" "origin/$DEFAULT_BRANCH"
git reset --hard "origin/$DEFAULT_BRANCH"

# Restore this job's results on top of the latest branch tip.
if [ -d "$STASH_DIR" ]; then
  # copy files back, including hidden none; -T for directory merge
  cp -a "$STASH_DIR"/. ./
fi

git add -A -- $RESULT_FILES smoke-out 2>/dev/null || true

if git diff --cached --quiet; then
  echo "No result files to commit."
  exit 0
fi

git commit -m "paper-trader: $(date -u +%Y-%m-%dT%H:%M:%SZ) ${LABEL}"
if ! git push origin "$DEFAULT_BRANCH"; then
  git pull --rebase --autostash origin "$DEFAULT_BRANCH"
  git push origin "$DEFAULT_BRANCH"
fi
echo "Pushed ${LABEL} to ${DEFAULT_BRANCH}."

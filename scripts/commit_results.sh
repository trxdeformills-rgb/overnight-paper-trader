#!/usr/bin/env bash
# Commit paper-trader results back to the default branch. No secrets. Safe if nothing changed.
# Copies results aside first so a reset to origin/main cannot throw away this job's output.
# Adds only paths that exist (a missing pathspec would otherwise abort the whole git add).
set -u
LABEL="${1:-results}"
git config user.name "paper-trader"
git config user.email "41898282+github-actions[bot]@users.noreply.github.com"

RESULT_FILES="session.json state.json trades.log runtime_cache.json recap.md bot.stdout heartbeat smoke-session.json smoke-out"
STASH_DIR=$(mktemp -d /tmp/paper-results.XXXXXX)
for f in $RESULT_FILES; do
  if [ -e "$f" ]; then
    mkdir -p "$STASH_DIR/$(dirname "$f")"
    cp -a "$f" "$STASH_DIR/$f"
    echo "stashed $f"
  fi
done

git fetch origin
DEFAULT_BRANCH=$(git symbolic-ref refs/remotes/origin/HEAD 2>/dev/null | sed 's@^refs/remotes/origin/@@')
DEFAULT_BRANCH="${DEFAULT_BRANCH:-main}"
git checkout -B "$DEFAULT_BRANCH" "origin/$DEFAULT_BRANCH"
git reset --hard "origin/$DEFAULT_BRANCH"

if [ -d "$STASH_DIR" ]; then
  cp -a "$STASH_DIR"/. ./
fi

added=0
for f in $RESULT_FILES; do
  if [ -e "$f" ]; then
    git add -- "$f"
    echo "staged $f"
    added=1
  fi
done

if [ "$added" -eq 0 ] || git diff --cached --quiet; then
  echo "No result files to commit. Workspace:"
  ls -la
  exit 0
fi

git commit -m "paper-trader: $(date -u +%Y-%m-%dT%H:%M:%SZ) ${LABEL}"
if ! git push origin "$DEFAULT_BRANCH"; then
  git pull --rebase --autostash origin "$DEFAULT_BRANCH"
  git push origin "$DEFAULT_BRANCH"
fi
echo "Pushed ${LABEL} to ${DEFAULT_BRANCH}."

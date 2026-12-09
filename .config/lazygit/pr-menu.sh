#!/bin/sh
# Stale-while-revalidate: print cached open PRs now, refresh cache in background.
# First run per repo (no cache) blocks on the fetch.
root="$(git rev-parse --show-toplevel)" || exit 1
dir="$HOME/.cache/lazygit-pr-menu"
f="$dir/$(printf %s "$root" | shasum | cut -c1-16).txt"
mkdir -p "$dir"

fetch() {
  gh pr list --state open --limit 100 --json number,title,headRefName \
    --jq '.[] | "#\(.number): \(.title) - \(.headRefName)"' > "$f.tmp" \
    && mv "$f.tmp" "$f"
}

if [ -f "$f" ]; then
  cat "$f"
  (fetch >/dev/null 2>&1 &)
else
  fetch && cat "$f"
fi

#!/usr/bin/env bash
# Report what changed in the upstream repo (saadmaz/IIT-L6-Year4) for Applied AI
# since the commit recorded in UPSTREAM.md, and how each file maps into this repo.
# It never copies or overwrites anything: this repo is the standard, so decide per
# file, then import with:  git checkout upstream-main -- "<upstream path>" && git mv ...
# Usage: scripts/upstream-sync.sh            (fetches upstream first)
set -euo pipefail
cd "$(dirname "$0")/.."
P="Applied AI - 6COSC020C.1"
MAP=scripts/upstream-map.tsv
last=$(grep -o 'Last reviewed upstream commit: `[0-9a-f]*`' UPSTREAM.md | grep -o '[0-9a-f]\{7,\}')
git fetch upstream --quiet
head=$(git rev-parse --short upstream/main)
echo "Upstream main: $head   last reviewed: $last"
if [ "$head" = "$last" ]; then echo "Nothing new upstream."; exit 0; fi
echo; echo "Applied AI changes since $last:"
git diff --name-status "$last" upstream/main -- "$P" | while IFS=$'\t' read -r st path rest; do
  rel="${path#"$P"/}"
  dst=$(awk -F'\t' -v s="$rel" '$1==s {print $2}' "$MAP")
  if [ -n "$dst" ]; then echo "  $st  $rel  ->  $dst  (already mapped: compare before re-importing)"
  else echo "  $st  $rel  ->  NOT MAPPED (review: import, or list as skipped in UPSTREAM.md)"; fi
done
echo; echo "Other modules changed upstream (ignored): $(git diff --name-only "$last" upstream/main | grep -vc "^$P/" || true) files"
echo "When done, update 'Last reviewed upstream commit' in UPSTREAM.md to $head."

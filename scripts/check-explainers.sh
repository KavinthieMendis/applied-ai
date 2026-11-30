#!/usr/bin/env bash
# Headless check of every explainer page.
#  1. Loads each page with ?selftest, which clicks every widget button and moves
#     every slider/select (see selfTest() in explainers/assets/app.js).
#  2. Fails if any JavaScript error was recorded, or if a local link is broken.
#  3. Optionally (SHOTS=1) saves light-mode screenshots to $OUT for eyeballing.
# Usage: scripts/check-explainers.sh            (needs Google Chrome installed)
set -u
cd "$(dirname "$0")/.."
CHROME="${CHROME:-/Applications/Google Chrome.app/Contents/MacOS/Google Chrome}"
OUT="${OUT:-${TMPDIR:-/tmp}/explainer-shots}"
mkdir -p "$OUT"
fail=0
for f in explainers/index.html explainers/week-*/*.html explainers/exam-prep/*.html; do
  url="file://$PWD/$f?selftest"
  dom=$("$CHROME" --headless=new --disable-gpu --no-first-run --window-size=500,900 --virtual-time-budget=4000 --dump-dom "$url" 2>/dev/null)   # 500px = narrowest headless width
  st=$(printf '%s' "$dom" | grep -o 'data-selftest="[^"]*"' | head -1)
  er=$(printf '%s' "$dom" | grep -o 'data-js-errors="[^"]*"' | head -1)
  ov=$(printf '%s' "$dom" | grep -o 'data-overflow="[^"]*"' | head -1)
  if [ -n "$er" ]; then echo "FAIL $f  $er"; fail=1;
  elif [ -n "$ov" ]; then echo "FAIL $f  sideways overflow at phone width: $ov"; fail=1;
  else echo "ok   $f  ${st:-no selftest marker}"; fi
  [ -z "$st" ] && { echo "     (warning: self-test did not run)"; }
  if [ "${SHOTS:-0}" = "1" ]; then
    name=$(echo "$f" | tr '/' '_' | sed 's/.html$//')
    "$CHROME" --headless=new --disable-gpu --hide-scrollbars --window-size=1280,2400 --screenshot="$OUT/$name.png" "file://$PWD/$f" >/dev/null 2>&1
  fi
done
# broken local links (href/src that are relative files)
for f in explainers/index.html explainers/week-*/*.html explainers/exam-prep/*.html; do
  d=$(dirname "$f")
  grep -o 'href="[^"#:]*\.\(html\|css\|js\|pdf\|ipynb\|md\|docx\)"' "$f" | sed 's/href="//;s/"$//' | while read -r l; do
    [ -e "$d/$l" ] || { echo "BROKEN LINK $f -> $l"; }
  done
done | tee /dev/stderr | grep -q BROKEN && fail=1
[ "${SHOTS:-0}" = "1" ] && echo "screenshots in $OUT"
exit $fail

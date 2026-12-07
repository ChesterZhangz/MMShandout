#!/usr/bin/env bash
# bash build.sh [name ...]: the specimen documents, two passes each, into build/.
set -uo pipefail
cd "$(dirname "$0")"
mkdir -p build
docs=("$@"); [ ${#docs[@]} -eq 0 ] && docs=(lesson-teacher lesson-student sheet-teacher sheet-student workbook-teacher workbook-student paper-teacher paper-student)
for d in "${docs[@]}"; do
  for pass in 1 2 3; do
    TEXINPUTS=.:..: xelatex -interaction=nonstopmode -halt-on-error -file-line-error -output-directory=build "$d.tex" >/dev/null 2>&1 || { echo "$d: ERROR"; grep -m3 -A4 '^\./\|^!' "build/$d.log"; continue 2; }
  done
  w=$(grep -c 'Overfull\|Underfull\|undefined\|Missing character\|multiply' "build/$d.log")
  echo "$d: $(grep -o 'Output written.*' build/$d.log) warnings=$w"
done

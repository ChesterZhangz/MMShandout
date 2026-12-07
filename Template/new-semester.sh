#!/usr/bin/env bash
# Create a semester folder from Template/semester-skeleton (STYLE-GUIDE.md, section 2).
#
#   bash Template/new-semester.sh FOLDER TERM SERIES BOOK ENGLISH MARK YEAR PALETTE
#   bash Template/new-semester.sh 2027Fall 2027年秋季 一轮复习 一轮复习讲义 \
#     "FIRST ROUND REVIEW HANDOUTS" "FALL 2027" 2027 fall
#
# PALETTE is a family of styles/mms.sty (fall, winter, spring, …); lessons use
# its numbered variants (fall-1, fall-2, …). Afterwards write book/structure.tex,
# the cover emblem and epigraph in book/, and the lessons.
set -euo pipefail
template_dir="$(cd "$(dirname "$0")" && pwd)"
usage() { sed -n '2,10p' "$0" >&2; exit 2; }
[[ $# -eq 8 ]] || usage
folder="$1" term="$2" series="$3" book="$4" english="$5" mark="$6" year="$7" palette="$8"
target="$template_dir/../$folder"
[[ -e "$target" ]] && { printf '%s already exists\n' "$target" >&2; exit 1; }
cp -R "$template_dir/semester-skeleton" "$target"
find "$target" -type f \( -name '*.tex' -o -name '*.sh' -o -name '*.md' \) -print0 |
  while IFS= read -r -d '' f; do
    sed -i '' -e "s/@SEMESTER@/$folder/g" -e "s/@TERM@/$term/g" -e "s/@SERIES@/$series/g" \
      -e "s/@BOOK@/$book/g" -e "s/@ENGLISH@/$english/g" -e "s/@MARK@/$mark/g" \
      -e "s/@YEAR@/$year/g" -e "s/@PALETTE@/$palette/g" "$f"
  done
printf 'Created %s\n' "$target"

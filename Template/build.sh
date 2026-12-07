#!/usr/bin/env bash
# Shared build for every semester folder (2026Fall, 2027Winter, ...).
#   bash Template/build.sh <semester-dir> [all|lessons|books|singles|<Book>|<Lessons/LessonNN/entry>]
# lessons : compile every lesson entry named in book/units-*.tex in book mode
# books   : assemble MMS1/MMS2 teacher and student books from those lessons
# singles : compile the same entries as standalone handouts (with footers)
# The style is ../styles/mms.sty (STYLE-GUIDE.md). HANDOUT_BOOK_NAME names the
# books in output/pdf (default 一轮复习讲义).
set -euo pipefail

template_dir="$(cd "$(dirname "$0")" && pwd)"
semester_dir="$(cd "${1:?semester directory required}" && pwd)"
target="${2:-all}"
semester="$(basename "$semester_dir")"
jobs="${HANDOUT_JOBS:-4}"
cohort="${HANDOUT_COHORT:-2025}"   # students' cohort, the prefix of single-lesson PDF names
book_name="${HANDOUT_BOOK_NAME:-一轮复习讲义}"
styles_dir="$(cd "$template_dir/../styles" && pwd)"
export TEXINPUTS=".:$semester_dir:$styles_dir:${TEXINPUTS:-}"

run_latexmk() {  # work_dir jobname source
  local work_dir="$1" jobname="$2" source="$3"
  mkdir -p "$work_dir"
  (cd "$semester_dir" && TEXMFOUTPUT="$work_dir" latexmk -norc -xelatex \
    -interaction=nonstopmode -halt-on-error -file-line-error \
    -outdir="$work_dir" -jobname="$jobname" "$source" >"$work_dir/build.txt" 2>&1) || {
      printf 'FAILED %s (log: %s/build.txt)\n' "$jobname" "$work_dir" >&2
      tail -n 30 "$work_dir/build.txt" >&2
      return 1
    }
}

lesson_entries() {
  grep -ohE 'Lessons/Lesson[0-9]+/[A-Za-z0-9-]+' "$semester_dir"/book/units-*.tex | LC_ALL=C sort -u
}

pdf_name() {  # LessonNN mms1-student -> 2025MMS1-L9; LessonNN mms1-teacher -> 2025MMS1-L9-教师版
  local lesson="$1" entry="$2" num cls
  [[ "$lesson" =~ ^Lesson0*([0-9]+)$ ]] || { printf '%s' "$entry"; return; }
  num="${BASH_REMATCH[1]}"
  [[ "$entry" =~ ^mms([12])-(teacher|student)$ ]] || { printf '%s' "$entry"; return; }
  cls="${BASH_REMATCH[1]}"
  if [[ "${BASH_REMATCH[2]}" == teacher ]]; then
    printf '%sMMS%s-L%s-教师版' "$cohort" "$cls" "$num"
  else
    printf '%sMMS%s-L%s' "$cohort" "$cls" "$num"
  fi
}

build_lesson() {  # Lessons/LessonNN/entry  [book|single]
  local entry="$1" mode="${2:-book}" name work_dir wrapper
  name="$(basename "$entry")"
  work_dir="$semester_dir/build/$mode/$entry"
  mkdir -p "$work_dir"
  wrapper="$work_dir/$name-$mode.tex"
  if [[ "$mode" == book ]]; then
    printf '%s\n' '\def\MMSBound{}' "\\input{$entry.tex}" >"$wrapper"
  else
    printf '%s\n' "\\input{$entry.tex}" >"$wrapper"
  fi
  run_latexmk "$work_dir" "$name" "$wrapper"
  if [[ "$mode" == book ]]; then
    mkdir -p "$semester_dir/build/lessons/$(dirname "$entry")"
    cp "$work_dir/$name.pdf" "$semester_dir/build/lessons/$entry.pdf"
  else
    local lesson_dir
    lesson_dir="$(basename "$(dirname "$entry")")"
    mkdir -p "$semester_dir/output/pdf/lessons/$lesson_dir"
    cp "$work_dir/$name.pdf" "$semester_dir/output/pdf/lessons/$lesson_dir/$(pdf_name "$lesson_dir" "$name").pdf"
  fi
  printf 'ok %s (%s)\n' "$entry" "$mode"
}

build_book() {  # MMS1-Teacher | MMS1-Student | MMS2-Teacher | MMS2-Student
  local book="$1" class edition label
  class="${book%%-*}"; edition="${book#*-}"
  [[ "$edition" == Teacher ]] && label='教师版' || label='学生版'
  run_latexmk "$semester_dir/build/books/$book" "$book" "$book.tex"
  mkdir -p "$semester_dir/output/pdf"
  cp "$semester_dir/build/books/$book/$book.pdf" \
    "$semester_dir/output/pdf/$semester-$class-$book_name-$label.pdf"
  printf 'ok %s -> output/pdf/%s-%s-%s-%s.pdf\n' "$book" "$semester" "$class" "$book_name" "$label"
}

books() {
  local book
  for book in MMS1-Teacher MMS1-Student MMS2-Teacher MMS2-Student; do
    [[ -f "$semester_dir/$book.tex" ]] && build_book "$book"
  done
}

parallel_lessons() {  # mode
  lesson_entries | xargs -P "$jobs" -I{} bash "$template_dir/build.sh" "$semester_dir" "{}" "$1"
}

case "$target" in
  all) parallel_lessons book; books ;;
  lessons) parallel_lessons book ;;
  singles) parallel_lessons single ;;
  books) books ;;
  MMS[12]-Teacher|MMS[12]-Student) build_book "$target" ;;
  Lessons/*) build_lesson "$target" "${3:-book}" ;;
  *) printf 'Unknown target: %s\n' "$target" >&2; exit 2 ;;
esac

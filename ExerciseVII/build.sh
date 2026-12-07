#!/usr/bin/env bash
# Builds the ExerciseVII homework books: MMS1 (proof book) and MMS2, each in a
# student and a teacher edition, plus single-Exercise previews.
#   bash build.sh [all|MMS1|MMS2|MMS1-student|MMS1-teacher|MMS2-student|MMS2-teacher]
#   bash build.sh unit <MMS1|MMS2> <NN> [student|teacher]
# The style is ../styles/mms.sty (STYLE-GUIDE.md).
set -euo pipefail
project_root="$(cd "$(dirname "$0")" && pwd)"
styles_dir="$(cd "$project_root/../styles" && pwd)"
cd "$project_root"
export TEXINPUTS=".:$project_root:$styles_dir:${TEXINPUTS:-}"

# build_one <work dir> <entry .tex> <job name> <copy to output: yes|no>
build_one() {
  local work_dir="$project_root/build/$1" source_doc="$2" output_name="$3" publish="$4"
  mkdir -p "$work_dir" "$project_root/output/pdf"
  TEXMFOUTPUT="$work_dir" \
    latexmk -norc -xelatex -interaction=nonstopmode -halt-on-error \
      -file-line-error -outdir="$work_dir" -jobname="$output_name" \
      "$source_doc" >"$work_dir/build.txt" 2>&1 || {
        tail -n 60 "$work_dir/build.txt"
        return 1
      }
  if [[ "$publish" == yes ]]; then
    cp "$work_dir/$output_name.pdf" "$project_root/output/pdf/$output_name.pdf"
  fi
  printf '%s\n' "$work_dir/$output_name.pdf"
}

book() { # book <MMS1|MMS2> <student|teacher>
  local class="$1" edition="$2" label entry
  if [[ "$edition" == teacher ]]; then label=教师版; entry="$class-Teacher.tex"
  else label=学生版; entry="$class-Student.tex"; fi
  build_one "$class-$edition" "$entry" "ExerciseVII-$class-课后作业-$label" yes
}

# unit <MMS1|MMS2> <NN> [student|teacher]: one Exercise (a preview, not published).
unit() {
  local class="$1" nn="$2" edition="${3:-teacher}" dir="$project_root/build/unit-$1-$2-${3:-teacher}"
  local folder=Exercises; [[ "$class" == MMS2 ]] && folder=Exercises-MMS2
  mkdir -p "$dir"
  printf '%s\n' '\documentclass[11pt,oneside,fontset=none]{ctexbook}' \
    "\\usepackage[$edition]{mms}" "\\MMSSetup{class=$class}" '\input{book/config}' \
    '\begin{document}' "\\includeunit{$nn}{$folder/Exercise$nn/content}" '\end{document}' >"$dir/entry.tex"
  build_one "unit-$class-$nn-$edition" "$dir/entry.tex" "$class-Exercise$nn-$edition" no
}

case "${1:-all}" in
  all) for c in MMS1 MMS2; do book "$c" student; book "$c" teacher; done ;;
  MMS1|MMS2) book "$1" student; book "$1" teacher ;;
  MMS1-student|MMS1-teacher|MMS2-student|MMS2-teacher) book "${1%-*}" "${1#*-}" ;;
  unit) unit "$2" "$3" "${4:-teacher}" ;;
  *) printf '%s\n' 'Usage: bash build.sh [all|MMS1|MMS2|MMS1-student|...|unit <MMS1|MMS2> <NN> [student|teacher]]' >&2; exit 2 ;;
esac

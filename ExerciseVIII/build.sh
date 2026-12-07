#!/usr/bin/env bash
# Builds the ExerciseVIII homework book (both classes): the student and the
# teacher edition, each in its own build/<edition> folder, and single sets.
#   bash build.sh [all|student|teacher|unit <NN> [student|teacher]]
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

# write_labels <aux> <out>: the \newlabel lines of a whole book, for a unit
# compiled by itself (its teacher.tex or student.tex, \booklabels in mms-book.sty).
write_labels() {
  { printf '%s\n' '% The labels of the whole book, written by build.sh after each build: a unit' \
      '% compiled by itself takes from here the numbers of the labels outside it.'
    grep '^\\newlabel' "$1" || true; } >"$2"
}
book() { # book <student|teacher>
  if [[ "$1" == teacher ]]; then
    build_one teacher Teacher.tex "ExerciseVIII-课后作业-教师版" yes
    write_labels "$project_root/build/teacher/ExerciseVIII-课后作业-教师版.aux" "$project_root/book/labels-teacher.tex"
  else
    build_one student Student.tex "ExerciseVIII-课后作业-学生版" yes
    write_labels "$project_root/build/student/ExerciseVIII-课后作业-学生版.aux" "$project_root/book/labels-student.tex"
  fi
}

# unit <NN> <student|teacher>: one set by itself (a preview, not published).
unit() { # from the entry in the folder of the set (Template/tools/unit_entries.py)
  build_one "unit-$1-$2" "Exercises/Set$1/$2.tex" "Set$1-$2" no
}

case "${1:-all}" in
  all) book student; book teacher ;;
  student|teacher) book "$1" ;;
  unit) unit "${2:?set number NN required}" "${3:-teacher}" ;;
  *) printf '%s\n' 'Usage: bash build.sh [all|student|teacher|unit <NN> [student|teacher]]' >&2; exit 2 ;;
esac

#!/usr/bin/env bash
# 课后作业单的编译（第十一课起，统一样式 styles/mms.sty）：
#   bash build-homework.sh                    编译 Lesson11 起全部作业单
#   bash build-homework.sh Lesson12 Lesson13  只编译指定课次
# 每份作业单是一个文件（2025MMS1-VI-作业12.tex），出两个 PDF 到 output/pdf/homework/LessonNN/：
#   2025MMS1-VI-作业12.pdf          学生版（只有题干与留白）
#   2025MMS1-VI-作业12（答案）.pdf  答案版（以 \def\MMSTeacher{} 编译，每题之后紧接解析）
# 作业单以 \input{book/lesson} 取本学期的共用设置，故学期目录与 styles/ 都在 TEXINPUTS 中．
# 中间文件默认放在 build/homework/，可用环境变量 MMS_HW_BUILD 改；PDF 的输出目录可用 MMS_HW_OUT 改．
set -euo pipefail

semester_dir="$(cd "$(dirname "$0")" && pwd)"
styles_dir="$(cd "${semester_dir}/../styles" && pwd)"
[[ -f "${styles_dir}/mms.sty" ]] || { echo "mms.sty not found in ${styles_dir}" >&2; exit 1; }
export TEXINPUTS=".:${semester_dir}:${styles_dir}:${TEXINPUTS:-}"
work_root="${MMS_HW_BUILD:-${semester_dir}/build/homework}"
out_root="${MMS_HW_OUT:-${semester_dir}/output/pdf/homework}"

lessons=("$@")
if [[ ${#lessons[@]} -eq 0 ]]; then
  for d in "${semester_dir}"/Lessons/Lesson*/Homework; do
    n="$(basename "$(dirname "${d}")")"
    [[ "${n#Lesson}" =~ ^0*([0-9]+)$ ]] && (( BASH_REMATCH[1] >= 11 )) && lessons+=("${n}")
  done
fi

compile() {  # source_dir file work_dir [pretex]
  local src_dir="$1" file="$2" work_dir="$3" pretex="${4:-}"
  local pretex_args=()
  [[ -n "${pretex}" ]] && pretex_args=("-usepretex=${pretex}")
  mkdir -p "${work_dir}"
  (cd "${src_dir}" && latexmk -norc -xelatex -interaction=nonstopmode -halt-on-error \
    -file-line-error -outdir="${work_dir}" ${pretex_args[@]+"${pretex_args[@]}"} "${file}" >"${work_dir}/build.txt" 2>&1) || {
      printf 'FAILED %s (log: %s/build.txt)\n' "${file}" "${work_dir}" >&2
      tail -n 30 "${work_dir}/build.txt" >&2
      return 1
    }
}

status=0
for lesson in "${lessons[@]}"; do
  hw_dir="${semester_dir}/Lessons/${lesson}/Homework"
  out_dir="${out_root}/${lesson}"
  mkdir -p "${out_dir}"
  for tex in "${hw_dir}"/2025MMS*-VI-作业*.tex; do
    [[ -f "${tex}" ]] || continue
    name="$(basename "${tex}" .tex)"
    student="${work_root}/${lesson}/${name}/student"
    answers="${work_root}/${lesson}/${name}/answers"
    if compile "${hw_dir}" "${name}.tex" "${student}" &&
       compile "${hw_dir}" "${name}.tex" "${answers}" '\def\MMSTeacher{}'; then
      cp "${student}/${name}.pdf" "${out_dir}/${name}.pdf"
      cp "${answers}/${name}.pdf" "${out_dir}/${name}（答案）.pdf"
      printf 'OK %s/%s\n' "${lesson}" "${name}"
    else
      status=1
    fi
  done
done
exit "${status}"

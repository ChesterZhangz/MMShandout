#!/usr/bin/env bash
# bash build.sh [all|lessons|books|singles|MMS1-Teacher|Lessons/LessonNN/entry]
# (see ../Template/build.sh). The books are named “@BOOK@”.
set -euo pipefail
export HANDOUT_BOOK_NAME="@BOOK@"
bash "$(cd "$(dirname "$0")" && pwd)/../Template/build.sh" "$(cd "$(dirname "$0")" && pwd)" "$@"

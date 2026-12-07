#!/usr/bin/env bash
# bash build.sh [all|lessons|books|singles|MMS1-Teacher|Lessons/LessonNN/entry]
# (see ../Template/build.sh). The books are named “春季讲义”.
set -euo pipefail
export HANDOUT_BOOK_NAME="春季讲义"
bash "$(cd "$(dirname "$0")" && pwd)/../Template/build.sh" "$(cd "$(dirname "$0")" && pwd)" "$@"

#!/bin/bash
# Produce token-roles.log: one arm per tree, then the reference comparison and
# the control comparison that shows the diff instrument detects the change.
#
#   token-roles-run.sh BASE_TREE BASE_REV HEAD_TREE HEAD_REV LOG TMPDIR
#
# BASE_TREE is a v0.12.0rc2 extraction; HEAD_TREE the tree under test. Both
# arms run from a neutral working directory with PYTHONPATH naming the tree, so
# the module under test is the tree's own.
set -u
BASE_TREE=$1
BASE_REV=$2
HEAD_TREE=$3
HEAD_REV=$4
LOG=$5
WORK=$6
PY=${PY:-/home/ITER/mcintos/Code/imas-standard-names/.venv/bin/python}
HERE=$(cd "$(dirname "$0")" && pwd)
NAMES=$HERE/imas-codex-live-names.txt

{
  echo "# token-roles.log: one arm per tree"
  echo "# reference set: $(basename "$NAMES") ($(wc -l < "$NAMES") names, sha256 $(sha256sum "$NAMES" | cut -d' ' -f1))"
  echo "# produced: $(date -u +%Y-%m-%dT%H:%M:%SZ)"

  cd "$WORK" || exit 1
  PYTHONPATH="$BASE_TREE" "$PY" "$HERE/token-roles.py" arm \
    --arm base --revision "$BASE_REV" --tree "$BASE_TREE" \
    --expect "$HERE/token-roles-base.json" --names "$NAMES" \
    --json-out "$WORK/token-roles-base.out.json"
  echo "EXIT=$?"

  PYTHONPATH="$HEAD_TREE" "$PY" "$HERE/token-roles.py" arm \
    --arm head --revision "$HEAD_REV" --tree "$HEAD_TREE" \
    --expect "$HERE/token-roles-head.json" --names "$NAMES" \
    --json-out "$WORK/token-roles-head.out.json"
  echo "EXIT=$?"

  echo "## reference comparison: every name in the set, both arms"
  "$PY" "$HERE/token-roles.py" compare \
    --left "$WORK/token-roles-base.out.json" \
    --right "$WORK/token-roles-head.out.json" --names "$NAMES" --expect-diffs 0
  echo "EXIT=$?"

  echo "## control comparison: the instrument sees the intended changes"
  "$PY" "$HERE/token-roles.py" compare \
    --left "$WORK/token-roles-base.out.json" \
    --right "$WORK/token-roles-head.out.json" \
    --names "$HERE/token-roles-control-names.txt" --expect-diffs 5
  echo "EXIT=$?"
} > "$LOG" 2>&1
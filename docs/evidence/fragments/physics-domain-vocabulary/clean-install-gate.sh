#!/bin/bash
# Gate: build two clean environments from the release wheel assets and verify that the
# candidate carries the vocabulary while the control does not.
# Usage: bash clean-install-gate.sh        (no arguments; repo-relative)
set -u
CDIR=$(cd "$(dirname "$0")" && pwd)
REPO_ROOT=$(git -C "$CDIR" rev-parse --show-toplevel)
CHK=$CDIR/clean-install-check.py
SCR=${TMPDIR:-/tmp}/clean-install-gate.$$
export UV_CACHE_DIR=$SCR/uvcache
export UV_PYTHON_INSTALL_DIR=$SCR/uvpython
mkdir -p "$SCR"
trap 'echo "# removing scratch $SCR"; rm -rf "$SCR"' EXIT

RC2_URL=https://github.com/Simon-McIntosh/IMAS-Standard-Names/releases/download/v0.12.0rc2/imas_standard_names-0.12.0rc2-py3-none-any.whl
RC1_URL=https://github.com/Simon-McIntosh/IMAS-Standard-Names/releases/download/v0.12.0rc1/imas_standard_names-0.12.0rc1-py3-none-any.whl

echo "# building clean environments (uv venv --python 3.12; uv pip install <release wheel>)"
for arm in rc2 rc1; do
  url=$RC2_URL; [ "$arm" = rc1 ] && url=$RC1_URL
  if ! uv venv --python 3.12 "$SCR/venv-$arm" >"$SCR/build-$arm.log" 2>&1; then
    echo "# environment build failed for $arm"; cat "$SCR/build-$arm.log"; exit 90
  fi
  if ! uv pip install --python "$SCR/venv-$arm/bin/python" "$url" >>"$SCR/build-$arm.log" 2>&1; then
    echo "# wheel install failed for $arm"; tail -5 "$SCR/build-$arm.log"; exit 90
  fi
done
echo "# candidate wheel installed: imas_standard_names-0.12.0rc2-py3-none-any.whl"
echo "# control wheel installed:   imas_standard_names-0.12.0rc1-py3-none-any.whl"

cd /tmp || exit 90
CAND_PY=$SCR/venv-rc2/bin/python
# Set MUTATE_CANDIDATE_IS_CONTROL=1 to point the candidate arm at the rc1 control, so the
# gate's refusal is observable. It must then fail the candidate checks and exit non-zero.
if [ "${MUTATE_CANDIDATE_IS_CONTROL:-0}" = 1 ]; then
  CAND_PY=$SCR/venv-rc1/bin/python
  echo "# MUTATION: candidate arm points at the rc1 control"
fi
echo "=== CANDIDATE: v0.12.0rc2"
OUT2=$("$CAND_PY" -I "$CHK" 2>&1); echo "$OUT2"
echo "=== CONTROL: v0.12.0rc1"
OUT1=$("$SCR/venv-rc1/bin/python" -I "$CHK" 2>&1); echo "$OUT1"

RC=0
PASS=0
FAIL=0
claim() {
  local label="$1" cond="$2"
  if eval "$cond"; then echo "# check $label: ok"; PASS=$((PASS+1)); else echo "# check $label: FAILED -> $3"; RC=1; FAIL=$((FAIL+1)); fi
}
claim "candidate version 0.12.0rc2" "grep -qx 'resolved version: 0.12.0rc2' <<<\"\$OUT2\"" "version line absent"
claim "candidate import outside checkout" "grep -qx 'path outside any checkout: True' <<<\"\$OUT2\"" "import path under a checkout"
claim "candidate 30 domain values" "grep -qx 'physics_domain count: 30' <<<\"\$OUT2\"" "count differs"
claim "candidate includes plasma_state" "grep -qx '  domain: plasma_state' <<<\"\$OUT2\"" "plasma_state absent"
claim "candidate excludes core_plasma_physics" "! grep -qx '  domain: core_plasma_physics' <<<\"\$OUT2\"" "retired name present"
claim "candidate parses all seven" "test \"\$(grep -c 'PARSE OK' <<<\"\$OUT2\")\" -eq 7" "fewer than seven parsed"
claim "candidate has no parse failure" "! grep -q 'PARSE FAIL' <<<\"\$OUT2\"" "a candidate name failed"
claim "control version 0.12.0rc1" "grep -qx 'resolved version: 0.12.0rc1' <<<\"\$OUT1\"" "version line absent"
claim "control import outside checkout" "grep -qx 'path outside any checkout: True' <<<\"\$OUT1\"" "import path under a checkout"
claim "control 32 domain values" "grep -qx 'physics_domain count: 32' <<<\"\$OUT1\"" "count differs"
claim "control includes core_plasma_physics" "grep -q '  domain: core_plasma_physics' <<<\"\$OUT1\"" "retired name absent"
claim "control refuses all seven" "test \"\$(grep -c 'PARSE FAIL' <<<\"\$OUT1\")\" -eq 7" "fewer than seven refused"
echo "# result: $PASS checks passed, $FAIL failed"
exit $RC
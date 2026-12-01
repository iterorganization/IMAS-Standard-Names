#!/bin/bash
# Gate: a candidate clean install must show what only the healthy path produces.
# Usage: bash clean-install-gate.sh <candidate-venv> <control-venv> <checker.py>
CAND=$1
CTRL=$2
CHK=$3
cd "$(dirname "$CHK")" || exit 90

echo "=== CANDIDATE: v0.12.0rc2"
OUT2=$("$CAND/bin/python" -I "$CHK" 2>&1); echo "$OUT2"
echo "=== CONTROL: v0.12.0rc1"
OUT1=$("$CTRL/bin/python" -I "$CHK" 2>&1); echo "$OUT1"

RC=0
claim() { # label, condition, detail()
  local label="$1" cond="$2"
  if eval "$cond"; then echo "# check $label: ok"; else echo "# check $label: FAILED -> $3"; RC=1; fi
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
exit $RC
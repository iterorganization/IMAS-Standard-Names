#!/bin/bash
# Gate: the published release body must name every required item, and the tag must be newer than rc1.
# Usage: bash release-notes-gate.sh   (reads the tag and release from the checkout it sits in)
CDIR=$(cd "$(dirname "$0")" && pwd)
cd "$(git -C "$CDIR" rev-parse --show-toplevel)" || exit 90
REPO=Simon-McIntosh/IMAS-Standard-Names
RC=0
PASS=0
FAIL=0

TARGET=$(git rev-list -n1 v0.12.0rc2)
echo "# tag v0.12.0rc2 target commit: $TARGET"
echo "# tag subject: $(git tag -l --format='%(contents:subject)' v0.12.0rc2)"
if git merge-base --is-ancestor v0.12.0rc1 "$TARGET"; then
  echo "# rc1 is an ancestor of the tag target: yes"; else
  echo "# rc1 is an ancestor of the tag target: no"; RC=1; fi

BODY=$(gh release view v0.12.0rc2 --repo "$REPO" --json body --jq .body)
echo "=== published release body ==="
printf '%s\n' "$BODY"
echo "=== required markers ==="
marker() {
  local n; n=$(printf '%s' "$BODY" | grep -cE "$2")
  if [ "$n" -ge 1 ]; then echo "# marker $1: present"; PASS=$((PASS+1)); else echo "# marker $1: ABSENT"; RC=1; FAIL=$((FAIL+1)); fi
}
marker "rename to plasma_state" 'renamed plasma_state'
marker "retirement" 'is retired'
marker "merge into data_management" 'merged into data_management'
marker "IDS list removal" 'no longer carry IDS lists'
marker "GRAMMAR effective_plasma_boundary" 'effective_plasma_boundary'
marker "GRAMMAR safety_factor_minimum_position" 'safety_factor_minimum_position'
marker "flux toroidal" 'toroidal_flux_expansion_factor'
marker "flux poloidal" 'poloidal_flux_expansion_factor'
marker "flux combined" 'flux_expansion_factor = their product'
marker "replaces the single definition" 'replaces the single flux_expansion_factor definition'
marker "species charge class" 'Species charge class'
echo "# result: $PASS markers passed, $FAIL absent"
exit $RC

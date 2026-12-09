#!/usr/bin/env bash
# Check that every proof is a kernel proof: no sorry, no native_decide, no axiom declarations in the project; then
# print the axioms behind sample theorems (expected: none beyond Lean's own propext/Quot.sound, or none at all).
set -euo pipefail
mkdir -p build
cd "$(dirname "$0")/.."
if grep -rnE '\bsorry\b|native_decide|^\s*axiom\b' NzLaw NzLaw.lean; then
  echo "audit: forbidden construct found" >&2; exit 1
fi
cat > build/audit.lean <<'LEAN'
import NzLaw
#print axioms NzLaw.Faults.all_certified
#print axioms NzLaw.Gen.Era.«refs:s67B:ok»
#print axioms NzLaw.Gen.Pler.«refs:front:ok»
#print axioms NzLaw.Ref.all_sound
LEAN
lake env lean build/audit.lean
rm -f build/audit.lean
echo "audit: ok"

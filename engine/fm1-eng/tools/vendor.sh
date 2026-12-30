#!/bin/sh
# Recreate vendor/fm1-emu: upstream fm1-emu (MIT, (c) 2026 Joakim Eriksson) at the pinned commit,
# the three crates the engine uses, plus engine-api.patch (visibility only).
# usage: tools/vendor.sh [upstream checkout, default ../upstream-latest] [commit, default 59842ca]
set -e
cd "$(dirname "$0")/.."
UP=${1:-../upstream-latest}
REV=${2:-59842ca}
rm -rf vendor/fm1-emu
mkdir -p vendor/fm1-emu
git -C "$UP" archive "$REV" crates/fm1-isa crates/fm1-core crates/fm1-soc LICENSE | tar -x -C vendor/fm1-emu
(cd vendor/fm1-emu && patch -p1 < ../../engine-api.patch)
echo "vendor/fm1-emu = $REV + engine-api.patch"

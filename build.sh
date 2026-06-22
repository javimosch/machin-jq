#!/usr/bin/env bash
# Build machin-jq: mint canonical .mfl, then compile to a native binary.
# Point at a local machin build with MACHIN=/path/to/machin ./build.sh
set -euo pipefail
MACHIN="${MACHIN:-machin}"
"$MACHIN" encode jq.src > jq.mfl
"$MACHIN" build jq.mfl -o machin-jq
echo "built ./machin-jq"

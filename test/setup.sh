#!/bin/bash
# setup.sh: puts the upstream glab 1.141.0 where the tests and benchmarks expect it: work/real/glab.
# It copies from REAL_GLAB_SRC (default /home/iaqui/refs/bin/glab); nothing is downloaded or installed
# elsewhere. blab itself is built by all.sh / bench/run.sh into work/bin/glab (or set BLAB to use a
# build of your own). Needs no root.
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p work/real work/bin
src=${REAL_GLAB_SRC:-/home/iaqui/refs/bin/glab}
if [ ! -x work/real/glab ]; then
  [ -x "$src" ] || { echo "setup.sh: upstream glab not found at $src (set REAL_GLAB_SRC)" >&2; exit 1; }
  cp "$src" work/real/glab
  chmod 755 work/real/glab
fi
echo "upstream: $(work/real/glab --version 2>/dev/null || echo work/real/glab)"

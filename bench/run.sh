#!/bin/bash
# run.sh [options of bench.py]: every row, against the fake GitLab over real TLS (bench/server.py).
# Needs root (port 443, /etc/hosts, system CA store) and jq + curl; clang for bench/measure.c.
#
#   wsl -u root bash bench/run.sh                      # writes bench/results/<date>-<commit>.json
#   wsl -u root bash bench/run.sh --second             # other sizes, two processors (confirm, don't tune)
#   wsl -u root bash bench/run.sh --rivals             # also xh + jq, when xh is installed
#   BLAB=/tmp/blab wsl -u root bash bench/run.sh --only "api, one project"
#
# BLAB is the binary under test (default work/bin/glab, built here if missing); REAL_GLAB is the
# upstream glab 1.141.0 (work/real/glab, copied by test/setup.sh).
set -u
if [ "$(id -u)" != 0 ]; then
  echo "run.sh: needs root (port 443, /etc/hosts, and the system CA store)." >&2
  echo "Run it as root, in WSL:  wsl -u root bash bench/run.sh [options]" >&2
  exit 2
fi
here=$(cd "$(dirname "$0")" && pwd); root=$(cd "$here/.." && pwd); cd "$root"; W=$root/work
command -v jq curl clang > /dev/null || { echo "bench/run.sh: needs jq, curl and clang" >&2; exit 1; }
./test/setup.sh || exit 1
want_blab=${BLAB:-}
. ./test/env.sh
if [ -z "$want_blab" ] && [ ! -x "$BLAB" ]; then
  echo "building blab -> $BLAB"
  ./build.sh linux "$BLAB" || { echo "bench/run.sh: build failed" >&2; exit 1; }
fi
[ -x "$BLAB" ] || { echo "bench/run.sh: BLAB=$BLAB is not executable" >&2; exit 2; }
[ -x "$REAL_GLAB" ] || { echo "bench/run.sh: upstream glab not found at $REAL_GLAB" >&2; exit 2; }
[ "$W/bin/measure" -nt "$here/measure.c" ] || clang -O2 -static "$here/measure.c" -o "$W/bin/measure" || { echo "bench/run.sh: could not compile measure.c" >&2; exit 1; }
export COMMIT=${COMMIT:-$(git rev-parse --short HEAD 2> /dev/null || echo unknown)}
export ASKED=$W/asked; : > "$ASKED"
mkdir -p "$here/results"
echo "blab: $BLAB"
echo "glab: $REAL_GLAB"
SERVER="$here/server.py" exec ./test/alone.sh ./test/with_tls.sh python3 "$here/bench.py" "$@"

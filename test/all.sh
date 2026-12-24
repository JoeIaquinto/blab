#!/bin/bash
# all.sh [options of compare.py]: builds blab and compares it with the upstream glab 1.141.0 on
# made-up data served by fake_gitlab.py over TLS. One command, run as root (in WSL: wsl -u root):
#
#   wsl -u root bash test/all.sh
#   wsl -u root bash test/all.sh --only mr
#   BLAB=/tmp/blab wsl -u root bash test/all.sh        # use an existing build of blab
#
# Needs root because the fake GitLab listens on 127.0.0.1:443 as gitlab.test and trusts a test CA
# (alone.sh keeps /etc/hosts and /etc/ssl/certs private to a mount namespace). Needs no GitLab login:
# every request goes to the fake server. Exit status is nonzero if any output, error, exit code or
# request count differs.
set -u
if [ "$(id -u)" != 0 ]; then
  echo "all.sh: needs root (port 443, /etc/hosts, and the system CA store)." >&2
  echo "Run it as root, in WSL:  wsl -u root bash test/all.sh" >&2
  exit 2
fi
here=$(cd "$(dirname "$0")" && pwd); root=$(cd "$here/.." && pwd); cd "$root"
want_blab=${BLAB:-}
./test/setup.sh || exit 1
. ./test/env.sh
if [ -z "$want_blab" ]; then
  echo "building blab -> $BLAB"
  ./build.sh linux "$BLAB" || { echo "all.sh: build failed" >&2; exit 1; }
else
  [ -x "$BLAB" ] || { echo "all.sh: BLAB=$BLAB is not executable" >&2; exit 2; }
fi
[ -x "$REAL_GLAB" ] || { echo "all.sh: upstream glab not found at $REAL_GLAB (run test/setup.sh, or set REAL_GLAB)" >&2; exit 2; }
echo "blab: $BLAB"
echo "glab: $REAL_GLAB ($("$REAL_GLAB" --version 2>/dev/null || echo unknown))"
exec ./test/alone.sh ./test/with_tls.sh python3 "$here/compare.py" "$@"

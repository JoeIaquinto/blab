#!/bin/bash
# alone.sh COMMAND...: runs COMMAND in a private mount namespace with private copies of /etc/hosts and
# /etc/ssl/certs, so with_tls.sh can make gitlab.test local and trust a test CA without touching the
# machine's own files. Adapted from Maria's bh test/alone.sh (MIT). Needs root; in WSL run it as
#   wsl -u root bash test/all.sh
# If mount namespaces are not available, it falls back to running COMMAND directly (with_tls.sh then
# restores /etc/hosts and the CA store itself).
set -u
if [ "$(id -u)" != 0 ]; then
  echo "alone.sh: needs root (port 443, /etc/hosts, and the system CA store)." >&2
  echo "Run as root, in WSL:  wsl -u root bash test/all.sh   (or: wsl -u root bash bench/run.sh)" >&2
  exit 2
fi
[ $# -gt 0 ] || { echo "usage: alone.sh COMMAND..." >&2; exit 2; }
d=$(mktemp -d); trap 'rm -rf "$d"' EXIT
cp /etc/hosts "$d/hosts"
# Dangling symlinks in /etc/ssl/certs make cp exit nonzero; they do not matter for the copy.
cp -rL /etc/ssl/certs "$d/certs" 2> /dev/null || true
[ -d "$d/certs" ] && [ -s "$d/certs/ca-certificates.crt" ] || { echo "alone.sh: cannot copy /etc/ssl/certs" >&2; exit 1; }
chmod -R u+w "$d"
export ALONE=1
in='ip link set lo up 2>/dev/null; mount --bind "$1/hosts" /etc/hosts && mount --bind "$1/certs" /etc/ssl/certs && shift && exec "$@"'
if unshare -m --propagation private true 2> /dev/null; then
  ISOLATED=1 unshare -m --propagation private bash -c "$in" alone "$d" "$@"
  exit $?
fi
# No mount namespaces here: run directly; with_tls.sh notices ISOLATED is unset and restores things.
ISOLATED=0 "$@"

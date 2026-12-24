#!/bin/bash
# with_tls.sh COMMAND...: runs COMMAND while https://gitlab.test is the made-up GitLab served by
# fake_gitlab.py (or SERVER) over real TLS on 127.0.0.1:443. Run it under alone.sh so /etc/hosts and
# the system CA store are private copies:
#
#   wsl -u root bash test/alone.sh test/with_tls.sh python3 test/compare.py
#
# For the benchmark, bench/run.sh runs `SERVER=bench/server.py` the same way.
# Environment:
#   SERVER    server program (default: test/fake_gitlab.py next to this script)
#   ASKED     file the server logs requests to (default: a temporary file; exported to COMMAND)
#   CA, CA_DAYS  reuse/create a CA directory and its lifetime (for clients with built-in roots)
#
# Only one test or benchmark can use port 443 at a time: if something is already listening there,
# this stops with an error instead of sharing the port with a server signed by another CA.
set -u
here=$(cd "$(dirname "$0")" && pwd)
d=$(mktemp -d)
store=/etc/ssl/certs/ca-certificates.crt
q() { openssl "$@" 2>/dev/null; }

if [ "$(id -u)" != 0 ]; then
  echo "with_tls.sh: needs root (port 443, /etc/hosts, and the system CA store)." >&2
  echo "Run it under alone.sh as root:  wsl -u root bash test/all.sh" >&2
  exit 2
fi
[ "${ALONE:-}" = 1 ] || { echo "with_tls.sh: run it under alone.sh, e.g. ./alone.sh ./with_tls.sh COMMAND..." >&2; exit 2; }
command -v openssl python3 > /dev/null || { echo "with_tls.sh: needs openssl and python3" >&2; exit 2; }
if (exec 3<> /dev/tcp/127.0.0.1/443) 2> /dev/null; then
  echo "with_tls.sh: 127.0.0.1:443 is already in use. Another test/benchmark is probably running;" >&2
  echo "wait for it to finish (or stop its fake_gitlab.py / server.py) and try again." >&2
  exit 2
fi

# CA: a folder that keeps the authority from one run to the next, for programs that have it built in.
if [ -n "${CA:-}" ] && [ -e "$CA/ca.pem" ]; then cp "$CA"/ca.key "$CA"/ca.pem "$d/"; else
  q req -x509 -newkey rsa:2048 -nodes -keyout "$d/ca.key" -out "$d/ca.pem" -days "${CA_DAYS:-9}" -subj "/CN=blab Test CA" -addext basicConstraints=critical,CA:TRUE -addext keyUsage=critical,keyCertSign || { echo "with_tls.sh: openssl could not make a CA" >&2; exit 1; }
  [ -z "${CA:-}" ] || { mkdir -p "$CA"; cp "$d/ca.key" "$d/ca.pem" "$CA/"; }
fi
q req -newkey ec -pkeyopt ec_paramgen_curve:P-256 -nodes -keyout "$d/k" -out "$d/csr" -subj "/CN=gitlab.test" || exit 1
printf 'subjectAltName=DNS:gitlab.test,IP:127.0.0.1\nkeyUsage=critical,digitalSignature\nextendedKeyUsage=serverAuth\nbasicConstraints=critical,CA:FALSE\n' > "$d/ext"
q x509 -req -in "$d/csr" -CA "$d/ca.pem" -CAkey "$d/ca.key" -CAcreateserial -out "$d/c" -extfile "$d/ext" -days 9 || exit 1
cat "$d/c" "$d/k" > "$d/both"

# In alone.sh's mount namespace these edits are private; without it, put the files back afterwards.
hash=$(openssl x509 -hash -noout -in "$d/ca.pem")
if [ "${ISOLATED:-}" != 1 ]; then
  cp /etc/hosts "$d/hosts.orig"; cp "$store" "$d/store.orig"
  restore() { cp "$d/hosts.orig" /etc/hosts; cp "$d/store.orig" "$store"; rm -f "/etc/ssl/certs/$hash.0"; }
else
  restore() { :; }
fi

grep -qE '(^|[[:space:]])gitlab\.test([[:space:]]|$)' /etc/hosts || echo "127.0.0.1 gitlab.test" >> /etc/hosts
cat "$d/ca.pem" >> "$store"
cp "$d/ca.pem" "/etc/ssl/certs/$hash.0"

ASKED=${ASKED:-$d/asked.log}; export ASKED
touch "$ASKED"
python3 "${SERVER:-$here/fake_gitlab.py}" --tls "$d/both" 2>> "$d/fake.log" &
sp=$!
cleanup() { kill "$sp" 2> /dev/null; wait "$sp" 2> /dev/null; restore; rm -rf "$d"; }
trap cleanup EXIT
# Wait until the server answers on 443. If it died (another run grabbed the port), stop here.
up=0
for i in $(seq 200); do
  kill -0 "$sp" 2> /dev/null || break
  if (exec 3<> /dev/tcp/127.0.0.1/443) 2> /dev/null; then up=1; break; fi
  sleep .05
done
if [ "$up" != 1 ]; then
  echo "with_tls.sh: the fake GitLab server did not start on 127.0.0.1:443 (port busy, or see log below)" >&2
  [ -s "$d/fake.log" ] && tail -n 20 "$d/fake.log" >&2
  exit 1
fi

"$@"; r=$?
if [ "$r" != 0 ] && [ -n "${SHOW_SERVER_LOG:-}" ] && [ -s "$d/fake.log" ]; then
  echo "--- fake server log ---" >&2; tail -n 40 "$d/fake.log" >&2
fi
exit $r

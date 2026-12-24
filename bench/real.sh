#!/bin/bash
# real.sh: benchmark blab vs upstream glab on the real public gitlab-org/gitlab repository
# (and gitlab-org/cli for releases) on gitlab.com, using Blood's bbench for timing,
# verification and statistics.
#
#   BBENCH=/path/to/bbench wsl -e bash bench/real.sh
#   RUNS=5 BBENCH=work/bin/bbench wsl -e bash bench/real.sh
#
# Needs: bbench (build it from the Blood repository with `blood build bbench.main -o ...`),
# jq and curl (curl only for the rate-limit check). No GitLab token or login: only public
# unauthenticated read endpoints are used. Keep RUNS small enough to stay under GitLab.com's
# unauthenticated limit of 500 requests/minute (5 runs + 1 warmup + 1 parity check per command
# is about 230 requests for all rows).
set -u
here=$(cd "$(dirname "$0")" && pwd); root=$(cd "$here/.." && pwd); cd "$root"
W=$root/work
BBENCH=${BBENCH:-$W/bin/bbench}
if [ ! -x "$BBENCH" ]; then
  echo "real.sh: bbench not found at $BBENCH" >&2
  echo "  build it from the Blood repository: (cd blood && blood build bbench.main -o $W/bin/bbench)" >&2
  echo "  or pass BBENCH=/path/to/bbench" >&2
  exit 2
fi
command -v jq >/dev/null || { echo "real.sh: needs jq" >&2; exit 2; }
[ -x "$W/bin/glab" ] || { echo "real.sh: build blab first: ./build.sh linux work/bin/glab" >&2; exit 2; }
[ -x "$W/real/glab" ] || cp "$(command -v glab 2>/dev/null || echo /home/iaqui/refs/bin/glab)" "$W/real/glab" || exit 2
RUNS=${RUNS:-5}
COMMIT=${COMMIT:-$(git rev-parse --short HEAD 2>/dev/null || echo unknown)}
DAY=$(date +%F)
OUTDIR=${OUTDIR:-$here/results/real-$DAY-$COMMIT}
mkdir -p "$OUTDIR"

T=$(mktemp -d /tmp/blab-real.XXXXXX)
trap 'rm -rf "$T"' EXIT
cp "$W/bin/glab" "$T/blab"; cp "$W/real/glab" "$T/glab"; chmod +x "$T/blab" "$T/glab"
mkdir -p "$T/c"
printf 'check_update: false\nhosts:\n    gitlab.com:\n        api_protocol: https\n        git_protocol: https\n' > "$T/c/config.yml"
chmod 600 "$T/c/config.yml"
E=(-e HOME=$T -e PWD=/tmp -e GLAB_CONFIG_DIR=$T/c -e GITLAB_HOST=gitlab.com -e GLAB_CHECK_UPDATE=false -e GLAB_NO_PROMPT=1 -e NO_COLOR=1 -e LANG=C.UTF-8 -e LC_ALL=C.UTF-8 -e TZ=UTC)

# Unauthenticated GitLab.com API allows 500 requests/minute. Wait if this minute is running low.
hdr=$(curl -sSI "https://gitlab.com/api/v4/projects/gitlab-org%2Fgitlab" | tr -d '\r')
rem=$(printf '%s\n' "$hdr" | awk 'tolower($1)=="ratelimit-remaining:"{print $2}')
reset=$(printf '%s\n' "$hdr" | awk 'tolower($1)=="ratelimit-reset:"{print $2}')
now=$(date +%s)
[ -n "$rem" ] && echo "GitLab.com unauthenticated API budget: $rem/500 remaining, resets in $(( reset > now ? reset - now : 0 ))s"
if [ -n "$rem" ] && [ "$rem" -lt 260 ] && [ -n "$reset" ] && [ "$reset" -gt "$now" ]; then
  wait=$(( reset - now + 2 )); echo "waiting ${wait}s for the rate-limit window to reset..."; sleep "$wait"
fi

# name|arguments (arguments are passed through bbench's direct exec parser, shell-like quoting)
# Rows use stable filters on the live repositories where possible (immutable merged
# history, old/historical pages, branches with "stable" in the name) so that new issues,
# merge requests or activity during a run cannot change output between blab and glab.
ROWS=(
  '--version|--version'
  'api, one big project|api projects/gitlab-org%2Fgitlab'
  'api, one big project, --jq|api projects/gitlab-org%2Fgitlab --jq ".path_with_namespace, .id, .default_branch"'
  'api, 100 merged merge requests|api "projects/gitlab-org%2Fgitlab/merge_requests?state=merged&order_by=created_at&sort=asc&per_page=100"'
  'api, 100 merged merge requests, --jq|api "projects/gitlab-org%2Fgitlab/merge_requests?state=merged&order_by=created_at&sort=asc&per_page=100" --jq ".[] | \"\\(.iid) \\(.author.username) \\(.title)\""'
  'api, 100 branches|api "projects/gitlab-org%2Fgitlab/repository/branches?per_page=100&search=stable"'
  'api, 59 KB merge request changes|api projects/gitlab-org%2Fgitlab/merge_requests/270763/changes'
  'api, 100 releases|api "projects/gitlab-org%2Fcli/releases?per_page=100"'
  'api, 100 releases, --jq|api "projects/gitlab-org%2Fcli/releases?per_page=100" --jq ".[].tag_name"'
  'api --paginate, 2 pages of releases|api "projects/gitlab-org%2Fcli/releases?per_page=100" --paginate'
  'api graphql, 20 merged merge requests|api graphql -f "query=query(\$n:Int!){project(fullPath:\"gitlab-org/gitlab\"){mergeRequests(first:\$n,state:merged,sort:CREATED_ASC){nodes{iid title state author{username} webUrl}}}}" -F n=20'
  'mr view, description and state|mr view 282049 -R gitlab-org/gitlab'
  'mr list, historical|mr list -R gitlab-org/gitlab -P 30 --all --created-before 2020-01-01'
  'issue view, description|issue view 25077 -R gitlab-org/gitlab'
  'issue list, historical|issue list -R gitlab-org/gitlab -P 30 --created-before 2020-01-01'
  'ci get|ci get -p 3241871908 -R gitlab-org/gitlab'
  'repo view|repo view -R gitlab-org/gitlab'
  'release list|release list -R gitlab-org/cli'
)

if [ -z "${ONLY:-}" ]; then : > "$OUTDIR/manifest.tsv"; fi
bad=0
for item in "${ROWS[@]}"; do
  name=${item%%|*}; args=${item#*|}
  if [ -n "${ONLY:-}" ]; then case "$name" in *"$ONLY"*) ;; *) continue ;; esac; fi
  slug=$(printf '%s' "$name" | tr -c 'A-Za-z0-9' '_' | tr -s '_' | sed 's/_$//')
  slug=${slug:-row}
  if ! grep -q "^$slug	" "$OUTDIR/manifest.tsv" 2>/dev/null; then
    printf '%s\t%s\t%s\n' "$slug" "$name" "$args" >> "$OUTDIR/manifest.tsv"
  fi
  echo "== $name"
  "$BBENCH" --cwd /tmp -w 1 -r "$RUNS" --tier strict-1to1 \
    --caveat "live gitlab.com public API (unauthenticated); network latency included; $RUNS timed runs" \
    --caveat "project gitlab-org/gitlab, releases gitlab-org/cli" \
    "${E[@]}" -n blab "$T/blab $args" -n glab "$T/glab $args" \
    --json "$OUTDIR/$slug.json" --markdown "$OUTDIR/$slug.md" > "$OUTDIR/$slug.log" 2>&1
  rc=$?
  if [ $rc -ne 0 ]; then
    bad=$((bad + 1))
    echo "  FAILED (exit $rc): $(grep -m1 -E 'DIFFER|failed|error|Parity' "$OUTDIR/$slug.log" || true)"
  else
    jq -r '"  blab " + ((.results[0].stats.median_s*1000*100|round)/100|tostring) + " ms | glab " + ((.results[1].stats.median_s*1000*100|round)/100|tostring) + " ms | parity " + .results[1].parity.status' "$OUTDIR/$slug.json"
  fi
done
"$here/real_report.sh" "$OUTDIR" || exit 1
echo "written: $OUTDIR"
if [ $bad -ne 0 ]; then echo "real.sh: $bad row(s) failed verification" >&2; exit 1; fi

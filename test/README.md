# Tests and benchmarks

Everything here talks to a made-up GitLab served locally over TLS as `https://gitlab.test`. No
GitLab account, token or network is needed: all data is invented by `fake_gitlab.py`.

## Quick start (WSL, as root)

The fake GitLab listens on `127.0.0.1:443` and its certificate is signed by a throwaway CA, so the
scripts must run as root. In WSL that means `wsl -u root`:

```sh
# compare blab with upstream glab 1.141.0 (builds blab into work/bin/glab first)
wsl -u root bash test/all.sh

# use a build you made elsewhere, or only one group of cases
BLAB=/tmp/blab wsl -u root bash test/all.sh
wsl -u root bash test/all.sh --only mr
```

`test/all.sh` checks that it is root and explains this if it is not. `test/alone.sh` runs everything
in a private mount namespace with private copies of `/etc/hosts` and `/etc/ssl/certs`, so the
machine's own files are not changed; if mount namespaces are unavailable it falls back to editing
them and `test/with_tls.sh` restores both afterwards.

What `test/setup.sh` puts in `work/` (gitignored):

- `work/real/glab`: upstream `glab` 1.141.0, copied from `/home/iaqui/refs/bin/glab` (override with
  `REAL_GLAB_SRC`). This is the reference program.
- `work/bin/glab`: blab, built by `./build.sh linux work/bin/glab` (or wherever `BLAB` points).
- `work/bin/measure`: compiled from `bench/measure.c` by `bench/run.sh`.

Environment overrides used by all scripts:

| variable | meaning | default |
|---|---|---|
| `BLAB` | the blab binary under test (setting it makes `all.sh` skip the build) | `work/bin/glab` |
| `REAL_GLAB` (or `GLAB`) | upstream glab 1.141.0 | `work/real/glab` |
| `SHOW_SERVER_LOG=1` | print the fake server's stderr when the command fails | unset |

Only one test or benchmark run can use port 443 at a time. `with_tls.sh` checks before starting and
stops with a clear message if something is already listening there, so two runs never share the port
with different test CAs.

`test/all.sh --only WORD`, `--list`, `--jobs N`, `--seed N`, `--project o/r`, `--blab PATH`,
`--glab PATH` are passed to `compare.py`.

## What `test/compare.py` compares

For each case it runs blab and real glab with the same arguments, environment and working directory
and requires the same exit status, stdout and stderr.

- Text output is compared byte for byte.
- `api` output and `--jq` output are compared as JSON when both parse as JSON (so whitespace and
  key order don't matter); `--paginate` output is a stream of JSON values and is compared as such.
  For `--jq`, output that is not JSON (for example `@tsv` lines) is compared byte for byte.
- Commands that print glab's own Go structs (`mr view -F json`, `mr list -F json`,
  `issue view -F json`, `issue list -O json`, `ci list -F json`, `release view -F json`,
  `release list -F json`, `repo view -F json`, including `--comments` variants) are compared
  semantically with one allowance: **a field that glab prints with its zero value (`null`, `false`,
  `0`, `""`, `[]`, `{}`) may be missing from blab's JSON.** Every field present in blab must equal
  glab's, and every non-zero field glab prints must be present. This is the only accepted difference
  between the two programs; key order, whitespace and `\uXXXX` escaping never matter.
- stderr (including glab's `ERROR` box and `--jq` error messages) is compared byte for byte.

The cases are grouped as `api`, `mr`, `issue`, `ci`, `release`, `repo`; `--only` matches the group
or the name.

- `api`: `projects/o%2Fr` (and numeric sentinel `projects/42`, a second id for the same project),
  `--jq` (single, several values, missing field, array), `merge_requests` single page and
  `--paginate` (server sends `Link: rel="next"` and `X-Next-Page`), `issues`, a merge request,
  `/changes`, `/versions`, `/discussions`, `pipelines`, `pipelines/:id/jobs`, raw job trace,
  `releases`, `repository/tree`, `user`, GraphQL (`-f query=...`), jq runtime and syntax errors,
  404 on a merge request / unknown endpoint / unknown project, and 401 with a bad token.
- `mr`: `mr list` (text, `-F json`, `--all`, `--page/--per-page`, `--jq`), `mr view` (text, `-F json`,
  `--jq`, `--comments`, `--comments -F json`), `mr diff` (rendered from versions, and `--raw`),
  404s, and `-F json --jq` runtime/syntax errors (glab prints a JSON error object on stdout *and* the
  error box on stderr here).
- `issue`: `issue list` (text, `-O json`, paging, `-O json --jq`; note glab 1.141 uses `-O/--output
  json` for issue list, `-F` means `--output-format details|ids|urls`), `issue view` (text, `-F json`,
  `--comments`, `--comments -F json`), 404.
- `ci`: `ci list` (text, `-F json`), `ci view` (glab refuses without a TTY, so both must print the
  same refusal and make no request), `ci get -p 50001` (pipeline plus jobs table).
- `release`: `release list`, `release view v1.0.0` (text and `-F json`), 404.
- `repo`: `repo view` (project + README, text and `-F json`, `--jq`), 404 project.

Request counts: `with_tls.sh` exports `ASKED`, the file the fake server appends one line per request
to (`METHOD PATH STATUS TOKEN`). Each invocation in `compare.py` gets its own `GLAB_CONFIG_DIR` and
its own token (`glpat-madeup-<case>-<b|g>`), so requests can be attributed to blab or glab even
though cases run in parallel. blab may never make more REST or more GraphQL requests than glab for a
case; the per-group cost table is printed and any excess is a failure. Fewer is fine.

## The fake GitLab (`test/fake_gitlab.py`)

- One sentinel project: path `o/r`, numeric id `42`; `projects/o%2Fr` and `projects/42` are the same.
  Any `group%2Frepo` works and gets deterministic data; `none/...` is 404. Subresources use the
  selector the client used.
- Answers depend only on the request, so both programs see the same bytes. Replies randomly use gzip
  and chunked transfer encoding (deterministically per request) to exercise both clients.
- Tokens: any value starting with `glpat-madeup` or `gljt-madeup` is accepted, in `PRIVATE-TOKEN`,
  `JOB-TOKEN`, or `Authorization: Bearer`/`token`. Anything else gets 401. `/api/v4/user` without a
  token is 401, with one it is the user object.
- Endpoints: project, `merge_requests` (list with `state`/`page`/`per_page`, `Link` and `X-*` headers,
  single, `/changes`, `/diffs`, `/raw_diffs`, `/versions`, `/versions/:id`, `/discussions`, `/notes`,
  `/commits`, `/approvals`), `issues` (list, single, `/notes`, ...), `pipelines` (list, single,
  `/jobs`, `/variables`, `/bridges`), `jobs/:id` and `jobs/:id/trace` (raw text), `releases` (list,
  single by tag), `repository/files/:path` (README.md), `repository/tree`, `repository/branches`,
  `repository/tags`, `user`, `users?username=`, `metadata`, `version`, and `POST /api/graphql`
  (returns `currentUser` for such queries, otherwise a `project.mergeRequests` connection sized by
  variable `n`).
- `ASKED`: appends `METHOD PATH STATUS TOKEN` for every request. `?last=K` is a benchmark-only
  parameter that limits a list to K pages.
- Setup sizes are small (57 merge requests, 45 issues, 26 pipelines, 8 releases); comments, jobs and
  diff sizes derive from the iid (`iid // 1000`, minimum small) so benchmark-sized things are not
  in the comparison runs.

## Benchmarks

```sh
wsl -u root bash bench/run.sh                      # writes bench/results/<date>-<commit>.json
wsl -u root bash bench/run.sh --second             # other sizes, pinned to two processors
wsl -u root bash bench/run.sh --rivals             # also xh + jq if xh is installed
wsl -u root bash bench/run.sh --only "api, one project" --seconds 0.5 --out /tmp/x.json
python3 bench/publish.py bench/results/A.json bench/results/B.json
```

`bench/run.sh` copies upstream glab into `work/real/glab`, builds blab into `work/bin/glab` if it is
missing (or uses `BLAB`), compiles `bench/measure.c` to `work/bin/measure`, and runs
`bench/server.py` (the same fake GitLab with cached, sized replies) under `alone.sh` +
`with_tls.sh`. `bench/bench.py` first verifies every program gives glab's answer
(using the comparison rules above; `--version` only has to succeed), then times each program in turn
with `measure` until the budget (`--seconds`, default 2.5) is used and at least 6 runs are done,
dropping the first run. It records median wall ms, lower/upper quartiles, processor ms, peak RSS MB
and the number of REST/GraphQL requests (one extra run per row, from `ASKED`). Binaries are copied
to `/tmp` before timing because starting a 60 MB Go binary from `/mnt/c` takes hundreds of ms in WSL.

Rows: `api, one project` (and `--jq`), 30/100/1000 merge requests (raw and `--jq`), `api --paginate`,
`api graphql`, `mr view, title and state`, `mr view, N comments`, `mr list` (JSON), `mr list, N items`
(text and `--jq`), `mr diff, 300 KB`, `issue view, with N comments`, `issue list, N issues`, `ci list`,
`release list`, `release view`, `repo view`, `--version`. Sizes differ under `--second` (37/700 merge
requests, 500 KB diff, ...). For API rows `curl` (+ `jq`) runs the equivalent command and is checked
against glab's output; `--rivals` adds `xh` (+ `jq`) when it is installed.

`bench/publish.py` draws `docs/numbers-dark.svg` and `docs/numbers-light.svg` from the first result
(and the second, if given), fills the `<!-- numbers-picture -->` and `<!-- numbers-count -->` markers
in `README.md` (if present; otherwise prints the block), and fills `docs/numbers.md` between
`<!-- numbers -->` and `<!-- /numbers -->` (creating it with those markers if missing).
## Real GitLab.com benchmark (`bbench`)

The isolated benchmark above uses `bench/run.sh` against the local fake GitLab. The real-repository
benchmark uses **Blood's `bbench`** directly on the live public API of `gitlab-org/gitlab` (and
`gitlab-org/cli` for releases) as an unauthenticated client:

```sh
# build bbench once from a Blood source checkout
(cd ../blood && blood build bbench.main -o /path/to/blab/work/bin/bbench)

cd blab
BBENCH=work/bin/bbench bash bench/real.sh                 # 5 timed runs + 1 warmup, all 18 rows
RUNS=3 ONLY="mr " OUTDIR=bench/results/try bash bench/real.sh
```

`bench/real.sh` stages `blab` and upstream `glab` to `/tmp`, creates a tokenless config in a temp
dir, checks GitLab.com's unauthenticated rate budget (500 requests/minute; waits if low), then runs
one `bbench` comparison per row with `-w 1 -r $RUNS --tier strict-1to1`. bbench verifies stdout
(BLAKE3) and exit code parity before timing and reports wall time, bootstrap CIs, CPU, peak RSS,
page faults and context switches. `bench/real_report.sh` aggregates the per-row `bbench.v1` JSON
into [docs/numbers-real.md](../docs/numbers-real.md). Results are written under
`bench/results/real-<date>-<commit>/`.

The rows cover `--version`, `api` on the big project (raw JSON and `--jq`), 100 merge requests
(raw and `--jq`), 100 branches (`search=stable`), 59 KB of merge request changes, 100 releases
(raw, `--jq`, `--paginate`), GraphQL with 20 merge requests, `mr view`, `mr list`, `issue view`,
`issue list`, `ci get`, `repo view`, and `release list`. Live rows use stable historical/merged
filters (for example `--created-before`, merged MRs sorted ascending, and branches containing
`"stable"`) so new repository activity cannot change output between the bbench baseline and
verification runs. Comment endpoints (`mr view --comments`, `issue view --comments`) and
`mr diff` need an authenticated token on GitLab.com, so they are not in the unauthenticated set.

`bench/races.py` and `bench/measure.c` are Maria's bh benchmark files (MIT).

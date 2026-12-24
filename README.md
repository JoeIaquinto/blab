# blab

`blab` is a fast, drop-in replacement for the [GitLab CLI](https://gitlab.com/gitlab-org/cli)
(`glab` 1.141.0), written in [Blood](https://blood-lang.org). It builds as a `glab`-named binary
and talks to GitLab's REST and GraphQL APIs directly through Blood's native HTTP and TLS packages:
no shelling out at runtime, and no external `jq` or JSON tooling.

## Benchmarks

### Isolated fake-GitLab benchmark

<!-- numbers-picture -->
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/numbers-dark.svg">
  <img src="docs/numbers-light.svg" alt="View a merge request: blab 2.3 ms, glab 46 ms. Read one project: blab 5.3 ms, curl 14 ms, xh 24 ms, glab 55 ms. Filter 100 merge requests: blab 14 ms, curl 25 ms, xh 36 ms, glab 67 ms. Read a diff: blab 16 ms, glab 60 ms. List pipelines: blab 2.6 ms, glab 45 ms. List releases: blab 3.4 ms, glab 46 ms." width="760">
</picture>
<!-- /numbers-picture -->

Fastest in <!-- numbers-count -->46 of 46 tests, tied in 0, behind in 0<!-- /numbers-count -->, and lowest peak memory in all 46 tests.

Measured against a local fake GitLab over real TLS, alongside upstream `glab` 1.141.0, `curl+jq`
and `xh+jq`. Across the 23 main rows `glab` takes **8.03×** as long as `blab` (geometric mean);
on the alternate-size `--second` set it takes **9.19×**. Full tables, request counts and SVG race
charts are in [docs/numbers.md](docs/numbers.md); raw results are under
[`bench/results/`](bench/results/).

### Real GitLab.com benchmark (`gitlab-org/gitlab`)

End-to-end against the live public GitLab.com API, with verification, timing and statistics done
by Blood's [`bbench`](https://github.com/anomalyco/blood). Every row must pass bbench's BLAKE3
stdout + exit-code parity check before 5 timed runs (after 1 warmup); live network latency is
included.

- `blab` was faster in **18 of 18 rows**, geometric mean **3.03×** faster than `glab`
  (`glab` time / `blab` time).
- Peak RSS was lower in **18 of 18 rows**: **2.5–11.8 MB** for `blab` vs **51.8–64.6 MB** for
  `glab`.
- All 18 rows passed parity. Queries are pinned to stable historical/merged data (for example
  historical `mr list`/`issue list` pages and merged merge requests) so new activity on the live
  repository cannot invalidate a run.

| Row | blab | glab | Speedup |
|---|---:|---:|---:|
| `--version` | 0.5 ms | 307 ms | 665× |
| `api projects/gitlab-org%2Fgitlab` | 142 ms | 554 ms | 3.90× |
| `api .../merge_requests` (100 merged) | 361 ms | 839 ms | 2.33× |
| `api .../releases` (100, `--jq`) | 437 ms | 721 ms | 1.65× |
| `api .../releases --paginate` (2 pages) | 619 ms | 1,002 ms | 1.62× |
| `mr view` | 272 ms | 657 ms | 2.41× |
| `mr list` (historical) | 463 ms | 796 ms | 1.72× |
| `issue view` | 201 ms | 531 ms | 2.65× |
| `repo view` | 309 ms | 631 ms | 2.04× |

Full table: [docs/numbers-real.md](docs/numbers-real.md). Raw `bbench.v1` JSON, Markdown and logs:
[`bench/results/real-2026-12-23-f107f67`](bench/results/real-2026-12-23-f107f67).
Comment endpoints (`mr view --comments`, `issue view --comments`) and `mr diff` require an
authenticated token on GitLab.com and are not part of the unauthenticated live set.

## What it implements

`blab` implements `glab` 1.141.0's command tree, configuration and non-TTY output conventions:

- **API** — `api` for REST and GraphQL (`-X`, `-f`, `-F`, `-H`, `--input`, `--paginate`,
  `--output json|ndjson`, `--jq`, `-i/--include`, `--silent`, placeholders), with Go-compatible
  gzip negotiation and redirects.
- **Merge requests & issues** — `mr` and `issue` list/view/diff/comments, notes, approvals,
  updates, close/reopen, and related actions.
- **CI & releases** — `ci`, `job`, `release` view/list/run/trace/create/delete/upload/download.
- **Repositories** — `repo`/`project` view, list, create, fork, contributors, archive and more.
- **Configuration** — `auth`, `config`, `alias`, reading glab's `config.yml`, git-config remotes
  and `.git/HEAD` directly without running `git`.
- **Resources & groups** — `label`, `milestone`, `variable`, `schedule`, `snippet`, `deploy-key`,
  `deploy-token`, `ssh-key`, `gpg-key`, `token`, `runner`, `securefile`, `search`, `todo`, `user`,
  `work-items`, `incident`, `iteration`, `timelog`, `container-registry`, `packages`,
  `service-account`, `skills`, `stack`, `changelog`, `check-update`, `whatsnew`.
- **Experimental API-backed groups** — `analytics`, `artifact-central`, `attestation`, `autoflow`,
  `cluster`, `dependency-firewall`, `duo`, `govern`, `minder`, `opentofu`, `orbit`,
  `runner-controller`, `security`.
- `version`, `completion` and `help`.

See [docs/coverage.md](docs/coverage.md) for verified behavior, known limits and external-tool
integrations that intentionally report an explicit error.

## Source layout

| Path | Role |
|---|---|
| `src/main.blood` | Entry point, version fast path and command dispatch |
| `src/net.blood`, `src/core.blood` | Native HTTP/TLS transport, gzip decoding, API helpers |
| `src/config.blood`, `src/util.blood`, `src/cli.blood` | Config/remote discovery, helpers, flag parsing |
| `src/api.blood`, `src/cmd_*.blood` | API command and per-group command modules |
| `src/json.blood`, `src/jq_*.blood` | Pure-Blood JSON parser/writer and jq evaluator |
| `src/output.blood`, `src/normalize.blood` | Output buffers/formatting and glab-compatible JSON normalization |
| `test/` | Fake GitLab over TLS and 66-case parity suite against upstream glab |
| `bench/` | Fake-GitLab benchmark, `bbench` live-repo runner, raw results and reporters |
| `docs/` | Coverage notes, benchmark tables and SVG charts |

## Build

Requires Blood 0.0.21 (with its native HTTP/TLS packages, locked in `package.lock`) and `clang`
for the Blood build:

```sh
./build.sh                 # builds ./glab
./build.sh linux glab      # explicit target/output
./build.sh linux work/bin/glab

export PATH="$PWD:$PATH"   # optional: use blab ahead of an installed glab
GLAB_HOST=gitlab.com glab --version
```

`build.sh` runs `blood pkg fetch` and builds `blab.main`. The resulting binary is named `glab`,
so existing scripts and config continue to work.

## Configuration

`blab` uses glab's configuration file (`~/.config/glab-cli/config.yml`, or `GLAB_CONFIG_DIR`) and
environment variables: `GITLAB_TOKEN`, `GITLAB_ACCESS_TOKEN`, `OAUTH_TOKEN`, `GITLAB_HOST`,
`GITLAB_REPO`. It supports non-interactive operation via `GLAB_NO_PROMPT`, `GLAB_CHECK_UPDATE`
and `NO_COLOR`, and reads repository remotes/branches without invoking `git`.

## Tests

The parity suite runs 66 cases against a local fake GitLab served over TLS on `127.0.0.1:443`.
It checks stdout/stderr bytes, exit codes, `--jq` results, JSON output, error boxes and request
counts (blab must never make more REST/GraphQL requests than glab):

```sh
# in WSL as root (needs port 443 and the test CA; mount namespaces isolate /etc/hosts and certs)
wsl -u root bash test/all.sh

# or use a prebuilt binary
wsl -u root bash test/all.sh --only mr
BLAB=/tmp/blab wsl -u root bash test/all.sh
```

See [test/README.md](test/README.md) for the harness details.

## Benchmarks

### Fake GitLab (local, isolated)

```sh
wsl -u root bash bench/run.sh --rivals             # main rows
wsl -u root bash bench/run.sh --rivals --second    # alternate sizes, two CPUs
python3 bench/publish.py bench/results/<main>.json bench/results/<second>.json
```

This measures `blab`, upstream `glab`, `curl+jq` and `xh+jq` against the local TLS server, then
`publish.py` updates `docs/numbers.md`, `docs/numbers-*.svg` and the benchmark block above.
Use `--only WORD` or `--seconds S` for quick targeted runs.

### Real GitLab.com (`bbench`)

```sh
# build bbench once from a Blood source checkout
(cd ../blood && blood build bbench.main -o /path/to/blab/work/bin/bbench)

BBENCH=work/bin/bbench bash bench/real.sh
# or a subset:
RUNS=3 ONLY="mr " BBENCH=work/bin/bbench bash bench/real.sh
```

`bench/real.sh` stages both binaries in `/tmp`, uses a tokenless config, checks GitLab.com's
unauthenticated rate budget (500 requests/minute), and runs `bbench` with
`-w 1 -r 5 --tier strict-1to1` per row. Results and the generated
[docs/numbers-real.md](docs/numbers-real.md) are written under
`bench/results/real-<date>-<commit>/`. See
[test/README.md](test/README.md#real-gitlabcom-benchmark-bbench) for methodology and row details.

## License and origins

[MIT](LICENSE). JSON/jq support and parts of the test/benchmark layout are adapted from Maria's
`bh` (MIT); Blood's HTTP/TLS packages and other third-party components are credited in
[ORIGINS.md](ORIGINS.md) and [THIRD-PARTY.md](THIRD-PARTY.md).

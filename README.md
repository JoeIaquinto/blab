# blab

The [GitLab CLI](https://gitlab.com/gitlab-org/cli) (`glab` 1.141.0), written in [Blood](https://blood-lang.org).

`blab` speaks the GitLab REST and GraphQL APIs directly through Blood's native HTTP and TLS
packages. It reads git configuration without shelling out, renders glab's non-TTY output, supports
`--output json`/`-F json`, `--jq`, and implements glab's command tree in Blood. See
[docs/coverage.md](docs/coverage.md) for verified behavior and known limits.

## How much faster

<!-- numbers-picture -->
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/numbers-dark.svg">
  <img src="docs/numbers-light.svg" alt="View a merge request: blab 2.6 ms, glab 49 ms. Read one project: blab 5.6 ms, curl 15 ms, xh 25 ms, glab 61 ms. Filter 100 merge requests: blab 17 ms, curl 28 ms, xh 39 ms, glab 75 ms. Read a diff: blab 20 ms, glab 67 ms. List pipelines: blab 2.8 ms, glab 49 ms. List releases: blab 3.7 ms, glab 50 ms." width="760">
</picture>
<!-- /numbers-picture -->

Fastest in <!-- numbers-count -->45 of 46 tests, tied in 1, behind in 0<!-- /numbers-count -->.

[All tests and numbers](docs/numbers.md)

## On a real repository: `gitlab-org/gitlab`

End-to-end against the live public GitLab.com API, with timing, output verification and statistics done by Blood's [`bbench`](https://github.com/anomalyco/blood). Every row passes bbench's BLAKE3 stdout + exit-code parity check before timing (5 timed runs after 1 warmup; live network latency is included). Raw results are in [`bench/results/real-2026-12-23-2cfa8bb`](bench/results/real-2026-12-23-2cfa8bb) and the full table is in [docs/numbers-real.md](docs/numbers-real.md).

- blab was faster in **18 of 18 rows**, geometric mean speedup **3.04x** (glab time / blab time)
- Peak RSS was lower in **18 of 18 rows** (~7-15 MB vs ~52-65 MB)
- Examples: `api projects/gitlab-org%2Fgitlab` 166 ms vs 625 ms; 100 merge requests 698 ms vs 1.34 s; `mr view` 285 ms vs 681 ms; `mr list` 437 ms vs 876 ms; `repo view` 362 ms vs 691 ms; `--version` 0.55 ms vs 317 ms

Re-run with `BBENCH=/path/to/bbench bash bench/real.sh` (see [test/README.md](test/README.md#real-gitlabcom-benchmark-bbench)).

## Build

```sh
./build.sh linux glab       # needs Blood 0.0.21 (and clang for the Blood build)
export PATH=$PWD:$PATH      # optional: still ahead of the original glab if installed
GLAB_HOST=gitlab.com glab --version
```

`blab` provides the commands below and uses glab's configuration (`~/.config/glab-cli/config.yml`,
`GLAB_CONFIG_DIR`) and environment (`GITLAB_TOKEN`/`GITLAB_ACCESS_TOKEN`/`OAUTH_TOKEN`,
`GITLAB_HOST`, `GITLAB_REPO`).

## Commands

- `api` — REST and GraphQL requests with `-X/--method`, `-f/--raw-field`, `-F/--field`, `-H/--header`,
  `--input`, `--paginate`, `--output json|ndjson`, `--jq`, `-i/--include`, `--silent`, placeholders
- `mr` — list, view, diff, create, close, reopen, merge, update, approve, revoke, delete, note,
  todo, subscribe/unsubscribe, rebase, issues, for
- `issue` — list, view, create, note, close, reopen, update, delete, subscribe/unsubscribe
- `ci`, `job` — list, view, status, get, trace/log, run, retry, cancel, delete, lint, artifact
- `release` — list, view, create, delete, upload, download
- `repo` — view, list, create, fork, clone, delete, contributors, archive
- `auth`, `config`, `alias` — status, login, logout; get, set, list, path; list, set, delete,
  expand
- `label`, `milestone`, `variable`, `schedule`, `snippet`, `deploy-key`, `deploy-token`, `ssh-key`,
  `gpg-key`, `token`, `runner`, `securefile`
- `search`, `todo`, `user`, `work-items`, `incident`, `iteration`, `timelog`
- `container-registry`, `packages`, `service-account`, `skills`, `stack`, `changelog`, `check-update`,
  `whatsnew`
- API-backed parts of `analytics`, `artifact-central`, `attestation`, `autoflow`, `cluster`,
  `dependency-firewall`, `duo`, `govern`, `minder`, `opentofu`, `orbit`, `runner-controller`,
  `security`
- `version`, `completion`, `help`

## Tests

```sh
# from WSL as root (the fake GitLab listens on 127.0.0.1:443 with a test CA)
wsl -u root bash test/all.sh
```

Compares `blab` and glab 1.141.0 on made-up data served from a local TLS server: output, errors,
exit codes, request counts, jq filters and broken replies. It needs no GitLab login.

## Benchmarks

```sh
wsl -u root bash bench/run.sh --rivals
python3 bench/publish.py bench/results/<a>.json bench/results/<b>.json
```

Measures wall time, processor time and peak memory of `blab`, glab and curl+jq against a made-up
GitLab over real TLS, and writes the numbers into `README.md` and `docs/numbers.md`.

## License

[MIT](LICENSE). See [ORIGINS.md](ORIGINS.md) and [THIRD-PARTY.md](THIRD-PARTY.md).

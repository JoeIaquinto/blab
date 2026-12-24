# blab

The [GitLab CLI](https://gitlab.com/gitlab-org/cli) (`glab` 1.141.0), written in [Blood](https://blood-lang.org).

`blab` speaks the GitLab REST and GraphQL APIs directly through Blood's native HTTP and TLS
packages. It reads git configuration without shelling out, renders glab's non-TTY output, supports
`--output json`/`-F json`, `--jq`, and implements the command surface in Blood.

## How much faster

<!-- numbers-picture -->
The benchmark numbers are filled in by `bench/publish.py` from `bench/results/`.
<!-- /numbers-picture -->

Fastest in <!-- numbers-count -->the benchmark suite<!-- /numbers-count -->.

[All tests and numbers](docs/numbers.md)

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

# Where this code comes from

`blab` was written as a Blood 0.0.21 implementation of the GitLab CLI (`glab` 1.141.0). It reuses
Maria's MIT-licensed pure-Blood JSON and jq modules from [bh](https://github.com/maria-rcks/bh),
and follows the command semantics of [GitLab CLI](https://gitlab.com/gitlab-org/cli) (MIT).

## Reused from bh

| bh files | blab files | Use |
|---|---|---|
| `src/json.blood` | `src/json.blood` | JSON AST, parser and Go-compatible serializer |
| `src/jq_parse.blood`, `src/jq_run.blood`, `src/jq_need.blood`, `src/jq_sure.blood`, `src/jq_regex.blood` | same names | gojq-compatible filter parser and evaluator for `--jq` |
| `bench/measure.c`, `bench/races.py`, parts of `bench/bench.py`, `bench/publish.py`, `test/` layout | `bench/`, `test/` | process timing, SVG race charts, TLS test harness |

The namespace was changed to `blab`; behavior and comments are otherwise bh's.

## Read for behavior

- **GitLab CLI 1.141.0**: command flags, REST/GraphQL endpoints, JSON output shape and non-TTY text
  formatting from `internal/commands/*`, `internal/config/*`, `internal/glrepo/*`, `internal/api/*`.
- **Maria's bh**: structure of the JSON/jq modules, test harness and benchmark presentation.
- **Blood 0.0.21**: `pkg/http` and `pkg/tls` for native HTTP/1.1 over TLS 1.3, `std.sys` for
  environment, files, environment and process args, and `std.compress.gzip` for encoded responses.

## Runtime behavior

`blab` performs no shelling out to `curl`, `git`, `glab` or other programs. It reads git
configuration and `.git/HEAD` directly, speaks HTTP through Blood's `http.Client`, and parses and
formats JSON and jq in Blood.

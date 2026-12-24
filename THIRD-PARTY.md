# Third-party code and licenses

`blab` is MIT licensed (see [LICENSE](LICENSE)). It is built on and borrows from the following
MIT-licensed projects. It is not made or endorsed by GitLab.

- **bh** (https://github.com/maria-rcks/bh), Copyright (c) 2026 maria-rcks, MIT.
  The pure-Blood JSON encoder/parser (`src/json.blood`) and jq parser/runner
  (`src/jq_parse.blood`, `src/jq_run.blood`, `src/jq_need.blood`, `src/jq_sure.blood`,
  `src/jq_regex.blood`) come from bh. The test and benchmark harness layout is adapted from bh's
  `test/` and `bench/` directories.
- **GitLab CLI (glab)** (https://gitlab.com/gitlab-org/cli), Copyright (c) 2022-present GitLab Inc.
  and Copyright (c) 2019 GitHub Inc., MIT. `blab` implements the command-line surface, output
  formats and API behavior of glab 1.141.0 from its source and binary.
- **Blood** (https://github.com/anomalyco/blood), Copyright (c) anomalyco, MIT. `blab` is written
  in Blood and uses its `http`, `tls`, `regex`, and standard library packages.
- **gojq** (https://github.com/itchyny/gojq), Copyright (c) itchyny, MIT. The jq semantics in the
  copied bh modules follow gojq 0.12.x, which is also what glab uses for `--jq`.
- **Go standard library / encoding/json conventions**: output formatting matches Go's
  `encoding/json` and `net/url` behavior, as used by glab.

Full license texts: see `licenses/` in this repository once populated, or the upstream projects.

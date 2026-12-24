# Coverage and limits

`blab` implements the `glab` 1.141.0 command tree in Blood. This file records what is verified and
what intentionally behaves differently.

## Verified against glab 1.141.0

`test/all.sh` runs 66 cases against a fake GitLab over TLS and requires identical exit status,
stdout and stderr, plus no more REST/GraphQL requests than glab. All 66 pass (`66 of 66 equal`):

- `api`: REST reads, GraphQL, `--jq`, `--paginate`, `--output`, error/404/401 handling, request
  bodies/query serialization, headers, placeholders, `--input`, `--form`, `--silent`
- `mr`: `list`, `view`, `diff`, `--comments`, JSON, `--jq`, mutations and notes
- `issue`: `list` (including `-O json`, `-O json --jq`), `view`, `--comments`, JSON
- `ci`: `list`, `get`, non-TTY refusal for `ci view`
- `release`: `list`, `view`, 404s
- `repo`: `view`, JSON, `--jq`, 404s

The benchmark (`bench/run.sh`) verifies the same answers on 23 rows before timing `blab`, glab,
curl+jq and xh+jq; see [numbers.md](numbers.md).

## Behavior notes

- Output matches glab's non-TTY (piped) presentation. Colours, pagers, TTY tables and interactive
  TUIs are not rendered; prompts are skipped in favour of explicit flags and `GLAB_NO_PROMPT`-style
  non-interactive behavior.
- Git repository resolution reads `.git/config`, worktree gitdir files and `.git/HEAD` directly.
  It never runs `git`. Commands that would need git to change the working tree (`mr checkout`,
  `repo clone`, `stack` navigation/sync) print the URL or instructions instead.
- Auth reads `GITLAB_TOKEN`, `GITLAB_ACCESS_TOKEN`, `OAUTH_TOKEN`, config tokens and job tokens.
  `auth login --token` / `--stdin` persists a token to `config.yml`; browser/device OAuth and OS
  keyring storage are not implemented.
- JSON output for the struct-printing commands is normalized to the fields glab's Go SDK emits
  (drops SDK-absent fields and trims timestamp fractions). Raw `api` output is never rewritten.

## External integrations

These glab features depend on external programs or services and return an explicit error explaining
what is unsupported, rather than pretending to succeed:

- `attestation verify` (Sigstore/cosign verification)
- `duo cli` and `minder`/`orbit` CLI installers/launchers, `artifact-central publish` package-manager
  configuration, `autoflow` relay daemon
- `cluster agent bootstrap/update-kubeconfig/graph` (kubectl/flux/kubeconfig mutation)
- `dependency-firewall` package-manager proxy wrappers and job-proxy daemon
- `opentofu init` (external `tofu`/`terraform`)
- `repo fork --wait` polling and `release create --publish-to-catalog` package registry publishing

API-backed subcommands in the same groups (list/get/create/update/delete/status/token operations)
are implemented against GitLab REST/GraphQL.

## Known smaller gaps

- Some list subcommands fetch only the first page where glab has multi-page loops (for example
  `token list`, `runner list`); `--paginate` is implemented for the `api` command and MR/issue list
  paths.
- `mr create --fill` derives text from the branch name rather than git commits.
- Markdown in `release view` / `issue view` is plain-rendered, not glamour-wrapped (except release
  description padding matching the tested output).
- `--web` prints the URL instead of opening a browser.
- Date/duration arithmetic in a few auxiliary commands uses UTC or local TZif offsets.
- A few text tables for secondary resources are approximations of glab's tables; JSON output is the
  reliable machine interface.

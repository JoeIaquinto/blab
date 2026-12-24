# blab contributor notes

`blab` is the GitLab CLI (`glab` 1.141.0 compatible) written in Blood 0.0.21. It uses Blood's native
`pkg/http` client and `pkg/tls` (no shelling out, no C TLS library) and the existing pure-Blood
JSON/jq implementation from Maria's `bh` (MIT, see ORIGINS.md / THIRD-PARTY.md).

## Build and check

From WSL (Ubuntu, Blood installed at `~/.blood/bin/blood`):

```
wsl -e bash /mnt/c/Users/iaqui/AppData/Local/Temp/opencode/scripts/proj.sh blood check
wsl -e bash /mnt/c/Users/iaqui/AppData/Local/Temp/opencode/scripts/proj.sh blood build blab.main -o /tmp/blab
```

`proj.sh` only sets PATH and cds to this project (`/mnt/c/Users/iaqui/OneDrive/Documents/Default Project/blab`).

## Existing shared modules (do not edit unless assigned)

- `src/json.blood`: `J` JSON enum, `parse_json(d, sorted)`, `write_json(v, Style, mut bytes)`,
  `Style.Plain|Html` (use `.Html` for glab's Go `encoding/json` output, `.Plain` for jq).
- `src/jq_*.blood`: `parse_jq`, `run_jq`, `run_filter`, `jq_text`, `E`, `Ran`, `Stop`.
- `src/util.blood`: string/byte/env/path helpers (`pct_encode`, `query_escape`, `parse_u64`,
  `ascii_lower`, `env_text`, `write_stdout`, `replace_all`, ...).
- `src/cli.blood`: `parse_flags(words, specs) -> Parsed fails { CliErr }`,
  `FlagSpec`, `sw(name, short)`, `val(name, short)`, `long(name)`, `lsw(name)`,
  `Parsed.last/has/bool_of/value/all/sliced/u64_of/help`.
- `src/config.blood`: `Config`, `RepoRef`, `Target`, `load_config()`,
  `resolve_repo(cfg, repo_flag)`, `current_branch()`, `Target.api_base(graphql)`.
- `src/net.blood`: `Reply`, `Body`, `NetErr`, `send(target, method, url, body, extra_headers)`,
  `send_follow`, `link_next`, `error_message`, `reply_error`.
- `src/output.blood`: `CmdResult` (`out: Bytes`, `err: str`, `code: u8`) with `.write`,
  `.writeln`, `.errln`, `.fail(msg)`, `.fail_glab(msg)`, plus `emit_json_value`,
  `emit_json_raw`, `jq_apply_raw`, `jq_apply_value`, `j_get`, `j_str`, `j_bool`,
  `j_int`, `j_u64`, `j_arr`, `j_has`.
- `src/core.blood`: `target_for(cfg, repo_flag, hostname)`, `project_path(repo)`,
  `group_path(group)`, `api_get`, `api_call`, `api_post_json`, `api_put_json`, `api_delete`,
  `reply_json`, `status_ok`, `api_error`, `pairs_json`, `query_from_pairs`.

## Command module convention

Each command group lives in its own file `src/cmd_<group>.blood`, namespace `blab`, and exports
one entry point:

```blood
pub fn run_<group>(words: [str], cfg: Config, mut r: CmdResult) -> CmdResult needs { http.Client, std.sys.Env, std.sys.Fs, std.sys.Stdio } {
    ...
    r
}
```

`words` are the arguments after the top-level command (first word is the subcommand). Prefix every
private helper and type in your file with the group name (`mr_`, `issue_`, `ci_`, ...) so files do
not collide in the shared `blab` namespace.

Commands that support JSON output use `-F/--output` (`text`|`json`, default `text`) and `--jq`
(only valid with `--output json`); parse them with `parse_flags`, emit with `emit_json_value` /
`emit_json_raw`. Text output should match glab 1.141.0's non-TTY output (no colors, no pager).

Never edit files outside your assigned list. Never write scratch files into the repo; use `/tmp`
for experiments. Keep changes compiling: other module files may be in flux, so judge `blood check`
diagnostics by the file path they name.

## References

- glab Go source (1.141.0): `/home/iaqui/refs/glab/internal/commands/<group>/`
- real glab binary: `/home/iaqui/refs/bin/glab` (use `HOME=/tmp/glabtesthome`; can query public
  gitlab.com projects such as `projects/gitlab-org%2Fcli` unauthenticated)
- Maria's bh source: `/home/iaqui/refs/bh/src/`
- Blood skill: `/home/iaqui/refs/blood/skills/blood/SKILL.md`

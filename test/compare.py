"""Runs the same commands through blab and real glab 1.141.0 against the fake GitLab over TLS.

Normally started by test/all.sh (as root, in alone.sh + with_tls.sh):

    python3 test/compare.py [--blab PATH] [--glab PATH] [--project o/r] [--seed N] [--only WORD]

Defaults come from the environment (BLAB, REAL_GLAB/GLAB) or work/bin/glab and work/real/glab.
Exit status, stdout and stderr must match. Text is compared byte for byte. JSON is compared
semantically, so key order and whitespace do not matter. For commands that print glab's own Go
structs (mr view -F json, mr list -F json, ...), a field that glab prints with its zero value
(null, false, 0, "", [], {}) may be missing from blab's JSON; every other field must match.
For --jq output, both sides are compared as JSON when both parse as JSON, else byte for byte.

Each invocation gets its own config directory with its own token (glpat-madeup-<n>-<who>), so the
server's ASKED log tells which program made which requests. blab must not make more REST or more
GraphQL requests than glab for any case; the cost table is printed either way.

Exit 1 on any difference (or excess request).
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import quote


def C(name, args, mode="bytes", auth="ok", group=None):
    return {"name": name, "args": args, "mode": mode, "auth": auth, "group": group or name.split(":", 1)[0]}


def cases(proj):
    P = proj
    PE = quote(proj, safe="")
    L = []
    add = lambda *a, **k: L.append(C(*a, **k))

    # --- api: raw REST and GraphQL ---
    add("api: one project", ["api", "projects/" + PE], "json")
    add("api: one project, numeric sentinel id 42", ["api", "projects/42"], "json")
    add("api: one project, --jq", ["api", "projects/" + PE, "--jq", ".path_with_namespace"], "jq")
    add("api: one project, --jq several values", ["api", "projects/" + PE, "--jq", ".id, .name, .namespace.full_path"], "jq")
    add("api: one project, --jq missing is null", ["api", "projects/" + PE, "--jq", ".missing"], "jq")
    add("api: one project, --jq array", ["api", "projects/" + PE, "--jq", ".topics[]"], "jq")
    add("api: merge requests, one page", ["api", "projects/" + PE + "/merge_requests?per_page=3"], "json")
    add("api: merge requests, --paginate", ["api", "projects/" + PE + "/merge_requests?per_page=3", "--paginate"], "json")
    add("api: merge requests, --paginate --jq", ["api", "projects/" + PE + "/merge_requests?per_page=3", "--paginate", "--jq", ".[] | \"\\(.iid) \\(.source_branch)\""], "jq")
    add("api: issues, one page", ["api", "projects/" + PE + "/issues?state=opened&per_page=5"], "json")
    add("api: one merge request", ["api", "projects/" + PE + "/merge_requests/12"], "json")
    add("api: merge request changes, --jq", ["api", "projects/" + PE + "/merge_requests/12/changes", "--jq", ".changes | length"], "jq")
    add("api: merge request versions, --jq", ["api", "projects/" + PE + "/merge_requests/12/versions", "--jq", ".[0].id"], "jq")
    add("api: merge request discussions, --jq", ["api", "projects/" + PE + "/merge_requests/12/discussions", "--jq", "length"], "jq")
    add("api: pipelines, one page", ["api", "projects/" + PE + "/pipelines?per_page=2"], "json")
    add("api: pipeline jobs, one page", ["api", "projects/" + PE + "/pipelines/50001/jobs?per_page=2"], "json")
    add("api: job trace", ["api", "projects/" + PE + "/jobs/500011/trace"], "bytes")
    add("api: releases, one page", ["api", "projects/" + PE + "/releases?per_page=2"], "json")
    add("api: repository tree", ["api", "projects/" + PE + "/repository/tree"], "json")
    add("api: user", ["api", "user"], "json")
    add("api: graphql", ["api", "graphql", "-f", "query=query { currentUser { username name } }"], "json")
    add("api: graphql --jq", ["api", "graphql", "-f", "query=query { currentUser { username } }", "--jq", ".data.currentUser.username"], "jq")
    add("api: --jq runtime error", ["api", "projects/" + PE, "--jq", ".items[]"], "jq")
    add("api: --jq syntax error", ["api", "projects/" + PE, "--jq", ".name |"], "jq")
    add("api: 404 merge request", ["api", "projects/" + PE + "/merge_requests/9999"], "json")
    add("api: 404 unknown endpoint", ["api", "projects/" + PE + "/bogus"], "json")
    add("api: 404 unknown project", ["api", "projects/none%2Fnone"], "json")
    add("api: 401 bad token", ["api", "projects/" + PE], "json", auth="bad")

    # --- merge requests ---
    add("mr: list", ["mr", "list", "-R", P])
    add("mr: list -F json", ["mr", "list", "-R", P, "-F", "json"], "struct")
    add("mr: list --all", ["mr", "list", "-R", P, "--all"])
    add("mr: list --page 2 --per-page 5", ["mr", "list", "-R", P, "--page", "2", "--per-page", "5"])
    add("mr: list -F json --jq", ["mr", "list", "-R", P, "-F", "json", "--jq", ".[0].title"], "jq")
    add("mr: view", ["mr", "view", "12", "-R", P])
    add("mr: view -F json", ["mr", "view", "12", "-R", P, "-F", "json"], "struct")
    add("mr: view -F json --jq", ["mr", "view", "12", "-R", P, "-F", "json", "--jq", ".title, .state"], "jq")
    add("mr: view --comments", ["mr", "view", "12", "-R", P, "--comments"])
    add("mr: view --comments -F json", ["mr", "view", "12", "-R", P, "--comments", "-F", "json"], "struct")
    add("mr: diff", ["mr", "diff", "12", "-R", P])
    add("mr: diff --raw", ["mr", "diff", "12", "-R", P, "--raw"])
    add("mr: view 404", ["mr", "view", "9999", "-R", P])
    add("mr: diff 404", ["mr", "diff", "9999", "-R", P])
    add("mr: view -F json --jq runtime error", ["mr", "view", "12", "-R", P, "-F", "json", "--jq", ".nope[]"], "jq")
    add("mr: view -F json --jq syntax error", ["mr", "view", "12", "-R", P, "-F", "json", "--jq", ".title |"], "jq")

    # --- issues ---
    add("issue: list", ["issue", "list", "-R", P])
    add("issue: list -O json", ["issue", "list", "-R", P, "-O", "json"], "struct")
    add("issue: list --page 2 --per-page 5", ["issue", "list", "-R", P, "--page", "2", "--per-page", "5"])
    add("issue: list -O json --jq", ["issue", "list", "-R", P, "-O", "json", "--jq", ".[0].title"], "jq")
    add("issue: view", ["issue", "view", "12", "-R", P])
    add("issue: view -F json", ["issue", "view", "12", "-R", P, "-F", "json"], "struct")
    add("issue: view --comments", ["issue", "view", "12", "-R", P, "--comments"])
    add("issue: view --comments -F json", ["issue", "view", "12", "-R", P, "--comments", "-F", "json"], "struct")
    add("issue: view 404", ["issue", "view", "9999", "-R", P])

    # --- ci ---
    add("ci: list", ["ci", "list", "-R", P])
    add("ci: list -F json", ["ci", "list", "-R", P, "-F", "json"], "struct")
    add("ci: view is refused without a TTY", ["ci", "view", "12", "-R", P])
    add("ci: get -p 50001", ["ci", "get", "-p", "50001", "-R", P])

    # --- releases ---
    add("release: list", ["release", "list", "-R", P])
    add("release: list -F json", ["release", "list", "-R", P, "-F", "json"], "struct")
    add("release: view", ["release", "view", "v1.0.0", "-R", P])
    add("release: view -F json", ["release", "view", "v1.0.0", "-R", P, "-F", "json"], "struct")
    add("release: view 404", ["release", "view", "nope", "-R", P])

    # --- repo ---
    add("repo: view", ["repo", "view", "-R", P])
    add("repo: view -F json", ["repo", "view", "-R", P, "-F", "json"], "struct")
    add("repo: view -F json --jq", ["repo", "view", "-R", P, "-F", "json", "--jq", ".path_with_namespace"], "jq")
    add("repo: view 404 project", ["repo", "view", "o/none"])
    return L


# ---- comparison ----------------------------------------------------------------------------------

def is_default(v):
    """A JSON value glab prints for a Go zero value (nil pointer, false, 0, "", empty list/map)."""
    if v is None or v is False or v == "" or v == [] or v == {}:
        return True
    if isinstance(v, (int, float)) and not isinstance(v, bool) and v == 0:
        return True
    return False


def scalar_eq(a, b, lenient):
    if isinstance(a, bool) != isinstance(b, bool):
        return False
    if a == b:
        return True
    if lenient and a is None and is_default(b):
        return True
    return False


def json_diff(a, b, path, out, lenient, limit=10):
    """Compare ours (a) against glab's (b). Appends human-readable differences to out."""
    if len(out) >= limit:
        return
    if isinstance(b, dict):
        if not isinstance(a, dict):
            out.append("%s: ours is %s, glab has an object" % (path or "$", type(a).__name__))
            return
        for k, bv in b.items():
            p = "%s.%s" % (path, k) if path else k
            if k not in a:
                if lenient and is_default(bv):
                    continue
                out.append("%s: missing (glab: %s)" % (p, brief(bv)))
            else:
                json_diff(a[k], bv, p, out, lenient, limit)
            if len(out) >= limit:
                return
        for k in a:
            if k not in b:
                p = "%s.%s" % (path, k) if path else k
                out.append("%s: unexpected key (ours: %s)" % (p, brief(a[k])))
                if len(out) >= limit:
                    return
    elif isinstance(b, list):
        if not isinstance(a, list):
            out.append("%s: ours is %s, glab has an array" % (path or "$", type(a).__name__))
            return
        if len(a) != len(b):
            out.append("%s: %d items, glab has %d" % (path or "$", len(a), len(b)))
            return
        for i, (x, y) in enumerate(zip(a, b)):
            json_diff(x, y, "%s[%d]" % (path, i), out, lenient, limit)
            if len(out) >= limit:
                return
    else:
        if not scalar_eq(a, b, lenient):
            out.append("%s: ours %s, glab %s" % (path or "$", brief(a), brief(b)))


def brief(v):
    s = json.dumps(v, ensure_ascii=False)
    return s if len(s) <= 90 else s[:87] + "..."


def json_values(data):
    """Parse a stream of one or more JSON values (what --paginate prints). None if it isn't JSON."""
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError:
        return None
    dec = json.JSONDecoder()
    vals, i, n = [], 0, len(text)
    while True:
        while i < n and text[i] in " \t\r\n":
            i += 1
        if i >= n:
            break
        try:
            v, i = dec.raw_decode(text, i)
        except ValueError:
            return None
        vals.append(v)
    return vals


def compare_out(ours, theirs, mode):
    """Returns a list of difference lines (empty if equal)."""
    if ours == theirs:
        return []
    if mode == "bytes":
        return [first_diff(ours, theirs)]
    if mode == "struct":
        a, b = json_values(ours), json_values(theirs)
        if b is None:
            return [first_diff(ours, theirs)] + ["(glab's output is not JSON)"]
        if a is None:
            return [first_diff(ours, theirs)] + ["(ours is not JSON; glab's parses)"]
        out = []
        json_diff(a, b, "", out, True)
        return out
    # "json" (strict) and "jq" (strict JSON when both sides parse, else bytes)
    a, b = json_values(ours), json_values(theirs)
    if mode == "jq" and (a is None or b is None):
        return [first_diff(ours, theirs)]
    if a is not None and b is not None:
        out = []
        json_diff(a, b, "", out, False)
        return out
    return [first_diff(ours, theirs)] + ["(not both JSON: ours %s, glab %s)" % (a is not None, b is not None)]


def first_diff(a, b):
    n = min(len(a), len(b))
    i = next((k for k in range(n) if a[k] != b[k]), n)
    return "bytes differ at %d of %d/%d:\n      ours %r\n      glab %r" % (i, len(a), len(b), a[max(0, i - 50): i + 110], b[max(0, i - 50): i + 110])


CONFIG = """check_update: false
hosts:
    gitlab.test:
        token: %s
        api_protocol: https
        git_protocol: https
        user: ada
"""


def base_env(home):
    return {
        "HOME": home, "PATH": "/usr/bin:/bin", "LANG": "C.UTF-8", "LC_ALL": "C.UTF-8", "TZ": "UTC",
        "GITLAB_HOST": "gitlab.test", "GLAB_CHECK_UPDATE": "false", "GLAB_SEND_TELEMETRY": "false",
        "GLAB_NO_PROMPT": "1", "GLAB_NO_MINDER_PROMPT": "1", "NO_COLOR": "1",
    }


def run_one(prog, args, env, timeout):
    try:
        p = subprocess.run([prog] + args, env=env, capture_output=True, stdin=subprocess.DEVNULL, timeout=timeout)
        return p.returncode, p.stdout, p.stderr
    except subprocess.TimeoutExpired:
        return "hung", b"", b"timeout"
    except OSError as e:
        return "error", b"", str(e).encode()


def main():
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--blab", default=os.environ.get("BLAB") or "work/bin/glab")
    p.add_argument("--glab", default=os.environ.get("REAL_GLAB") or os.environ.get("GLAB") or "work/real/glab")
    p.add_argument("--project", default="o/r")
    p.add_argument("--seed", type=int, default=1)
    p.add_argument("--only", default="", help="run only cases whose group or name contains this word")
    p.add_argument("--jobs", type=int, default=min(8, os.cpu_count() or 4))
    p.add_argument("--timeout", type=float, default=40)
    p.add_argument("--list", action="store_true", help="list the cases and exit")
    p.add_argument("--keep", action="store_true", help="keep the temporary directory")
    a = p.parse_args()

    blab, glab = os.path.abspath(a.blab), os.path.abspath(a.glab)
    all_cases = cases(a.project)
    run = [c for c in all_cases if a.only in c["name"] or a.only in c["group"]]
    if not run:
        sys.exit("compare.py: no case matches %r" % a.only)
    if a.list:
        for c in run:
            print("%-6s %-28s %s" % (c["mode"], c["name"], " ".join(c["args"])))
        return 0
    for label, b in (("blab", blab), ("glab", glab)):
        if not os.path.isfile(b) or not os.access(b, os.X_OK):
            sys.exit("compare.py: %s binary not found or not executable: %s" % (label, b))

    d = tempfile.mkdtemp(prefix="blab-compare-")
    home = d + "/home"
    os.mkdir(home)
    envs, tokens = [], []
    for i, c in enumerate(run):
        pair = []
        for who in ("b", "g"):
            cdir = "%s/conf/%d/%s" % (d, i, who)
            os.makedirs(cdir)
            tok = ("glpat-wrong-%d-%s" if c["auth"] == "bad" else "glpat-madeup-%d-%s") % (i, who)
            cf = cdir + "/config.yml"
            open(cf, "w").write(CONFIG % tok)
            os.chmod(cf, 0o600)
            e = dict(base_env(home), GLAB_CONFIG_DIR=cdir, TMPDIR=d)
            pair.append((e, tok))
        envs.append(pair)
        tokens.append((pair[0][1], pair[1][1]))

    def ask(i):
        c = run[i]
        o = run_one(blab, c["args"], envs[i][0][0], a.timeout)
        g = run_one(glab, c["args"], envs[i][1][0], a.timeout)
        return o, g

    t0 = time.time()
    with ThreadPoolExecutor(max(1, a.jobs)) as ex:
        got = list(ex.map(ask, range(len(run))))

    # Request counts per invocation come from the server's ASKED log, keyed by token.
    asked = os.environ.get("ASKED")
    have_costs = bool(asked and os.path.exists(asked))
    rest = defaultdict(lambda: [0, 0]); gql = defaultdict(lambda: [0, 0])
    if have_costs:
        known = {}
        for i, (tb, tg) in enumerate(tokens):
            known[tb] = (i, 0)
            known[tg] = (i, 1)
        for line in open(asked, encoding="utf-8", errors="replace"):
            parts = line.split()
            if len(parts) < 4 or parts[3] not in known:
                continue
            i, w = known[parts[3]]
            (gql if parts[1].split("?")[0].endswith("/api/graphql") else rest)[i][w] += 1

    bad = 0
    equal = 0
    for c, (o, g) in zip(run, got):
        problems = []
        if o[0] != g[0]:
            problems.append("exit: ours %s, glab %s" % (o[0], g[0]))
        if o[1] != g[1]:
            problems += ["stdout: " + x for x in compare_out(o[1], g[1], c["mode"])]
        if o[2] != g[2]:
            problems.append("stderr: " + first_diff(o[2], g[2]))
        if problems:
            bad += 1
            if bad <= 25:
                print("DIFF %s" % c["name"])
                print("     glab %s" % " ".join(c["args"]))
                for x in problems[:8]:
                    print("  " + x)
        else:
            equal += 1

    more = []
    total = defaultdict(lambda: [0, 0, 0, 0])
    for i, c in enumerate(run):
        r, q = rest[i], gql[i]
        t = total[c["group"]]
        for k, n in enumerate(r + q):
            t[k] += n
        if r[0] > r[1] or q[0] > q[1]:
            more.append((c, r, q))

    if have_costs:
        print("\ncost by group (requests):        blab REST  glab REST   blab GQL  glab GQL")
        for k in sorted(total):
            t = total[k]
            print("  %-30s %9d  %9d  %9d  %9d" % (k, t[0], t[1], t[2], t[3]))
        for c, r, q in more:
            print("MORE %s: blab %d REST, %d GraphQL; glab %d REST, %d GraphQL" % (c["name"], r[0], q[0], r[1], q[1]))
    else:
        print("\ncompare.py: ASKED is not set or the log is missing; request counts were not compared")

    print("\n%d of %d equal, %d different%s (seed %d, %.1f s)" % (equal, len(run), bad, ", %d with more requests" % len(more) if more else "", a.seed, time.time() - t0))
    failed = bad + len(more)
    if a.keep:
        print("kept: " + d)
    else:
        shutil.rmtree(d, ignore_errors=True)
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()

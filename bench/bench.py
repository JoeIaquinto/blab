"""Speed, processor time and peak memory of blab, real glab and curl with jq, in turn, against the
made-up GitLab over real TLS on 127.0.0.1:443.

    bench/run.sh [--rivals] [--second] [--only WORD] [--more NAME=PROGRAM] [--out FILE] [--seconds S]

Every program must give the same answer before it is measured. `--second` takes other sizes,
contents and two processors: look at it to confirm, not while tuning. `--more` adds another build of
blab. `--rivals` also measures xh with jq, at the rows xh can do, when xh is installed. `--only`
keeps the rows whose name contains WORD. Results are saved as JSON (by default under
bench/results/) for bench/publish.py.
"""
import argparse
import json
import os
import platform
import shutil
import statistics as S
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
W = ROOT + "/work"

p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
p.add_argument("--second", action="store_true", help="other sizes and contents, on two processors")
p.add_argument("--rivals", action="store_true", help="also measure xh + jq when xh is installed")
p.add_argument("--only", default="", help="only rows whose name contains this word")
p.add_argument("--more", action="append", default=[], help="NAME=PROGRAM: another build of blab to measure")
p.add_argument("--out", help="result JSON (default: bench/results/<date>-<commit>[-second].json)")
p.add_argument("--seconds", type=float, default=2.5, help="time budget per row (minimum 6 runs)")
a = p.parse_args()

BLAB = os.path.abspath(os.environ.get("BLAB") or (W + "/bin/glab"))
GLAB = os.path.abspath(os.environ.get("REAL_GLAB") or os.environ.get("GLAB") or (W + "/real/glab"))
for label, prog in (("blab", BLAB), ("glab", GLAB)):
    if not os.access(prog, os.X_OK):
        sys.exit("bench.py: %s is not executable: %s (build it or set BLAB / REAL_GLAB; see test/setup.sh)" % (label, prog))
CURL_BIN = shutil.which("curl") or "/usr/bin/curl"
JQ_BIN = shutil.which("jq") or "/usr/bin/jq"
for label, prog in (("curl", CURL_BIN), ("jq", JQ_BIN)):
    if not os.access(prog, os.X_OK):
        sys.exit("bench.py: needs %s (not found at %s)" % (label, prog))
XH = (shutil.which("xh") or ("/usr/bin/xh" if os.access("/usr/bin/xh", os.X_OK) else None)) if a.rivals else None
if a.rivals and not XH:
    print("rivals: xh is not installed; measuring blab, glab and curl only", flush=True)
RESERVED = {"blab", "glab", "curl", "xh"}
MORE = []
for m in a.more:
    name, sep, prog = m.partition("=")
    if not sep or not name or not prog:
        sys.exit("bench.py: --more wants NAME=PROGRAM, got %r" % m)
    if name in RESERVED or any(name == x[0] for x in MORE):
        sys.exit("bench.py: --more name %r is reserved or repeated" % name)
    MORE.append((name, os.path.abspath(prog)))
MEASURE = W + "/bin/measure"
if not os.access(MEASURE, os.X_OK):
    sys.exit("bench.py: %s is missing; run bench/run.sh, which compiles bench/measure.c" % MEASURE)

two = a.second
if two:
    cpus = sorted(os.sched_getaffinity(0))
    if len(cpus) > 2:
        os.sched_setaffinity(0, cpus[-2:])

d = tempfile.mkdtemp()
# Benchmarks must not run binaries from /mnt/c (9p): starting a 60 MB Go binary from there takes
# hundreds of milliseconds. Copy the programs and the measure helper to the local filesystem once.
stage = d + "/bin"
os.mkdir(stage)


def stage_copy(path, name):
    out = os.path.join(stage, name)
    shutil.copy2(path, out)
    os.chmod(out, 0o755)
    return out


BLAB = stage_copy(BLAB, "blab")
GLAB = stage_copy(GLAB, "glab")
MORE = [(nm, stage_copy(pg, nm)) for nm, pg in MORE]
MEASURE = stage_copy(MEASURE, "measure")
os.mkdir(d + "/c")
cfg = d + "/c/config.yml"
open(cfg, "w").write("check_update: false\nhosts:\n    gitlab.test:\n        token: glpat-madeup\n        api_protocol: https\n        git_protocol: https\n        user: ada\n")
os.chmod(cfg, 0o600)
env = {"HOME": d, "GLAB_CONFIG_DIR": d + "/c", "PATH": "/usr/bin:/bin", "LANG": "C.UTF-8", "LC_ALL": "C.UTF-8", "TZ": "UTC",
       "GITLAB_HOST": "gitlab.test", "GLAB_CHECK_UPDATE": "false", "GLAB_SEND_TELEMETRY": "false",
       "GLAB_NO_PROMPT": "1", "GLAB_NO_MINDER_PROMPT": "1", "NO_COLOR": "1"}
API = "https://gitlab.test/api/v4"
GRAPHQL = "https://gitlab.test/api/graphql"
CURL = "%s -fsS --compressed -H 'PRIVATE-TOKEN: glpat-madeup' " % CURL_BIN
XHCMD = ("%s --ignore-stdin --check-status GET " % XH) if XH else None

n = lambda x, y: y if two else x
many, some, few, big = n(100, 37), n(30, 12), n(5, 9), n(1000, 700)
diffkb, pages, gqn = n(300, 500), n(10, 7), n(50, 30)
mrcomments, issuecomments = n(250, 130), n(30, 12)


def q(s):
    return "'" + s.replace("'", "'\\''") + "'"


# jq filters whose results are plain text lines, so jq -r and glab --jq write the same bytes.
J_TSV = '.[] | [.iid, .source_branch] | @tsv'
J_OPEN = '.[] | select(.state == "opened") | [.iid, .state] | @tsv'
J_STATE = '.[] | [.iid, .state] | @tsv'


def api_row(name, path, jq=None, curl=True, xh=True, paginate=False):
    args = ["api", path] + (["--paginate"] if paginate else []) + (["--jq", jq] if jq else [])
    url = API + "/" + path
    suffix = (" | %s -r %s" % (JQ_BIN, q(jq))) if jq else ""
    curl_cmd = (CURL + q(url) + suffix) if curl else None
    xh_cmd = (XHCMD + q(url) + " 'PRIVATE-TOKEN: glpat-madeup'" + suffix) if (xh and XHCMD) else None
    return dict(name=name, args=args, curl=curl_cmd, xh=xh_cmd, mode="jq" if jq else "json",
                curl_mode="bytes" if jq else "json", xh_mode="bytes" if jq else "json")


GQ = 'query($n:Int!){project(fullPath:"o/r"){mergeRequests(first:$n){nodes{iid title state author{username}} pageInfo{hasNextPage endCursor}}}}'
GQ_ARGS = ["api", "graphql", "-f", "query=" + GQ, "-F", "n=%d" % gqn]
GQ_CURL = CURL + "-H 'Content-Type: application/json' -d " + q(json.dumps({"query": GQ, "variables": {"n": gqn}})) + " " + q(GRAPHQL)

PROJ = "projects/o%2Fr"
ROWS = [
    api_row("api, one project", PROJ),
    api_row("api, one project, --jq", PROJ, ".path_with_namespace"),
    api_row("api, %d merge requests" % some, PROJ + "/merge_requests?per_page=%d" % some),
    api_row("api, %d merge requests, --jq" % some, PROJ + "/merge_requests?per_page=%d" % some, J_TSV),
    api_row("api, %d merge requests" % many, PROJ + "/merge_requests?per_page=%d" % many),
    api_row("api, %d merge requests, --jq" % many, PROJ + "/merge_requests?per_page=%d" % many, J_OPEN),
    api_row("api, %d merge requests" % big, PROJ + "/merge_requests?per_page=%d" % big),
    api_row("api, %d merge requests, --jq" % big, PROJ + "/merge_requests?per_page=%d" % big, J_TSV),
    api_row("api --paginate, %d pages, --jq" % pages, PROJ + "/merge_requests?per_page=%d&last=%d" % (some, pages), J_STATE, curl=False, xh=False, paginate=True),
    dict(name="api graphql", args=GQ_ARGS, curl=GQ_CURL, xh=None, mode="json", curl_mode="json"),
    dict(name="mr view, title and state", args=["mr", "view", "12", "-R", "o/r", "-F", "json", "--jq", ".title, .state"], mode="jq"),
    dict(name="mr view, %d comments" % mrcomments, args=["mr", "view", str(mrcomments * 1000 + 12), "-R", "o/r", "-F", "json", "--comments"], mode="struct"),
    dict(name="mr list", args=["mr", "list", "-R", "o/r", "-F", "json"], mode="struct"),
    dict(name="mr list, %d items" % some, args=["mr", "list", "-R", "o/r", "--per-page", str(some)], mode="bytes"),
    dict(name="mr list, %d items, --jq" % many, args=["mr", "list", "-R", "o/r", "-F", "json", "--per-page", str(many), "--jq", J_STATE], mode="jq"),
    dict(name="mr diff, %d KB" % diffkb, args=["mr", "diff", str(diffkb * 1000 + 12), "-R", "o/r"], mode="bytes"),
    dict(name="issue view, with %d comments" % issuecomments, args=["issue", "view", str(issuecomments * 1000 + 12), "-R", "o/r", "-F", "json", "--comments"], mode="struct"),
    dict(name="issue list, %d issues" % some, args=["issue", "list", "-R", "o/r", "--per-page", str(some)], mode="bytes"),
    dict(name="ci list", args=["ci", "list", "-R", "o/r"], mode="bytes"),
    dict(name="release list", args=["release", "list", "-R", "o/r"], mode="bytes"),
    dict(name="release view", args=["release", "view", "v1.0.0", "-R", "o/r"], mode="bytes"),
    dict(name="repo view", args=["repo", "view", "-R", "o/r"], mode="bytes"),
    dict(name="--version", args=["--version"], mode="version"),
]


# ---- answers must be the same before anything is timed --------------------------------------------

def is_default(v):
    if v is None or v is False or v == "" or v == [] or v == {}:
        return True
    if isinstance(v, (int, float)) and not isinstance(v, bool) and v == 0:
        return True
    return False


def scalar_eq(x, y, lenient):
    if isinstance(x, bool) != isinstance(y, bool):
        return False
    if x == y:
        return True
    return lenient and x is None and is_default(y)


def json_diff(x, y, path, out, lenient, limit=6):
    if len(out) >= limit:
        return
    if isinstance(y, dict):
        if not isinstance(x, dict):
            out.append("%s: not an object" % (path or "$")); return
        for k, yv in y.items():
            pth = "%s.%s" % (path, k) if path else k
            if k not in x:
                if not (lenient and is_default(yv)):
                    out.append("%s: missing" % pth)
            else:
                json_diff(x[k], yv, pth, out, lenient, limit)
        for k in x:
            if k not in y:
                out.append("%s: unexpected key" % (("%s.%s" % (path, k)) if path else k))
    elif isinstance(y, list):
        if not isinstance(x, list):
            out.append("%s: not an array" % (path or "$")); return
        if len(x) != len(y):
            out.append("%s: %d items, not %d" % (path or "$", len(x), len(y))); return
        for i, (p, r) in enumerate(zip(x, y)):
            json_diff(p, r, "%s[%d]" % (path, i), out, lenient, limit)
    elif not scalar_eq(x, y, lenient):
        out.append("%s: %r, not %r" % (path or "$", x, y))


def json_values(data):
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


def differs(mode, o, g):
    """None if o matches g, else a short reason."""
    if mode == "version":
        if o.returncode != 0 or not o.stdout.strip():
            return "exit %d, %d bytes of version" % (o.returncode, len(o.stdout))
        return None
    if o.returncode != g.returncode:
        return "exit %d, not %d (stderr: %r)" % (o.returncode, g.returncode, o.stderr[:200])
    if o.stdout == g.stdout:
        return None
    if mode == "bytes":
        return "output differs (%d vs %d bytes)" % (len(o.stdout), len(g.stdout))
    x, y = json_values(o.stdout), json_values(g.stdout)
    if mode == "jq" and (x is None or y is None):
        return "output differs (%d vs %d bytes)" % (len(o.stdout), len(g.stdout))
    if x is None or y is None:
        return "output differs and is not JSON (%d vs %d bytes)" % (len(o.stdout), len(g.stdout))
    out = []
    json_diff(x, y, "", out, mode == "struct")
    return "; ".join(out[:6]) or None


def once(argv, e):
    r, w = os.pipe()
    proc = subprocess.Popen([MEASURE] + argv, env=e, pass_fds=(), stdin=subprocess.DEVNULL,
                            preexec_fn=lambda: os.dup2(w, 3), close_fds=False)
    os.close(w)
    x = os.read(r, 200)
    os.close(r)
    proc.wait()
    ns, cpu, kb, code = map(int, x.split())
    return ns / 1e6, cpu / 1e3, kb / 1024, code


def costs(argv, e):
    """What one call asks GitLab for: [REST requests, GraphQL requests], from the server's ASKED log."""
    f = os.environ.get("ASKED")
    if not f:
        return None
    open(f, "w").close()
    subprocess.run(argv, env=e, capture_output=True, stdin=subprocess.DEVNULL)
    ls = [l.split() for l in open(f) if len(l.split()) >= 4]
    gql = sum(l[1].split("?")[0].endswith("/api/graphql") for l in ls)
    return [len(ls) - gql, gql]


results = []


def row(name, runs, budget, modes=None):
    """Runs the programs in turn until the time is used up, and at least 6 times."""
    if a.only and a.only not in name:
        return
    modes = modes or {}
    outs = {k: subprocess.run(v, env=e, capture_output=True, stdin=subprocess.DEVNULL) for k, v, e in runs}
    g = outs["glab"]
    for k, o in outs.items():
        if k == "glab":
            continue
        bad = differs(modes.get(k, "bytes"), o, g)
        if bad:
            sys.exit("%s: %s differs from glab: %s\n  glab stdout %r ... %r\n  %s stdout %r ... %r\n  glab stderr %r\n  %s stderr %r" % (
                name, k, bad, g.stdout[:100], g.stdout[-60:], k, o.stdout[:100], o.stdout[-60:], g.stderr[:160], k, o.stderr[:160]))
    got = {k: [] for k, _, _ in runs}
    t = time.time()
    i = 0
    while i < 6 or (time.time() - t < budget and i < 400):
        for k, v, e in (runs if i % 2 else runs[::-1]):
            got[k].append(once(v, e))
        i += 1
    out = {}
    for k, v in got.items():
        xs = v[1:]
        out[k] = dict(ms=round(S.median(x[0] for x in xs), 2),
                      low=round(S.quantiles([x[0] for x in xs], n=4)[0], 2) if len(xs) > 1 else round(xs[0][0], 2),
                      high=round(S.quantiles([x[0] for x in xs], n=4)[2], 2) if len(xs) > 1 else round(xs[0][0], 2),
                      cpu=round(S.median(x[1] for x in xs), 2), mb=round(S.median(x[2] for x in xs), 1), runs=i - 1)
    for k, v, e in runs:
        out[k]["asks"] = costs(v, e)
    results.append((name, out))
    print("%-46s" % name + "".join("  %s %8.1f ms %7.1f cpu %5.1f MB" % (k, x["ms"], x["cpu"], x["mb"]) for k, x in out.items()), flush=True)


t0 = time.time()
COMMIT = os.environ.get("COMMIT") or "unknown"
for r in ROWS:
    args, mode = r["args"], r["mode"]
    runs = [("blab", [BLAB] + args, env)] + [(nm, [pg] + args, env) for nm, pg in MORE] + [("glab", [GLAB] + args, env)]
    modes = {"blab": mode, **{nm: mode for nm, _ in MORE}, "glab": mode}
    if r.get("curl"):
        runs.append(("curl", ["/bin/bash", "-o", "pipefail", "-c", r["curl"]], env))
        modes["curl"] = r.get("curl_mode", mode)
    if r.get("xh") and a.rivals and XH:
        runs.append(("xh", ["/bin/bash", "-o", "pipefail", "-c", r["xh"]], env))
        modes["xh"] = r.get("xh_mode", mode)
    row(r["name"], runs, a.seconds, modes)


def finish():
    try:
        cpu = next(l.split(":")[1].strip() for l in open("/proc/cpuinfo") if l.startswith("model name"))
    except (OSError, StopIteration):
        cpu = platform.processor() or "unknown"
    info = dict(commit=COMMIT, processor=cpu, processors=len(os.sched_getaffinity(0)), system=platform.release(),
                date=time.strftime("%Y-%m-%d"), second=two, glab="1.141.0", seconds=round(time.time() - t0))
    out_path = a.out
    if out_path:
        out_path = os.path.abspath(out_path)
    else:
        name = "%s-%s%s.json" % (info["date"], COMMIT, "-second" if two else "")
        out_path = os.path.join(HERE, "results", name)
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w") as f:
        json.dump(dict(info, rows=dict(results)), f, indent=1)
        f.write("\n")
    print(info)
    print("results: " + out_path)
    shutil.rmtree(d, ignore_errors=True)
    ratios = [x["glab"]["ms"] / x["blab"]["ms"] for _, x in results if "glab" in x and "blab" in x and x["blab"]["ms"] > 0]
    if ratios:
        print("glab takes %.2f times as long as blab, geometric mean of %d rows" % (S.geometric_mean(ratios), len(ratios)))


finish()

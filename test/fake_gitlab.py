"""A made-up GitLab (API v4 and GraphQL) for comparing `blab` with `glab` 1.141.0, and for measuring both.

Answers depend only on the request (path, query, token, headers), so two programs that ask the same
question get the same answer. Every value is invented here. Run as:

    python3 fake_gitlab.py --tls CERT          # TLS on 127.0.0.1:443 (tests; started by with_tls.sh)
    python3 fake_gitlab.py --port 8000         # plain HTTP on 127.0.0.1:8000, for poking by hand

The fake serves one fixed host, `gitlab.test` (override with FAKE_HOST). Its one sentinel project is
`o/r`, numeric id 42: `projects/o%2Fr` and `projects/42` are the same project. Any other `group%2Frepo`
gets a deterministic project of its own; `none/...` is 404. Subresources are looked up by the
project selector the client used (the project's path with a slash, percent-encoded).

Requests are logged to the file named by the environment variable ASKED, one line per request:

    METHOD PATH STATUS TOKEN

PATH is the request target including the query string, TOKEN is the token the client sent (or `-`).
A valid token starts with `glpat-madeup` (personal/private) or `gljt-madeup` (job token) and may carry
a suffix, which lets a caller tag each invocation and count what it asked for. Tokens are accepted in
PRIVATE-TOKEN, JOB-TOKEN, Authorization: Bearer, Authorization: token.

Sizes in the test server are small and deterministic. Sizes for the benchmark are driven by the
request, as bench/server.py sets KNOBS: list lengths by page/per_page, comment counts by iid // 1000
(an issue or merge request 250012 has 250 comments), diff sizes by iid // 1000 kilobytes, and so on.
"""
import base64
import functools
import gzip
import hashlib
import json
import os
import random
import re
import socketserver
import sys
import threading
from datetime import datetime, timedelta, timezone
from http.server import BaseHTTPRequestHandler
from urllib.parse import parse_qs, quote, unquote, urlencode, urlsplit

HOST = os.environ.get("FAKE_HOST", "gitlab.test")
WEB = "https://" + HOST
API = WEB + "/api/v4"
TOKEN_PREFIXES = ("glpat-madeup", "gljt-madeup")
USER_AGENT = "fake-gitlab"

# Module-level knobs; bench/server.py changes them for sized replies.
KNOBS = {
    "mr_total": 57,
    "issue_total": 45,
    "pipeline_total": 26,
    "release_total": 8,
    "any_iid": False,      # benchmark: single MR/issue lookups exist for any iid
    "comments": None,      # int, or None: iid // 1000 when iid >= 1000, else a small deterministic count
    "diff_kb": None,       # int, or None: iid // 1000 when iid >= 1000, else a small deterministic size
    "jobs": None,          # int, or None: a small deterministic count
}
# Set by bench/server.py: always gzip big replies and chunk large ones, as GitLab does.
WIRE_BENCH = False

WORDS = ["fix", "add", "tests", "the <b>", "a & b", "naïve", "日本", "😀", '"quoted"', "back\\slash",
         "tab\there", "line\nbreak", "\r\n", "\u2028", "\x7f", "", " ", "\x1b[31mred", "\u0085", "it's",
         "v1.2.3", "$(x)", "`code`", "# head", "null", "main", "cli", "docs", "ci"]
PLAIN_WORDS = ["fix", "add", "tests", "refactor", "document", "drop", "handle", "the", "a", "of", "in",
               "for", "with", "parser", "checkout", "pipeline", "release", "issue", "merge", "request",
               "label", "comment", "review", "branch", "commit", "error", "config", "token", "repo"]
USERS = [(101, "ada", "Ada Lovelace"), (102, "grace", "Grace Hopper"), (103, "linus", "Linus Torvalds"),
         (104, "x1", "X One"), (105, "dev-ops", "Ümit Öztürk")]
LABELS = ["bug", "documentation", "help wanted", "type::bug", "priority::high", "é accent", "good first issue", "backend"]
BRANCHES = ["fix", "feat", "docs", "ci", "refactor"]
SLUGS = ["parser", "cli", "api", "tests", "readme", "auth-flow"]
STAGES = ["build", "test", "lint", "deploy", "review"]
JOB_NAMES = ["build linux", "unit tests", "lint: rubocop", "deploy review", "integration", "docs check", "e2e browser"]
STATUSES = ["success", "failed", "running", "pending", "canceled", "skipped", "manual"]
BASE = datetime(2020, 1, 1, 8, 0, 0, tzinfo=timezone.utc)


def rng(*key):
    return random.Random(hashlib.sha256(repr(key).encode()).hexdigest())


def plain(r, n=2):
    """A few plain lowercase words: safe inside URLs, branches and paths."""
    return "-".join(r.choice(PLAIN_WORDS) for _ in range(n))


def text(r, n=4):
    return " ".join(r.choice(WORDS) for _ in range(r.randrange(1, n + 1)))


def when(r, lo=0, hi=1200):
    d = BASE + timedelta(seconds=r.randrange(lo, hi), milliseconds=r.randrange(1000))
    return d.strftime("%Y-%m-%dT%H:%M:%S.") + "%03dZ" % (d.microsecond // 1000)


def oid(r):
    return "%040x" % r.getrandbits(160)


def basic_user(r):
    uid, login, name = r.choice(USERS)
    return {"id": uid, "username": login, "name": name, "state": "active", "locked": False,
            "avatar_url": "%s/uploads/-/system/user/avatar/%d/avatar.png" % (WEB, uid),
            "web_url": "%s/%s" % (WEB, login)}


def full_user(uid=101, login="ada", name="Ada Lovelace"):
    r = rng("user", uid)
    u = {"id": uid, "username": login, "name": name, "state": "active", "locked": False,
         "avatar_url": "%s/uploads/-/system/user/avatar/%d/avatar.png" % (WEB, uid),
         "web_url": "%s/%s" % (WEB, login), "created_at": when(r, 0, 50),
         "bio": "Made-up user for tests.", "location": "The Internet", "public_email": "%s@example.test" % login,
         "skype": "", "linkedin": "", "twitter": "", "website_url": "", "organization": "o", "job_title": "Engineer",
         "pronouns": None, "bot": False, "work_information": None, "followers": 3, "following": 5, "local_time": None,
         "last_sign_in_at": when(r, 700, 730), "confirmed_at": when(r, 0, 50), "last_activity_on": "2022-05-06",
         "email": "%s@example.test" % login, "theme_id": 1, "color_scheme_id": 1, "projects_limit": 100000,
         "current_sign_in_at": when(r, 700, 730), "identities": [], "can_create_group": True,
         "can_create_project": True, "two_factor_enabled": False, "external": False, "private_profile": False,
         "commit_email": "%s@example.test" % login, "shared_runners_minutes_limit": None,
         "extra_shared_runners_minutes_limit": None, "is_followed": False}
    return u


def comments_n(kind, key, iid):
    k = KNOBS.get("comments")
    if k is not None:
        return k
    if iid >= 1000:
        return iid // 1000
    return 2 + rng("comments", kind, key, iid).randrange(3)


def diff_kb(key, iid):
    k = KNOBS.get("diff_kb")
    if k is not None:
        return k
    if iid >= 1000:
        return iid // 1000
    return 2 + rng("diffkb", key, iid).randrange(4)


def jobs_n(key, pipeline_id):
    k = KNOBS.get("jobs")
    if k is not None:
        return k
    return 4 + rng("jobs", key, pipeline_id).randrange(3)


def namespace_of(key):
    ns = key.rsplit("/", 1)[0] if "/" in key else "o"
    r = rng("ns", ns)
    return {"id": 7 if ns == "o" else 100 + r.randrange(900), "name": ns.rsplit("/", 1)[-1], "path": ns,
            "kind": "group", "full_path": ns, "parent_id": None, "avatar_url": None, "web_url": WEB + "/" + ns}


def resolve_project(raw):
    """URL-encoded path or numeric id -> canonical project path, or None for a made-up 404."""
    s = unquote(raw).strip("/")
    if s.isdigit():
        if s == "42":
            return "o/r"
        return "group/project-%s" % s
    if not s:
        return None
    if s.lower() == "o/r":
        return "o/r"
    parts = s.split("/")
    if len(parts) < 2 or any(p in ("", "none") for p in parts):
        return None
    return s


@functools.lru_cache(400)
def project(key):
    r = rng("project", key)
    ns, name = key.rsplit("/", 1) if "/" in key else ("o", key)
    is_r = key == "o/r"
    pid = 42 if is_r else 1000 + rng("pid", key).randrange(9000)
    desc = ("A made-up project for testing blab: %s" % text(rng("pdesc", key), 6)) if is_r else text(r, 8)
    owner = basic_user(r)
    full = key
    web = WEB + "/" + full
    return {
        "id": pid, "description": desc, "description_html": "<p>%s</p>" % desc, "name": name,
        "name_with_namespace": ns.replace("/", " / ") + " / " + name, "path": name, "path_with_namespace": full,
        "created_at": when(r, 0, 100), "default_branch": "main", "tag_list": ["gitlab-cli", "blood"],
        "topics": ["gitlab-cli", "blood", "cli"], "ssh_url_to_repo": "git@%s:%s.git" % (HOST, full),
        "http_url_to_repo": web + ".git", "web_url": web, "readme_url": web + "/-/blob/main/README.md",
        "avatar_url": None, "forks_count": r.randrange(1, 50), "star_count": r.randrange(1, 300),
        "last_activity_at": when(r, 900, 1150), "namespace": namespace_of(full),
        "_links": {"self": API + "/projects/" + quote(full, safe=""), "issues": API + "/projects/" + quote(full, safe="") + "/issues",
                   "merge_requests": API + "/projects/" + quote(full, safe="") + "/merge_requests",
                   "repo_branches": API + "/projects/" + quote(full, safe="") + "/repository/branches",
                   "labels": API + "/projects/" + quote(full, safe="") + "/labels",
                   "events": API + "/projects/" + quote(full, safe="") + "/events",
                   "members": API + "/projects/" + quote(full, safe="") + "/members"},
        "empty_repo": False, "archived": False, "visibility": "public", "resolve_outdated_diff_discussions": False,
        "container_expiration_policy": {"cadence": "1d", "enabled": False, "keep_n": 10, "older_than": "90d", "name_regex": ".*", "name_regex_keep": None, "next_run_at": when(r, 10, 30)},
        "issues_enabled": True, "merge_requests_enabled": True, "wiki_enabled": True, "jobs_enabled": True,
        "snippets_enabled": True, "container_registry_enabled": False, "service_desk_enabled": False,
        "service_desk_address": None, "can_create_merge_request_in": True, "issues_access_level": "enabled",
        "repository_access_level": "enabled", "merge_requests_access_level": "enabled", "forking_access_level": "enabled",
        "wiki_access_level": "enabled", "builds_access_level": "enabled", "snippets_access_level": "enabled",
        "pages_access_level": "enabled", "operations_access_level": "enabled", "analytics_access_level": "enabled",
        "container_registry_access_level": "disabled", "security_and_compliance_access_level": "disabled",
        "releases_access_level": "enabled", "environments_access_level": "enabled", "feature_flags_access_level": "enabled",
        "infrastructure_access_level": "enabled", "monitor_access_level": "enabled", "model_registry_access_level": "enabled",
        "open_issues_count": KNOBS["issue_total"] if is_r else 3, "owner": owner, "creator_id": owner["id"],
        "approvals_before_merge": 1, "permissions": {"project_access": None, "group_access": None},
        "statistics": {"commit_count": 180 + r.randrange(900), "storage_size": 2000000 + r.randrange(10 ** 7),
                       "repository_size": 1500000 + r.randrange(10 ** 7), "wiki_size": 0, "lfs_objects_size": 0,
                       "job_artifacts_size": 123456, "packages_size": 0, "snippets_size": 0, "uploads_size": 4096,
                       "container_registry_size": 0},
        "import_status": "none", "import_error": None, "ci_default_git_depth": 20,
        "ci_forward_deployment_enabled": True, "ci_separated_caches": True, "keep_latest_artifact": True,
        "only_allow_merge_if_pipeline_succeeds": False, "only_allow_merge_if_all_discussions_are_resolved": False,
        "only_allow_merge_if_all_status_checks_passed": False, "remove_source_branch_after_merge": True,
        "request_access_enabled": False, "merge_method": "merge", "squash_option": "default_off",
        "autoclose_referenced_issues": True, "suggestion_commit_message": None, "lfs_enabled": True,
        "printing_merge_request_link_enabled": True, "shared_runners_enabled": True, "group_runners_enabled": True,
        "build_timeout": 3600, "auto_cancel_pending_pipelines": "enabled", "auto_devops_enabled": False,
        "auto_devops_deploy_strategy": "continuous", "ci_config_path": "", "public_jobs": True,
        "repository_storage": "default", "mirror": False, "mirror_user_id": 0, "mirror_trigger_builds": False,
        "only_mirror_protected_branches": False, "mirror_overwrites_diverged_branches": False,
        "packages_enabled": True, "requirements_enabled": False, "compliance_frameworks": [],
        "security_and_compliance_enabled": False, "license": {"key": "mit", "name": "MIT License", "nickname": None,
            "html_url": "https://opensource.org/licenses/MIT", "source_url": "https://opensource.org/licenses/MIT"},
        "license_url": web + "/-/blob/main/LICENSE", "shared_with_groups": [], "forks_count": r.randrange(1, 50),
    }


def readme_file(key, ref):
    content = ("# %s\n\nA made-up project served by fake_gitlab.py, for testing blab with glab.\n\n"
               "## Install\n\n    go install example.test/%s@latest\n\n"
               "It has *markdown*, `code`, and unicode: naïve café 日本 😀.\n" % (key, key)).encode()
    rb = rng("readme", key, ref)
    return {"file_name": "README.md", "file_path": "README.md", "size": len(content), "encoding": "base64",
            "content": base64.b64encode(content).decode(), "content_sha256": hashlib.sha256(content).hexdigest(),
            "ref": ref or "main", "blob_id": oid(rb), "commit_id": oid(rb), "last_commit_id": oid(rb),
            "execute_filemode": False}


# ---- merge requests ------------------------------------------------------------------------------

def mr_state(iid):
    if iid % 5:
        return "opened"
    return "merged" if iid % 10 == 0 else "closed"


def mr_has_conflicts(iid):
    return iid % 11 == 0 and mr_state(iid) == "opened"


def mr_draft(iid):
    return iid % 7 == 0 and mr_state(iid) == "opened"


def mr_title(r, iid):
    t = "%s %s %s" % (r.choice(["Add", "Fix", "Refactor", "Document", "Drop", "Handle", "Speed up"]),
                      r.choice(PLAIN_WORDS), r.choice(PLAIN_WORDS))
    if iid % 7 == 0 and mr_state(iid) == "opened":
        t = "Draft: " + t
    return t


def label_list(r):
    return [r.choice(LABELS) for _ in range(r.randrange(0, 3))]


def milestone_obj(r, key, mid=5):
    return {"id": mid, "iid": mid, "project_id": project(key)["id"], "title": "v%d.%d" % (mid // 10, mid % 10),
            "description": text(r, 5), "state": "active", "created_at": when(r, 0, 200), "updated_at": when(r, 200, 400),
            "due_date": "2022-12-31", "start_date": "2022-01-01", "expired": False, "web_url": WEB + "/" + key + "/-/milestones/%d" % mid}


def time_stats(r, iid):
    if iid % 3 == 0:
        return {"human_time_estimate": "2h", "human_total_time_spent": "1h 30m", "time_estimate": 7200, "total_time_spent": 5400}
    return {"human_time_estimate": "", "human_total_time_spent": "", "time_estimate": 0, "total_time_spent": 0}


def pipeline_info(key, seq, total=None):
    """A pipeline as list endpoints show it. seq counts 0, 1, ... from the oldest."""
    r = rng("pipeline", key, seq)
    pid = project(key)["id"]
    p = 50000 + seq
    status = STATUSES[(seq + len(key)) % len(STATUSES)] if seq % 4 else "success"
    if seq == 0:
        status = "success"
    ref = r.choice(["main", "main", "main", "feature/parser", "fix/12-null", "v1.0.0"])
    created = when(rng("pipe-date", key, seq), 600, 1100)
    updated = when(rng("pipe-date2", key, seq), 600, 1100)
    return {"id": p, "iid": seq + 1, "project_id": pid, "sha": oid(r), "ref": ref, "status": status,
            "source": r.choice(["push", "push", "merge_request_event", "schedule", "web", "api"]),
            "created_at": created, "updated_at": updated, "web_url": WEB + "/" + key + "/-/pipelines/%d" % p,
            "name": None}


def pipeline_full(key, seq):
    r = rng("pipeline-full", key, seq)
    x = dict(pipeline_info(key, seq))
    st = x["status"]
    started = when(r, 600, 1100)
    x.update({"before_sha": "0" * 40, "tag": False, "yaml_errors": None, "user": basic_user(r),
              "started_at": started if st not in ("pending", "created", "skipped", "manual") else None,
              "finished_at": when(r, 600, 1100) if st in ("success", "failed", "canceled", "skipped") else None,
              "duration": r.randrange(30, 3000) if st in ("success", "failed") else None,
              "queued_duration": r.randrange(1, 90), "coverage": r.choice([None, "87.5", "100.0"]),
              "detailed_status": {"icon": "status_success" if st == "success" else "status_failed",
                                  "text": st, "label": st, "group": st, "tooltip": st, "has_details": False,
                                  "details_path": "/" + key + "/-/pipelines/%d" % x["id"], "illustration": None, "favicon": ""}})
    return x


def mr_basic(key, iid):
    r = rng("mr", key, iid)
    p = project(key)
    state = mr_state(iid)
    draft = mr_draft(iid)
    auth = basic_user(r)
    assignees = [basic_user(r) for _ in range(r.randrange(0, 3))]
    reviewers = [basic_user(r) for _ in range(r.randrange(0, 3))]
    labels = label_list(r)
    src = "%s/%d-%s" % (r.choice(BRANCHES), iid, r.choice(SLUGS))
    created = when(r, 100 + (iid * 7) % 1000, 105 + (iid * 7) % 1000)
    updated = when(r, 1100, 1190)
    merged_at = when(r, 500, 700) if state == "merged" else None
    closed_at = when(r, 400, 600) if state in ("closed", "merged") else None
    mby = basic_user(r) if state == "merged" else None
    cby = basic_user(r) if state in ("closed", "merged") else None
    sha = oid(rng("sha", key, iid))
    conflict = mr_has_conflicts(iid)
    if state != "opened":
        dms = "not_open"
    elif draft:
        dms = "draft_status"
    elif conflict:
        dms = "conflict"
    elif iid % 13 == 0:
        dms = "checking"
    else:
        dms = "mergeable"
    pipe = pipeline_info(key, 20 + iid, None)
    pipe["ref"] = src
    pipe["sha"] = sha
    pipe["web_url"] = WEB + "/" + key + "/-/pipelines/%d" % (70000 + iid)
    pipe["id"] = 70000 + iid
    desc = "Closes #%d\n\n## Summary\n\n%s\n\n- %s\n- %s\n" % (1 + iid % 20, text(rng("desc", key, iid), 10), text(r, 5), text(r, 5))
    mr = {
        "id": 200000 + iid * 7 + (0 if key == "o/r" else 3), "iid": iid, "project_id": p["id"],
        "target_branch": "main", "source_branch": src, "title": mr_title(rng("title", key, iid), iid),
        "state": state, "created_at": created, "updated_at": updated, "upvotes": r.randrange(0, 5), "downvotes": r.randrange(0, 2),
        "author": auth, "assignee": assignees[0] if assignees else None, "assignees": assignees, "reviewers": reviewers,
        "source_project_id": p["id"], "target_project_id": p["id"], "labels": labels, "label_details": None,
        "description": desc, "draft": draft,
        "milestone": milestone_obj(r, key) if iid % 3 == 0 else None,
        "merge_when_pipeline_succeeds": False, "detailed_merge_status": dms,
        "merged_by": mby, "merge_user": mby, "merged_at": merged_at, "merge_after": None, "prepared_at": created,
        "closed_by": cby, "closed_at": closed_at, "sha": sha,
        "merge_commit_sha": oid(r) if state == "merged" else "", "squash_commit_sha": "",
        "user_notes_count": comments_n("mr", key, iid), "should_remove_source_branch": False,
        "force_remove_source_branch": True, "allow_collaboration": False, "allow_maintainer_to_push": False,
        "web_url": WEB + "/" + key + "/-/merge_requests/%d" % iid,
        "references": {"short": "!%d" % iid, "relative": "!%d" % iid, "full": "%s!%d" % (key, iid)},
        "discussion_locked": False, "time_stats": time_stats(r, iid), "squash": False, "squash_on_merge": True,
        "task_completion_status": {"count": 2, "completed_count": iid % 3}, "has_conflicts": conflict,
        "blocking_discussions_resolved": True, "imported": False, "imported_from": "",
    }
    return mr


def mr_full(key, iid):
    mr = dict(mr_basic(key, iid))
    r = rng("mrf", key, iid)
    p = project(key)
    sha = mr["sha"]
    base = oid(rng("base", key, iid))
    start = oid(rng("start", key, iid))
    nfiles = 2 + iid % 3
    pipe = pipeline_info(key, 20 + iid)
    pipe["id"] = 70000 + iid
    pipe["ref"] = mr["source_branch"]
    pipe["sha"] = sha
    pipe["web_url"] = WEB + "/" + key + "/-/pipelines/%d" % pipe["id"]
    head = dict(pipe)
    head.update({"before_sha": "0" * 40, "tag": False, "yaml_errors": None, "user": basic_user(r),
                 "started_at": when(r, 600, 900), "finished_at": when(r, 900, 950), "duration": r.randrange(30, 500),
                 "queued_duration": r.randrange(1, 60), "coverage": "87.5"})
    mr.update({
        "merge_status": "cannot_be_merged" if mr["has_conflicts"] else "can_be_merged", "merge_error": None,
        "subscribed": False, "changes_count": str(nfiles), "user": {"can_merge": iid % 2 == 0 or mr["state"] == "opened"},
        "latest_build_started_at": when(r, 600, 900), "latest_build_finished_at": when(r, 900, 950),
        "lock_version": None, "first_deployed_to_production_at": None, "pipeline": pipe, "head_pipeline": head,
        "diff_refs": {"base_sha": base, "head_sha": sha, "start_sha": start}, "rebase_in_progress": False,
        "diverged_commits_count": 0, "first_contribution": False, "work_in_progress": mr["draft"],
    })
    return mr


def make_diffs(key, iid, kb):
    """Unified diff entries for a merge request: modified, added and renamed files, about kb kilobytes."""
    r = rng("diff", key, iid)
    target = max(1, int(kb)) * 1024
    entries = []
    nfiles = 3
    per = max(60, target // nfiles)
    for idx in range(nfiles):
        path = "src/%s/%s_%d.go" % (r.choice(["api", "cmd", "pkg", "ui"]), plain(r, 2), idx)
        new_file = idx == 1 and iid % 2 == 0
        renamed = idx == 2 and iid % 3 == 0
        old_path = "src/%s/old_%s_%d.go" % (r.choice(["api", "cmd", "pkg"]), plain(r, 1), idx) if renamed else path
        chunk = []
        size = 0
        line_no = 1
        while size < per:
            old_n = 0 if new_file else 6 + r.randrange(4)
            new_n = 7 + r.randrange(4)
            head = "@@ -%d,%d +%d,%d @@\n" % ((0 if new_file else line_no), old_n, line_no, new_n)
            body = []
            if not new_file:
                for _ in range(3):
                    body.append(" \t%s\n" % plain(r, 4))
                body.append("-%s\n" % plain(r, 5))
                body.append("+%s %s\n" % (plain(r, 4), "日本語" if idx == 2 else "'quoted'"))
                body.append("+%s\n" % plain(r, 6))
                for _ in range(2):
                    body.append(" \t%s\n" % plain(r, 3))
            else:
                for _ in range(5):
                    body.append("+%s\n" % plain(r, 5))
            piece = head + "".join(body)
            chunk.append(piece)
            size += len(piece)
            line_no += 8
        entries.append({"old_path": old_path, "new_path": path, "a_mode": "0" if new_file else "100644",
                        "b_mode": "100644", "new_file": new_file, "renamed_file": renamed,
                        "deleted_file": False, "generated_file": False, "diff": "".join(chunk),
                        "too_large": False, "collapsed": False})
    return entries


def _diff_header(e):
    out = "diff --git a/%s b/%s\n" % (e["old_path"], e["new_path"])
    if e["new_file"]:
        out += "new file mode %s\n" % e["b_mode"]
    elif e["deleted_file"]:
        out += "deleted file mode %s\n" % e["a_mode"]
    elif e["renamed_file"]:
        out += "rename from %s\nrename to %s\n" % (e["old_path"], e["new_path"])
    out += "--- a/%s\n+++ b/%s\n" % (e["old_path"], e["new_path"])
    return out


def raw_diff(key, iid, kb=None):
    if kb is None:
        kb = diff_kb(key, iid)
    out = []
    for e in make_diffs(key, iid, kb):
        if e["new_file"]:
            head = "diff --git a/%s b/%s\nnew file mode 100644\n--- /dev/null\n+++ b/%s\n" % (e["new_path"], e["new_path"], e["new_path"])
        elif e["renamed_file"]:
            head = "diff --git a/%s b/%s\nrename from %s\nrename to %s\n--- a/%s\n+++ b/%s\n" % (e["old_path"], e["new_path"], e["old_path"], e["new_path"], e["old_path"], e["new_path"])
        else:
            head = "diff --git a/%s b/%s\nindex 1111111..2222222 100644\n--- a/%s\n+++ b/%s\n" % (e["old_path"], e["new_path"], e["old_path"], e["new_path"])
        out.append(head + e["diff"])
    return "".join(out)


def mr_versions(key, iid):
    mr = mr_full(key, iid)
    r = rng("ver", key, iid)
    return [{"id": 300000 + iid, "head_commit_sha": mr["sha"], "base_commit_sha": mr["diff_refs"]["base_sha"],
             "start_commit_sha": mr["diff_refs"]["start_sha"], "created_at": mr["created_at"],
             "merge_request_id": mr["id"], "state": "collected", "real_size": str(len(str(2 + iid % 3))) if False else "3"}]


def note_obj(kind, key, iid, idx, r, noteable_id=None):
    created = when(rng("note-date", kind, key, iid, idx), 200 + idx * 3, 202 + idx * 3)
    uid, login, name = r.choice(USERS)
    system = idx == 2 and comments_n(kind, key, iid) >= 4
    if system:
        body = "changed the description"
    else:
        body = ("Comment %d on this %s: %s" % (idx + 1, kind, text(rng("note", kind, key, iid, idx), 8)))
    return {"id": 700000 + iid * 100 + idx, "body": body, "attachment": None, "author": basic_user(r),
            "created_at": created, "updated_at": created, "system": system, "noteable_id": noteable_id or (400000 if kind == "issue" else 200000),
            "noteable_type": "Issue" if kind == "issue" else "MergeRequest", "project_id": project(key)["id"],
            "noteable_iid": iid, "resolvable": kind == "mr", "resolved": False, "resolved_by": None,
            "confidential": False, "internal": False, "commands_changes": {}}


def issue_notes(key, iid):
    n = comments_n("issue", key, iid)
    r = rng("issue-notes", key, iid)
    return [note_obj("issue", key, iid, i, r, 400000 + iid * 3) for i in range(n)]


def mr_discussions(key, iid):
    n = comments_n("mr", key, iid)
    r = rng("discussions", key, iid)
    out = []
    for i in range(n):
        note = note_obj("mr", key, iid, i, r, 200000 + iid * 7)
        out.append({"id": hashlib.sha1(("%s/%d/%d" % (key, iid, i)).encode()).hexdigest(), "individual_note": True, "notes": [note]})
    return out


def mr_notes(key, iid):
    return [d["notes"][0] for d in mr_discussions(key, iid)]


# ---- issues --------------------------------------------------------------------------------------

def issue_state(iid):
    return "opened" if iid % 5 else "closed"


def issue_obj(key, iid):
    r = rng("issue", key, iid)
    p = project(key)
    state = issue_state(iid)
    auth = basic_user(r)
    assignees = [basic_user(r) for _ in range(r.randrange(0, 3))]
    created = when(rng("issue-created", key, iid), 100 + (iid * 11) % 900, 104 + (iid * 11) % 900)
    closed = when(r, 900, 1100) if state == "closed" else None
    web = WEB + "/" + key + "/-/issues/%d" % iid
    return {
        "id": 400000 + iid * 3, "iid": iid, "project_id": p["id"], "title": "Issue %d: %s" % (iid, text(rng("ititle", key, iid), 4)),
        "state": state, "created_at": created, "updated_at": when(r, 1100, 1190), "closed_at": closed,
        "closed_by": basic_user(r) if state == "closed" else None, "labels": label_list(r), "label_details": None,
        "milestone": milestone_obj(r, key) if iid % 4 == 0 else None, "assignees": assignees,
        "assignee": assignees[0] if assignees else None, "author": auth, "type": "ISSUE", "issue_type": "issue",
        "description": "## What\n\n%s\n\n## Expected\n\n%s\n" % (text(rng("idesc", key, iid), 12), text(r, 6)),
        "upvotes": r.randrange(0, 4), "downvotes": r.randrange(0, 2), "user_notes_count": comments_n("issue", key, iid),
        "due_date": "2022-12-15" if iid % 5 == 0 else None, "confidential": iid % 8 == 0, "weight": 0 if iid % 3 else 2,
        "discussion_locked": False, "subscribed": False, "web_url": web,
        "references": {"short": "#%d" % iid, "relative": "#%d" % iid, "full": "%s#%d" % (key, iid)},
        "time_stats": time_stats(r, iid), "task_completion_status": {"count": 3, "completed_count": iid % 4},
        "moved_to_id": None, "lock_version": None, "health_status": None, "external_id": "",
        "_links": {"self": API + "/projects/" + quote(key, safe="") + "/issues/%d" % iid,
                   "notes": API + "/projects/" + quote(key, safe="") + "/issues/%d/notes" % iid,
                   "award_emoji": API + "/projects/" + quote(key, safe="") + "/issues/%d/award_emoji" % iid,
                   "project": API + "/projects/" + quote(key, safe="")},
        "issue_link_id": 0, "merge_requests_count": 0, "epic_issue_id": 0, "epic": None, "iteration": None,
        "service_desk_reply_to": None,
    }


# ---- pipelines, jobs, releases, graphql ----------------------------------------------------------

def job_obj(key, pipeline_id, k):
    r = rng("job", key, pipeline_id, k)
    p = project(key)
    seq = max(0, pipeline_id - 50000)
    pipe = pipeline_info(key, seq)
    status = STATUSES[(k + seq) % len(STATUSES)] if k else ("failed" if (seq % 5 == 1) else "success")
    started = when(r, 650, 950)
    jid = pipeline_id * 10 + k + 1
    return {"id": jid, "status": status, "stage": STAGES[k % len(STAGES)], "name": JOB_NAMES[k % len(JOB_NAMES)] + (" %d" % k if k >= len(JOB_NAMES) else ""),
            "ref": pipe["ref"], "tag": False, "coverage": None, "allow_failure": k == 2,
            "created_at": when(r, 600, 650), "started_at": started,
            "finished_at": when(r, 950, 1000) if status in ("success", "failed", "canceled", "skipped") else None,
            "duration": r.randrange(5, 900) if status in ("success", "failed") else None, "queued_duration": r.randrange(1, 30),
            "user": basic_user(r), "web_url": WEB + "/" + key + "/-/jobs/%d" % jid,
            "commit": {"id": pipe["sha"], "short_id": pipe["sha"][:8], "created_at": pipe["created_at"],
                       "parent_ids": [], "title": "Commit %s" % plain(r, 3), "message": text(r, 6) + "\n",
                       "author_name": r.choice(USERS)[2], "author_email": "dev@example.test",
                       "authored_date": pipe["created_at"], "committer_name": r.choice(USERS)[2],
                       "committer_email": "dev@example.test", "committed_date": pipe["created_at"],
                       "web_url": WEB + "/" + key + "/-/commit/" + pipe["sha"]},
            "pipeline": pipe, "project": {"id": p["id"], "name": p["name"], "path_with_namespace": key, "web_url": p["web_url"]},
            "artifacts_file": {"filename": "artifacts.zip", "size": 2048 + r.randrange(4000)} if k % 2 == 0 else None,
            "runner": {"id": 9, "description": "fake runner", "active": True, "runner_type": "project_type", "is_shared": False, "tags": ["docker"]} if status != "pending" else None}


def job_trace(key, pipeline_id, k):
    r = rng("trace", key, pipeline_id, k)
    lines = ["\x1b[0KRunning with gitlab-runner 16.0.0 (fake)\x1b[0;m\n", "$ make test\n"]
    for i in range(6):
        lines.append("2026-01-02T03:04:%02dZ %s\n" % (i, plain(r, 5)))
    lines.append("\x1b[32;1mJob succeeded\x1b[0;m\n")
    return "".join(lines)


def release_obj(key, i):
    r = rng("release", key, i)
    p = project(key)
    tag = "v1.%d.0" % i
    auth = basic_user(r)
    sha = oid(r)
    return {
        "name": "Release %s" % tag, "tag_name": tag,
        "description": "Release %s of %s: bug fixes and improvements." % (tag, key),
        "created_at": when(r, 300 + i * 20, 304 + i * 20), "released_at": when(r, 300 + i * 20, 304 + i * 20),
        "upcoming_release": False, "commit": {"id": sha, "short_id": sha[:8], "created_at": when(r, 290, 300),
            "parent_ids": [oid(r)], "title": "Prepare %s" % tag, "message": "Prepare %s\n" % tag,
            "author_name": auth["name"], "author_email": "ada@example.test", "authored_date": when(r, 290, 300),
            "committer_name": auth["name"], "committer_email": "ada@example.test", "committed_date": when(r, 290, 300),
            "web_url": WEB + "/" + key + "/-/commit/" + sha},
        "milestones": [], "assets": {"count": 2,
            "sources": [{"format": "zip", "url": WEB + "/" + key + "/-/archive/%s/%s-%s.zip" % (tag, p["name"], tag)},
                        {"format": "tar.gz", "url": WEB + "/" + key + "/-/archive/%s/%s-%s.tar.gz" % (tag, p["name"], tag)}],
            "links": [{"id": 1000 + i, "name": "binary-linux-amd64", "url": "https://example.test/dl/%s/%s" % (key, tag),
                       "direct_asset_url": "https://example.test/dl/%s/%s/binary" % (key, tag), "external": True, "link_type": "package"},
                      {"id": 2000 + i, "name": "cheat-sheet.pdf", "url": "https://example.test/docs/%s.pdf" % tag,
                       "direct_asset_url": "https://example.test/docs/%s.pdf" % tag, "external": True, "link_type": "other"}]},
        "evidences": [], "_links": {"self": WEB + "/" + key + "/-/releases/" + tag,
            "edit_url": WEB + "/" + key + "/-/releases/" + tag + "/edit",
            "closed_issues_url": WEB + "/" + key + "/-/issues?release_tag=" + tag + "&scope=all&state=closed",
            "opened_issues_url": WEB + "/" + key + "/-/issues?release_tag=" + tag + "&scope=all&state=opened",
            "merge_requests_url": WEB + "/" + key + "/-/merge_requests?release_tag=" + tag + "&scope=all&state=merged"},
        "author": auth,
    }


def graphql_answer(body):
    q = str(body.get("query") or "")
    v = body.get("variables") or {}
    if isinstance(v, dict) is False:
        v = {}
    if "currentUser" in q and "project" not in q:
        return {"data": {"currentUser": {"id": "gid://gitlab/User/101", "username": "ada", "name": "Ada Lovelace",
                                         "webUrl": WEB + "/ada", "publicEmail": "ada@example.test", "bot": False}}}
    try:
        n = int(v.get("n", v.get("first", 20)))
    except (TypeError, ValueError):
        n = 20
    n = max(1, min(n, 100))
    r = rng("graphql", q[:80], n)
    nodes = [{"id": "gid://gitlab/MergeRequest/%d" % (200000 + i), "iid": str(i), "title": "MR %d %s" % (i, plain(r, 3)),
              "state": "opened", "createdAt": when(r, 100, 900), "webUrl": WEB + "/o/r/-/merge_requests/%d" % i,
              "author": {"username": r.choice(USERS)[1], "name": r.choice(USERS)[2]}} for i in range(1, n + 1)]
    return {"data": {"project": {"id": "gid://gitlab/Project/42", "fullPath": "o/r", "name": "r",
                                 "description": text(rng("gqdesc"), 8), "webUrl": WEB + "/o/r",
                                 "mergeRequests": {"nodes": nodes, "pageInfo": {"hasNextPage": False, "endCursor": None}}}}}


# ---- HTTP ----------------------------------------------------------------------------------------

ASKED_FD = None


def asked_fd():
    global ASKED_FD
    if ASKED_FD is None and os.environ.get("ASKED"):
        ASKED_FD = os.open(os.environ["ASKED"], os.O_CREAT | os.O_WRONLY | os.O_APPEND, 0o644)
    return ASKED_FD


def token_from(headers):
    for h in ("PRIVATE-TOKEN", "JOB-TOKEN"):
        v = headers.get(h)
        if v:
            return v.strip()
    a = headers.get("Authorization") or ""
    parts = a.split(None, 1)
    if len(parts) == 2 and parts[0].lower() in ("bearer", "token"):
        return parts[1].strip()
    return ""


def token_ok(t):
    return any(t.startswith(p) for p in TOKEN_PREFIXES)


def intq(q, name, default):
    try:
        v = int(q.get(name, default))
        return v if v > 0 else default
    except (TypeError, ValueError):
        return default


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    timeout = 8

    def log_message(self, *a):
        pass

    def do_GET(self):
        self.handle_any("GET")

    def do_POST(self):
        self.handle_any("POST")

    def do_PUT(self):
        self.handle_any("PUT")

    def do_PATCH(self):
        self.handle_any("PATCH")

    def do_DELETE(self):
        self.handle_any("DELETE")

    def do_HEAD(self):
        self.handle_any("HEAD")

    # --- wire ---
    def send(self, status, body, kind="application/json; charset=utf-8", headers=(), ask=True):
        if isinstance(body, (dict, list)):
            body = self.dump(body, None)
        elif isinstance(body, str):
            body = body.encode()
        if ask and asked_fd():
            tok = getattr(self, "token", "") or "-"
            if isinstance(tok, str):
                tok = tok.replace(" ", "_")
            try:
                os.write(asked_fd(), ("%s %s %d %s\n" % (self.command, self.path, status, tok)).encode("utf-8", "replace"))
            except OSError:
                pass
        r = rng("wire", self.path, self.headers.get("Accept-Encoding"), len(body))
        if WIRE_BENCH:
            do_gzip = "gzip" in self.headers.get("Accept-Encoding", "") and len(body) > 200 and bool(body) and not any(h[0] == "Content-Encoding" for h in headers)
            do_chunk = len(body) > 30000
        else:
            do_gzip = "gzip" in self.headers.get("Accept-Encoding", "") and r.random() < .5 and bool(body) and not any(h[0] == "Content-Encoding" for h in headers)
            do_chunk = r.random() < .5
        try:
            self.send_response(status)
            if kind:
                self.send_header("Content-Type", kind)
            for k, x in headers:
                self.send_header(k, x)
            if do_gzip:
                body = gzip.compress(body, 6 if WIRE_BENCH else 1)
                self.send_header("Content-Encoding", "gzip")
            if status == 204 or self.command == "HEAD":
                self.send_header("Content-Length", "0" if not body else str(len(body)))
                self.end_headers()
                return
            if do_chunk:
                self.send_header("Transfer-Encoding", "chunked")
                self.end_headers()
                i = 0
                while i < len(body):
                    n = 16384 if WIRE_BENCH else r.choice([1, 7, 4096, 70000])
                    c = body[i:i + n]
                    self.wfile.write(b"%x\r\n%s\r\n" % (len(c), c))
                    i += n
                self.wfile.write(b"0\r\n\r\n")
            else:
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
        except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError, TimeoutError, OSError):
            self.close_connection = True

    def dump(self, x, r):
        if r is None:
            r = rng("dump", json.dumps(x, sort_keys=True, ensure_ascii=False, default=str))
        return json.dumps(x, ensure_ascii=r.random() < .5, separators=r.choice([(",", ":"), (", ", ": ")])).encode("utf-8", "surrogatepass")

    @staticmethod
    def paged_link(base, q, page, more):
        params = {k: v for k, v in q.items() if k != "page"}
        params["page"] = str(page)
        return "<%s?%s>; rel=\"next\"" % (base, urlencode(params))

    @staticmethod
    def cap_last(items, q, per):
        """`last=K` (not a GitLab parameter) cuts a list to K pages, for the benchmark's pagination row."""
        try:
            return items[:per * int(q["last"])]
        except (KeyError, TypeError, ValueError):
            return items

    def page_headers(self, base, q, page, per, total):
        last = max(1, -(-total // per))
        h = [("X-Page", str(page)), ("X-Per-Page", str(per)), ("X-Total", str(total)), ("X-Total-Pages", str(last)),
             ("X-Prev-Page", str(page - 1) if page > 1 else ""), ("X-Next-Page", str(page + 1) if page < last else "")]
        if page < last:
            h.append(("Link", self.paged_link(base, q, page + 1, True)))
        return h

    # --- routing ---
    def handle_any(self, method):
        n = int(self.headers.get("Content-Length") or 0)
        raw = self.rfile.read(n) if n > 0 else b""
        u = urlsplit(self.path)
        p = u.path
        q = {k: v[-1] for k, v in parse_qs(u.query, keep_blank_values=True).items()}
        self.token = token_from(self.headers)
        if p == "/api/graphql" or p.rstrip("/") == "/api/graphql":
            if method != "POST":
                return self.send(405, {"message": "405 Method Not Allowed"}, ask=False)
            if not token_ok(self.token):
                return self.send(401, {"message": "401 Unauthorized"})
            try:
                body = json.loads(raw.decode("utf-8") or "{}")
            except ValueError:
                return self.send(400, {"errors": [{"message": "Invalid JSON"}]})
            return self.send(200, graphql_answer(body))
        if not p.startswith("/api/v4/"):
            return self.send(404, {"message": "404 Not Found"})
        if not token_ok(self.token):
            return self.send(401, {"message": "401 Unauthorized"})
        rest = p[len("/api/v4/"):].rstrip("/")
        segs = rest.split("/")
        if rest == "user" and method == "GET":
            return self.send(200, full_user())
        if rest == "version" and method == "GET":
            return self.send(200, {"version": "16.11.0", "revision": "fake"})
        if rest == "metadata" and method == "GET":
            return self.send(200, {"version": "16.11.0", "enterprise": False, "revision": "fake"})
        if rest == "usage_data/track_event":
            return self.send(200, {"message": "ok"})
        if segs[0] == "users" and method == "GET":
            want = q.get("username")
            us = [full_user(uid, login, name) for uid, login, name in USERS if not want or login == want]
            return self.send(200, us)
        if segs[0] != "projects":
            return self.send(404, {"message": "404 Not Found"})
        if len(segs) < 2:
            return self.send(404, {"message": "404 Not Found"})
        key = resolve_project(segs[1])
        if key is None:
            return self.send(404, {"message": "404 Project Not Found"})
        tail = segs[2:]
        try:
            return self.route_project(method, key, tail, q, raw)
        except KeyError:
            return self.send(404, {"message": "404 Not Found"})

    def route_project(self, method, key, tail, q, raw):
        pid = project(key)["id"]
        if not tail:
            if method == "GET":
                return self.send(200, project(key))
            return self.send(405, {"message": "405 Method Not Allowed"})
        head = tail[0]
        if head == "merge_requests":
            return self.route_mrs(method, key, tail[1:], q, raw)
        if head == "issues":
            return self.route_issues(method, key, tail[1:], q, raw)
        if head == "pipelines":
            return self.route_pipelines(method, key, tail[1:], q)
        if head == "jobs":
            return self.route_jobs(method, key, tail[1:], q)
        if head == "releases":
            return self.route_releases(method, key, tail[1:], q)
        if head == "repository":
            return self.route_repository(method, key, tail[1:], q)
        return self.send(404, {"message": "404 Not Found"})

    def route_mrs(self, method, key, tail, q, raw):
        base = API + "/projects/" + quote(key, safe="") + "/merge_requests"
        total = KNOBS["mr_total"]
        if not tail:
            if method != "GET":
                return self.send(405, {"message": "405 Method Not Allowed"})
            state = q.get("state", "all")
            per, page = intq(q, "per_page", 20), intq(q, "page", 1)
            iids = [i for i in range(total, 0, -1) if state in ("all", "") or mr_state(i) == state]
            iids = self.cap_last(iids, q, per)
            part = iids[(page - 1) * per: page * per]
            h = self.page_headers(base, q, page, per, len(iids))
            return self.send(200, [mr_basic(key, i) for i in part], headers=h)
        iid = int(tail[0]) if tail[0].isdigit() else None
        if iid is None:
            return self.send(404, {"message": "404 Not Found"})
        if not (1 <= iid <= total or KNOBS.get("any_iid")):
            return self.send(404, {"message": "404 Not Found"})
        if len(tail) == 1:
            if method != "GET":
                return self.send(405, {"message": "405 Method Not Allowed"})
            return self.send(200, mr_full(key, iid))
        what = tail[1]
        if what == "changes":
            mr = mr_full(key, iid)
            mr["changes"] = make_diffs(key, iid, diff_kb(key, iid))
            return self.send(200, mr)
        if what == "diffs":
            return self.send(200, [dict(e) for e in make_diffs(key, iid, diff_kb(key, iid))])
        if what == "raw_diffs":
            return self.send(200, raw_diff(key, iid), "text/plain; charset=utf-8")
        if what == "versions":
            if len(tail) == 2:
                return self.send(200, mr_versions(key, iid))
            vid = tail[2]
            want = str(300000 + iid)
            if vid != want:
                return self.send(404, {"message": "404 Not Found"})
            v = dict(mr_versions(key, iid)[0])
            v["diffs"] = make_diffs(key, iid, diff_kb(key, iid))
            return self.send(200, v)
        if what == "discussions":
            per, page = intq(q, "per_page", 20), intq(q, "page", 1)
            ds = mr_discussions(key, iid)
            part = ds[(page - 1) * per: page * per]
            return self.send(200, part, headers=self.page_headers(base + "/%d/discussions" % iid, q, page, per, len(ds)))
        if what == "notes":
            per, page = intq(q, "per_page", 20), intq(q, "page", 1)
            ns = mr_notes(key, iid)
            part = ns[(page - 1) * per: page * per]
            return self.send(200, part, headers=self.page_headers(base + "/%d/notes" % iid, q, page, per, len(ns)))
        if what == "commits":
            return self.send(200, [])
        if what == "approvals":
            return self.send(200, {"id": iid, "iid": iid, "project_id": pid, "title": mr_basic(key, iid)["title"],
                                   "description": "", "state": mr_basic(key, iid)["state"], "created_at": mr_basic(key, iid)["created_at"],
                                   "updated_at": mr_basic(key, iid)["updated_at"], "merge_status": "can_be_merged",
                                   "approved": True, "approvals_required": 1, "approvals_left": 0, "approved_by": [], "suggested_approvers": []})
        return self.send(404, {"message": "404 Not Found"})

    def route_issues(self, method, key, tail, q, raw):
        base = API + "/projects/" + quote(key, safe="") + "/issues"
        total = KNOBS["issue_total"]
        if not tail:
            if method != "GET":
                return self.send(405, {"message": "405 Method Not Allowed"})
            state = q.get("state", "all")
            per, page = intq(q, "per_page", 20), intq(q, "page", 1)
            iids = [i for i in range(total, 0, -1) if state in ("all", "") or issue_state(i) == state]
            iids = self.cap_last(iids, q, per)
            part = iids[(page - 1) * per: page * per]
            h = self.page_headers(base, q, page, per, len(iids))
            return self.send(200, [issue_obj(key, i) for i in part], headers=h)
        iid = int(tail[0]) if tail[0].isdigit() else None
        if iid is None:
            return self.send(404, {"message": "404 Not Found"})
        if not (1 <= iid <= total or KNOBS.get("any_iid")):
            return self.send(404, {"message": "404 Not Found"})
        if len(tail) == 1:
            return self.send(200, issue_obj(key, iid))
        what = tail[1]
        if what == "notes":
            per, page = intq(q, "per_page", 20), intq(q, "page", 1)
            ns = issue_notes(key, iid)
            part = ns[(page - 1) * per: page * per]
            return self.send(200, part, headers=self.page_headers(base + "/%d/notes" % iid, q, page, per, len(ns)))
        if what == "related_merge_requests":
            return self.send(200, [])
        if what == "closed_by":
            return self.send(200, [])
        return self.send(404, {"message": "404 Not Found"})

    def route_pipelines(self, method, key, tail, q):
        base = API + "/projects/" + quote(key, safe="") + "/pipelines"
        total = KNOBS["pipeline_total"]
        if not tail:
            status = q.get("status")
            per, page = intq(q, "per_page", 20), intq(q, "page", 1)
            seqs = [s for s in range(total - 1, -1, -1) if not status or pipeline_info(key, s)["status"] == status]
            seqs = self.cap_last(seqs, q, per)
            part = seqs[(page - 1) * per: page * per]
            h = self.page_headers(base, q, page, per, len(seqs))
            return self.send(200, [pipeline_info(key, s) for s in part], headers=h)
        s = tail[0]
        if not s.isdigit():
            return self.send(404, {"message": "404 Not Found"})
        pid = int(s)
        seq = pid - 50000
        if seq < 0 or seq >= total:
            return self.send(404, {"message": "404 Not Found"})
        if len(tail) == 1:
            return self.send(200, pipeline_full(key, seq))
        what = tail[1]
        if what == "jobs":
            n = jobs_n(key, pid)
            pipe = pipeline_info(key, seq)
            jobs = [job_obj(key, pid, k) for k in range(n)]
            scope = q.get("scope")
            if scope:
                jobs = [j for j in jobs if j["status"] in scope.split(",")] if isinstance(scope, str) else jobs
            per, page = intq(q, "per_page", 20), intq(q, "page", 1)
            part = jobs[(page - 1) * per: page * per]
            h = self.page_headers(base + "/%d/jobs" % pid, q, page, per, len(jobs))
            return self.send(200, part, headers=h)
        if what == "bridges":
            return self.send(200, [])
        if what == "variables":
            return self.send(200, [{"key": "CI_COMMIT_REF_NAME", "variable_type": "env_var", "value": pipeline_info(key, seq)["ref"], "protected": False, "masked": False, "raw": False}])
        if what == "cancel" or what == "retry":
            return self.send(200, pipeline_full(key, seq))
        return self.send(404, {"message": "404 Not Found"})

    def route_jobs(self, method, key, tail, q):
        if not tail or not tail[0].isdigit():
            return self.send(404, {"message": "404 Not Found"})
        jid = int(tail[0])
        pid, k = (jid - 1) // 10, (jid - 1) % 10
        seq = pid - 50000
        if seq < 0 or seq >= KNOBS["pipeline_total"] or k >= max(jobs_n(key, pid), 10):
            return self.send(404, {"message": "404 Not Found"})
        if len(tail) == 1:
            return self.send(200, job_obj(key, pid, k))
        if tail[1] == "trace":
            if method == "GET":
                return self.send(200, job_trace(key, pid, k), "text/plain; charset=utf-8")
            return self.send(200, {"message": "trace is written by the runner"})
        if tail[1] == "retry":
            return self.send(201, job_obj(key, pid, k))
        if tail[1] == "cancel":
            j = job_obj(key, pid, k)
            j["status"] = "canceled"
            return self.send(201, j)
        if tail[1] == "erase":
            return self.send(201, job_obj(key, pid, k))
        return self.send(404, {"message": "404 Not Found"})

    def route_releases(self, method, key, tail, q):
        base = API + "/projects/" + quote(key, safe="") + "/releases"
        total = KNOBS["release_total"]
        if not tail:
            per, page = intq(q, "per_page", 20), intq(q, "page", 1)
            items = list(range(total - 1, -1, -1))
            items = self.cap_last(items, q, per)
            part = items[(page - 1) * per: page * per]
            h = self.page_headers(base, q, page, per, len(items))
            return self.send(200, [release_obj(key, i) for i in part], headers=h)
        tag = unquote(tail[0])
        m = re.fullmatch(r"v1\.(\d+)\.0", tag)
        if not m or int(m[1]) >= total:
            return self.send(404, {"message": "404 Not Found"})
        i = int(m[1])
        if len(tail) == 1:
            return self.send(200, release_obj(key, i))
        return self.send(404, {"message": "404 Not Found"})

    def route_repository(self, method, key, tail, q):
        if not tail:
            return self.send(404, {"message": "404 Not Found"})
        what = tail[0]
        if what == "files":
            path = unquote("/".join(tail[1:]))
            if path in ("README.md", "readme.md", "README"):
                return self.send(200, readme_file(key, q.get("ref")))
            return self.send(404, {"message": "404 File Not Found"})
        if what == "tree":
            r = rng("tree", key, q.get("ref"))
            names = ["README.md", "LICENSE", "src", "cmd", "docs", "go.mod", "package.json"]
            items = []
            for i, n in enumerate(names):
                e = {"id": oid(r), "name": n, "type": "tree" if n in ("src", "cmd", "docs") else "blob", "path": n,
                     "mode": "040000" if n in ("src", "cmd", "docs") else "100644"}
                items.append(e)
            per, page = intq(q, "per_page", 20), intq(q, "page", 1)
            base = API + "/projects/" + quote(key, safe="") + "/repository/tree"
            return self.send(200, items[(page - 1) * per: page * per], headers=self.page_headers(base, q, page, per, len(items)))
        if what == "branches":
            r = rng("branches", key)
            names = ["main", "feature/parser", "fix/12-null"]
            items = [{"name": n, "merged": n == "main", "protected": n == "main", "default": n == "main",
                      "developers_can_push": False, "developers_can_merge": False, "can_push": True,
                      "web_url": WEB + "/" + key + "/-/tree/" + n,
                      "commit": {"id": oid(r), "short_id": oid(r)[:8], "title": plain(r, 3), "created_at": when(r, 100, 900)}} for n in names]
            return self.send(200, items)
        if what == "tags":
            return self.send(200, [{"name": "v1.0.0", "message": "", "target": "abc", "commit": {"id": "0" * 40, "short_id": "00000000", "title": "tag"}}])
        return self.send(404, {"message": "404 Not Found"})


class PlainServer(socketserver.ThreadingMixIn, socketserver.TCPServer):
    # One listener only: two test runs must never share 127.0.0.1:443 (their CAs differ).
    daemon_threads = True
    allow_reuse_address = True
    request_queue_size = 256

    def get_request(self):
        sock, addr = super().get_request()
        try:
            import socket
            sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
        except OSError:
            pass
        return sock, addr

    def handle_error(self, *a):
        if not isinstance(sys.exc_info()[1], (BrokenPipeError, ConnectionResetError, ConnectionAbortedError, TimeoutError)):
            super().handle_error(*a)


class TlsServer(PlainServer):
    """The same over TLS, on 127.0.0.1:443 for with_tls.sh. Idle connections are dropped quickly."""
    handler_class = Handler

    def finish_request(self, request, client_address):
        Handler.timeout = 10
        try:
            request.setsockopt(6, 1, 1)  # TCP_NODELAY: headers and body go out without a 40 ms Nagle delay
            tls = self.tls.wrap_socket(request, server_side=True)
        except Exception:
            return
        try:
            self.handler_class(tls, client_address, self)
        except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError, TimeoutError, OSError):
            pass


def serve_tls(cert, host="127.0.0.1", port=443):
    import ssl
    TlsServer.tls = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    TlsServer.tls.load_cert_chain(cert)
    TlsServer((host, port), Handler).serve_forever()


if __name__ == "__main__":
    args = sys.argv[1:]
    if args[:1] == ["--tls"]:
        port = int(os.environ.get("FAKE_PORT", "443"))
        serve_tls(args[1], port=port)
    else:
        port = int(args[args.index("--port") + 1]) if "--port" in args else int(os.environ.get("FAKE_PORT", "8000"))
        PlainServer(("127.0.0.1", port), Handler).serve_forever()

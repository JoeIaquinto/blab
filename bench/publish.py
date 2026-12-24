"""Writes the numbers: `publish.py RESULT [SECOND_RESULT]`, both JSON files from bench/run.sh.

Writes docs/numbers-dark.svg and docs/numbers-light.svg (the README picture), fills README.md between
its `<!-- numbers-picture -->`/`<!-- /numbers-picture -->` and `<!-- numbers-count -->`/
`<!-- /numbers-count -->` markers, and fills docs/numbers.md between `<!-- numbers -->` and
`<!-- /numbers -->` (creating docs/numbers.md with those markers if it does not exist yet). If
README.md is missing or has no markers, it is left alone and the needed block is printed instead.

SECOND_RESULT is the file from `bench/run.sh --second` (other sizes, two processors). With one file
the second set is simply left out. Adapted from Maria's bh bench/publish.py.
"""
import json
import os
import re
import sys
from html import escape

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
from races import races, words as in_words  # noqa: E402

if len(sys.argv) < 2 or len(sys.argv) > 3:
    sys.exit("usage: publish.py RESULT [SECOND_RESULT]")
A = json.load(open(sys.argv[1]))
B = json.load(open(sys.argv[2])) if len(sys.argv) == 3 else None

ORDER = ["blab", "glab", "curl", "xh"]
group = lambda k: k.split("|")[0].strip()
ms = lambda x: "%.1f" % x if x < 100 else "%.0f" % x


def table(d):
    """Rows as name, {program: its result}; only the programs this run measured."""
    out = []
    for name, r in d["rows"].items():
        best = {}
        for k, x in r.items():
            g = group(k)
            if g not in best or x["ms"] < best[g]["ms"]:
                best[g] = x
        out.append((name, best))
    return out


a, b = table(A), (table(B) if B else [])
present = {k for _, rows in a + b for k in rows}
NAMES = [n for n in ORDER if n in present]


def verdict(best, what):
    rest = {k: x for k, x in best.items() if k != "blab" and x.get(what) is not None and k in NAMES}
    if "blab" not in best or not rest:
        return "won", "", 0
    k = min(rest, key=lambda k: rest[k][what])
    if not best["blab"].get(what):
        return "won", k, 0
    q = rest[k][what] / best["blab"][what]
    # Two runs of the same build differ by this much.
    return ("level" if .91 < q < 1.1 else "won" if q > 1 else "lost"), k, q


def count(rows, what):
    c = [verdict(best, what)[0] for _, best in rows]
    return c.count("won"), c.count("level"), c.count("lost"), len(c)


both = a + b
t, m = count(both, "ms"), count(both, "mb")
told = lambda c, w: "%s in %d of %d tests, tied in %d, behind in %d" % (w, c[0], c[3], c[1], c[2])
less = lambda q: "%.1fx" % (1 / q) if q < .95 else "%.0f%%" % max(1, 100 / q - 100)
lost = lambda what: [(n + where, verdict(r, what)) for rows, where in ((a, ""), (b, " (second set)")) for n, r in rows if verdict(r, what)[0] == "lost"]

# The tests in the picture, with everyday words: (title, row name or a prefix of one).
PICTURE = [("View a merge request", "mr view, title and state"), ("Read one project", "api, one project"),
           ("Filter 100 merge requests", "api, 100 merge requests, --jq"), ("Read a diff", "mr diff, 300 KB"),
           ("List pipelines", "ci list"), ("List releases", "release list")]


def find_row(rows, key):
    for n, r in rows:
        if n == key:
            return n, r
    for n, r in rows:
        if n.startswith(key):
            return n, r
    return None, None


tests = []
for title, key in PICTURE:
    name, r = find_row(a, key)
    if r:
        vals = {k: x["ms"] for k, x in r.items() if k in NAMES and x.get("ms") is not None}
        if len(vals) >= 2:
            tests.append((title, "ms", vals))

said = "\n".join([
    "%s. %s." % (told(t, "Fastest"), told(m, "Least memory")), "",
    "Behind in time: " + ("; ".join("%s, %s behind %s" % (n, less(q), k) for n, (_, k, q) in lost("ms")) or "nowhere") + ".",
    "",
    "Behind in memory: " + ("; ".join("%s, %s behind %s" % (n, less(q), k) for n, (_, k, q) in lost("mb")) or "nowhere") + ".",
])


def requests(d):
    yield "| | " + " | ".join(NAMES) + " |"
    yield "|---" * (len(NAMES) + 1) + "|"
    for name, best in table(d):
        if name == "--version" or not any(best[n].get("asks") for n in NAMES if n in best):
            continue
        cells = []
        for n in NAMES:
            asks = best.get(n, {}).get("asks")
            if not asks:
                cells.append("")
                continue
            cells.append(" + ".join(x for x in ("%d REST" % asks[0] if asks[0] else "", "%d GraphQL" % asks[1] if asks[1] else "") if x))
        yield "| %s | " % name + " | ".join(cells) + " |"


def full(d):
    yield "| | program | ms | processor, ms | memory, MB |"
    yield "|---|---|---|---|---|"
    for name, r in d["rows"].items():
        for i, (k, x) in enumerate(sorted(r.items(), key=lambda z: z[1]["ms"])):
            yield "| %s | %s | %s | %s | %s |" % (name if i == 0 else "", k.replace("|", " and "), ms(x["ms"]), ms(x.get("cpu", 0)), x["mb"])


sections = [said, "## What a call asks GitLab for", "\n".join(requests(A)), "## Every row", "\n".join(full(A))]
if B:
    sections += ["## Other sizes, two processors",
                 "The same with other contents and sizes, on two processors, which weren't looked at while making blab faster.",
                 "\n".join(full(B))]
numbers = "\n\n".join(sections)


def put(path, pattern, new):
    s = open(path).read()
    s2, n = re.subn(pattern, lambda z: z.group(1) + new + z.group(2), s)
    if n != 1:
        return False
    open(path, "w").write(s2)
    return True


docs = os.path.join(ROOT, "docs")
os.makedirs(docs, exist_ok=True)
for mode, svg in races("blab", tests).items():
    open(os.path.join(docs, "numbers-%s.svg" % mode), "w").write(svg)
print("wrote docs/numbers-dark.svg and docs/numbers-light.svg (%d tests)" % len(tests))

nm = os.path.join(docs, "numbers.md")
if not os.path.exists(nm):
    open(nm, "w").write("# Numbers\n\nMeasured with `bench/run.sh` and `bench/run.sh --second`; `bench/publish.py` writes these "
                        "numbers and draws the README's picture.\n\n<!-- numbers -->\n<!-- /numbers -->\n")
if not put(nm, r"(?s)(<!-- numbers -->).*?(<!-- /numbers -->)", "\n" + numbers + "\n"):
    sys.exit("publish.py: docs/numbers.md has no <!-- numbers --> ... <!-- /numbers --> markers; not changed")
print("wrote docs/numbers.md")

readme = os.path.join(ROOT, "README.md")
alt = escape(in_words(tests))
picture_block = ('\n<picture>\n  <source media="(prefers-color-scheme: dark)" srcset="docs/numbers-dark.svg">\n'
                 '  <img src="docs/numbers-light.svg" alt="%s" width="760">\n</picture>\n' % alt)
count_text = "%d of %d tests, tied in %d, behind in %d" % (t[0], t[3], t[1], t[2])
if os.path.exists(readme):
    ok1 = put(readme, r"(?s)(<!-- numbers-picture -->).*?(<!-- /numbers-picture -->)", picture_block)
    ok2 = put(readme, r"(?s)(<!-- numbers-count -->).*?(<!-- /numbers-count -->)", count_text)
    if ok1 and ok2:
        print("updated README.md")
    else:
        print("README.md has no <!-- numbers-picture --> / <!-- numbers-count --> markers; left alone. Insert:\n")
        print("<!-- numbers-picture -->" + picture_block + "<!-- /numbers-picture -->\n")
        print("Fastest in <!-- numbers-count -->%s<!-- /numbers-count -->." % count_text)
else:
    print("README.md not found; left alone. Picture alt text: " + alt)
print(said)

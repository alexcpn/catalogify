#!/usr/bin/env python3
"""Screen a repo for cross-cutting feature changes and score their hidden files.

A unit is one feature change: a GitHub merge (first parent), or all commits that
share an issue key. For each unit after --since:
  src      changed source files (tests, docs, translations excluded)
  subsys   distinct subsystems those files sit in
  hidden   files whose name appears neither in the change's own message (the
           stand-in for the request) nor in the repo's docs, that sit outside
           the entry directory, and whose directory co-changed with the entry
           directory in >= 3 earlier commits (so history knew the link)
No model, no network.
"""
import collections, json, re, subprocess, sys
from pathlib import Path

CODE = {"java", "kt", "groovy", "scala", "go", "py", "rb", "rs", "js", "jsx", "ts", "tsx", "vue",
        "sql", "xml", "ftl", "erb", "haml", "jsp", "php", "c", "h", "cpp", "proto"}
DOCX = {"md", "adoc", "rdoc", "txt", "rst"}
SKIP_SUBJ = re.compile(r"\b(bump|javadoc|checkstyle|rubocop|cleanup|clean up|reformat|format(ting)?|"
                       r"refactor|rename|typo|license|upgrade|update .* (gem|dependency|librar)|"
                       r"locales?|translation|merge tag|revert)\b|\[port|^port\b", re.I)


def git(repo, *a):
    return subprocess.run(["git", "-C", str(repo), *a], capture_output=True, text=True, check=True).stdout


def is_test(p):
    return bool(re.search(r"(^|/)(test|tests|spec|testing|it)/|Test(s|Case)?\.\w+$|IT\.java$|_test\.rb$|"
                          r"\.test\.|\.spec\.", p))


def is_src(p):
    ext = p.rsplit(".", 1)[-1].lower() if "." in p.split("/")[-1] else ""
    if ext not in CODE or is_test(p):
        return False
    if re.search(r"(Labels?|UiLabels|Messages)[\w-]*\.xml$|/locales?/|/i18n/|/l10n/|pom\.xml$|"
                 r"/generated/|checkstyle|\.min\.js$|/vendor/|/node_modules/", p):
        return False
    return True


def subsystem(p):
    c = p.split("/")
    for i in range(len(c) - 2):
        if c[i] == "src" and c[i + 1] in ("main",) and i + 2 < len(c):
            # module/src/main/java/org/<org>/<pkg>/...
            j = i + 3
            tail = c[j:]
            if len(tail) >= 4 and tail[0] in ("org", "com", "net"):
                return f"{'/'.join(c[:i])}:{tail[2]}"
            return f"{'/'.join(c[:i])}:{c[i + 2]}"
    if c[0] in ("applications", "framework", "plugins") and len(c) > 3:
        return "/".join(c[:3])
    if c[0] == "lib" and len(c) > 3:
        return "/".join(c[:3])
    return "/".join(c[:2]) if len(c) > 2 else c[0]


def stem(p):
    return p.split("/")[-1].split(".")[0].lower()


def docs_corpus(repo):
    out = []
    for f in git(repo, "ls-files").splitlines():
        name = f.split("/")[-1]
        ext = name.rsplit(".", 1)[-1].lower() if "." in name else ""
        if (ext in DOCX or name.upper().startswith("README")) and not re.search(
                r"LICEN[SC]E|NOTICE|CHANGELOG|RELEASE|/locales?/|/i18n/|CHANGES", f, re.I):
            try:
                out.append((repo / f).read_text(errors="ignore")[:400_000].lower())
            except OSError:
                pass
    return "\n".join(out)


def read_log(repo, since, first_parent):
    fmt = "%x1e%H%x1f%P%x1f%ad%x1f%an%x1f%B%x1f"
    args = ["log", "--date=short", f"--since={since}", f"--format={fmt}", "--name-only"]
    if first_parent:
        args += ["--first-parent", "-m"]
    else:
        args += ["--no-merges"]
    commits = []
    for rec in git(repo, *args).split("\x1e")[1:]:
        h, parents, date, author, body, files = rec.split("\x1f")
        commits.append({"sha": h, "parents": parents.split(), "date": date, "author": author,
                        "msg": body.strip(), "files": [f for f in files.split("\n") if f.strip()]})
    return commits


def units(repo, since, mode):
    commits = read_log(repo, since, first_parent=(mode == "merge"))
    out = collections.OrderedDict()
    for c in commits:
        subj = c["msg"].split("\n")[0]
        if mode == "merge":
            m = re.match(r"Merge pull request #(\d+)", subj)
            if not m or len(c["parents"]) < 2:
                continue
            key = f"PR#{m.group(1)}"
            title = c["msg"].split("\n", 2)[-1].strip().split("\n")[0] if "\n" in c["msg"] else subj
            files = git(repo, "diff", "--name-only", c["parents"][0], c["sha"]).split()
            out[key] = {"key": key, "subject": title, "msg": c["msg"], "files": set(files),
                        "first": c["date"], "last": c["date"], "head": c["sha"], "base": c["parents"][0]}
            continue
        m = re.search(r"\b((?:OFBIZ|TRUNK|O3|RA)-\d+)\b", subj) or re.search(r"\(#(\d+)\)", subj) \
            or re.search(r"#(\d+)", subj)
        key = m.group(1) if m else c["sha"][:10]
        u = out.setdefault(key, {"key": key, "subject": subj, "msg": "", "files": set(), "first": c["date"],
                                 "last": c["date"], "head": c["sha"], "base": None, "commits": 0})
        u["msg"] += "\n" + c["msg"]
        u["files"] |= set(c["files"])
        u["first"] = min(u["first"], c["date"])
        u["base"] = c["parents"][0] if c["parents"] else None   # log is newest first: last seen = oldest
        u["subject"] = subj
        u["commits"] = u.get("commits", 0) + 1
    return list(out.values())


def cochange_index(repo, since):
    idx = collections.defaultdict(set)
    dated = []
    for i, c in enumerate(read_log(repo, since, first_parent=False)):
        if len(c["files"]) > 40:
            continue
        dirs = {f.rsplit("/", 1)[0] for f in c["files"] if "/" in f}
        dated.append(c["date"])
        for d in dirs:
            idx[d].add(len(dated) - 1)
    return idx, dated


def main():
    repo, since, mode = Path(sys.argv[1]), sys.argv[2], sys.argv[3]
    docs = docs_corpus(repo)
    co, dated = cochange_index(repo, "2023-01-01")
    rows = []
    for u in units(repo, since, mode):
        if SKIP_SUBJ.search(u["subject"]):
            continue
        src = sorted(f for f in u["files"] if is_src(f))
        if not (8 <= len(src) <= 80):
            continue
        subs = sorted({subsystem(f) for f in src})
        if len(subs) < 3:
            continue
        dirs = collections.Counter(f.rsplit("/", 1)[0] for f in src)
        entry = dirs.most_common(1)[0][0]
        msg = u["msg"].lower()
        hidden, unmentioned = [], []
        for f in src:
            s = stem(f)
            if len(s) < 4 or s in msg or s in docs:
                continue
            d = f.rsplit("/", 1)[0]
            if d == entry:
                continue
            unmentioned.append(f)
            support = sum(1 for i in co.get(d, set()) & co.get(entry, set()) if dated[i] < u["first"])
            if support >= 3:
                hidden.append(f)
        rows.append({"repo": repo.name, "key": u["key"], "subject": u["subject"][:110], "date": u["first"],
                     "base": u["base"], "head": u["head"], "commits": u.get("commits", 1),
                     "src": len(src), "subsys": len(subs), "hidden": len(hidden), "unmentioned": len(unmentioned),
                     "hidden_files": hidden, "subsystems": subs})
    rows.sort(key=lambda r: (-r["hidden"], -r["subsys"]))
    json.dump({"repo": repo.name, "docs_chars": len(docs), "units": rows}, sys.stdout, indent=1)


if __name__ == "__main__":
    main()

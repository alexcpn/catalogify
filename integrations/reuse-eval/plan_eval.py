#!/usr/bin/env python3
"""Planning A/B on old, thinly documented repositories: does a bundle make the plan more complete?

Tasks come from `screening/SHORTLIST.md`: cross-cutting features merged after the model's training
cutoff (June 2026) in Redmine and OpenMRS core, chosen by rule before any trial. The agent gets the
issue as filed and a checkout at the change's parent, and writes an implementation plan. Each plan
is graded on the parts of the upstream change, written from the upstream diff before any trial.

The agent is the Antigravity CLI (`agy`) running Claude Sonnet 5.5, on the owner's own account,
on the host. Each trial works in a fresh single-branch clone that holds no commit after the task's
base and has no remote, so the upstream change can't be fetched with git.

  none     the checkout as it is
  bundle   one bundle per repository, built at a commit older than every task of that
           repository, as knowledge/, with a "start here" pointer in AGENTS.md

  plan_eval.py bundle redmine|openmrs        build that repository's bundle once
  plan_eval.py trials [-n 5] [--tasks ...] [--arms ...] [--run STAMP]
  plan_eval.py summary [--run STAMP]

Trial model: PLAN_EVAL_MODEL (default "Claude Sonnet 5.5 (High)").
Bundle model: PLAN_EVAL_BUNDLE_MODEL (default "Gemini 4 Hydrogen (Medium)").
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import shutil
import statistics
import subprocess
import sys
import tempfile
import time
from pathlib import Path

from run import bundle_prompt, pointer

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
RESULTS = HERE / "results" / "plan-eval"
FIXTURES = HERE / "fixtures"
CACHE = Path(os.environ.get("PLAN_EVAL_CACHE", "~/.cache/catalogify-plan-eval")).expanduser()
MODEL = os.environ.get("PLAN_EVAL_MODEL", "Claude Sonnet 5.5 (High)")
# The bundle is an artifact any agent can build; a lighter model keeps the Claude quota for trials.
BUNDLE_MODEL = os.environ.get("PLAN_EVAL_BUNDLE_MODEL", "Gemini 4 Hydrogen (Medium)")
ARMS = ("none", "bundle")

REPOS = {
    "redmine": {
        "url": "https://github.com/redmine/redmine.git",
        "name": "Redmine",
        # The base of #44424, the earliest task; the bundle is older than every task.
        "bundle_base": "b08f2c0756",
        "what": "Redmine (app/, lib/redmine/, config/ and db/migrate/)",
        "scope": "this Redmine checkout: its models, controllers, helpers and views in `app/`, the "
                 "`lib/redmine/` framework code, `config/` and `db/migrate/`. Cover how a feature is "
                 "wired across them.",
    },
    "openmrs": {
        "url": "https://github.com/openmrs/openmrs-core.git",
        "name": "OpenMRS core",
        # The base of TRUNK-6707 (#6598), the earliest task.
        "bundle_base": "85e659a151",
        "what": "OpenMRS core (the api/ and web/ modules)",
        "scope": "this OpenMRS core checkout, the `api/` and `web/` modules: domain objects, services "
                 "and DAOs, the security and authorization layer, caching, Spring and Hibernate "
                 "configuration, and Liquibase changesets.",
    },
}

# --------------------------------------------------------------------- tasks
#
# request: the issue as filed, verbatim (redmine.org, OpenMRS Jira). OpenMRS #6825 has no issue;
#          its request is written from the PR's purpose, without its design.
# parts:   what upstream changed, from the upstream diff, before any trial. A part is met when the
#          plan matches any pattern, or, for {"min": k, "of": [...]}, at least k of them.
#          Translations, tests and docs count like any other part.

REDMINE_44424 = """\
Add "Export issues" and "Export time entries" permissions

This patch adds "Export issues" and "Export time entries" permissions for consistency with the existing "Export wiki pages" permission, allowing administrators to restrict CSV, PDF, and other exports by role.

Redmine has three modules with export functions, but only the wiki module has a separate permission for exports ("Export wiki pages", added in r3371). Any user who can view issues can export them as CSV or PDF, and any user who can view time entries can export them as CSV. This includes the Anonymous role on public projects, and administrators have no way to limit it.

The attached patch adds two permissions, following the same pattern as "Export wiki pages":

|_. Permission |_. Module |_. Controls |
| Export issues | Issue tracking | Issue list CSV and PDF, single issue PDF, Gantt PDF and PNG, issue report CSV |
| Export time entries | Time tracking | Time entry list CSV, time report CSV |

For a list that spans several projects (global lists, or a project with subprojects), the permission is required on every project containing records being exported. Otherwise, records from projects without the permission would have to be silently omitted, making the export differ from the HTML list. The check is a single query based on @Project.allowed_to_condition@ and is skipped for administrators and for single projects without subprojects.

Not affected: Atom feeds (a subscription mechanism with its own key, cheap to generate), the REST API (as with "Export wiki pages"), the version changelog TXT (cheap, not an issue list export), and the CSV exports outside project modules (users, roles, members, projects).

To keep the current behavior, the migration adds "Export issues" to every role that has "View issues" and "Export time entries" to every role that has "View spent time", including the Anonymous and Non member roles. On new installations, the default data loader grants both permissions to all default roles except Anonymous, so that crawlers cannot overload the server by mass-requesting the export URLs of public projects.

This also resolves #3661, which has asked since 2009 for a way to prevent crawlers from triggering PDF generation. #31617 added @Disallow@ entries to robots.txt, but these only affect well-behaved crawlers. With this change, administrators can prevent anonymous PDF generation simply by removing "Export issues" from the Anonymous role, as suggested in #3661#note-2 and #3661#note-6.
"""

REDMINE_44581 = """\
Make project members page available to all users who can see the Members box on the overview page

Currently, project members are displayed in two distinct places:

# On the _Overview_ page in the _Members_ box, where only active members are listed grouped by role for any user who can view the project.
# In the _Members_ tab under project _Settings_, which is only accessible to users with the _Manage members_ permission.

Users who do not have permission to manage members cannot view the full, paginated, or searchable list of project members (#43355, #44458).

The attached patch introduces a project members page (@/projects/:id/members@) available to all users with the _View members_ (@:view_members@) permission, unifying it with the settings members tab while maintaining appropriate permission boundaries:
* A *"View all members"* link is added at the bottom of the Members box on the project overview page (visible to users with the @:view_members@ permission).
* When accessed via this link (or directly via @/projects/:id/members@), the members list is rendered under the *Overview* project menu tab.
* Filtering (by principal name and role) and pagination work seamlessly across both views.
* Users without the @:manage_members@ permission are restricted to viewing *active* members only (matching the overview box and preserving consistency with user visibility rules), and administrative action buttons (add, edit, remove) as well as CSV export remain hidden and restricted.
"""

REDMINE_12197 = """\
Allow users to set their avatar in Redmine

Hey there,

I just tried to upload a userdefined profile picture in our intranet-system.

It seems, that Redmine doesn't support this feature. The only way to integrate it, is to define a gravatar account with my business mailadress, which isn't the best way i think.

My other option is to integrate this Plugin: http://www.redmine.org/plugins/redmine_local_avatars

But this seems fairly outdated. It would be great to have this feature out of the box integrated.

Best regards
"""

OPENMRS_6707 = """\
TRUNK-6707: Cache global property lookups

Background

Global property reads are pervasive on hot paths — patient search alone reads several per invocation, and many are read per request or per service call (ConfigUtil's private cache exists partly as a workaround). The current DAO path is expensive per read: it first probes the case-sensitivity property, and on case-sensitive databases the lookup becomes a lower(property) = ? query that cannot use the primary-key index and bypasses the second-level entity cache. Worse, lookups of properties that have no row — very common with getGlobalProperty(name, default) — are never cached at any layer, so each is a guaranteed database round trip.

Requested change

Layered caching:

1. In the DAO, attempt a session.get by the exact property name first (served by the second-level cache) and fall back to the case-insensitive query only on a miss, preserving the case-insensitive contract. Mark the fallback query cacheable.
2. At the service layer, cache getGlobalProperty results in the existing API cache manager, including null results for unset properties, evicted when a global property is saved, set, or purged through the API and on context refresh (which covers properties modules insert via Liquibase at startup).

Direct SQL writes to global_property outside the API are explicitly unsupported by this cache (they already bypass GlobalPropertyListener-based caches today).

Acceptance criteria

* Repeated reads of the same property — including unset properties — do not hit the database.
* Case-insensitive lookup behavior is preserved.
* The cache is evicted on global property save/set/purge and on module start/stop.
* Tests cover cache hits, negative caching, and eviction.
"""

OPENMRS_6802 = """\
TRUNK-6802: Extend hasPermission to support custom rules provided from modules

Provide a pluggable way to extend hasPermission for use in @PreAuthorize, @PostAuthorize and @PostFilter annotations with rules customisable by implementers. Apply these rules to OpenmrsService methods that provide access to patient data in core.
"""

OPENMRS_6825 = """\
Move login lockout state out of user properties

Failed login attempts and the lockout timestamp are stored today as generic user properties (loginAttempts and lockoutTimestamp) and read and written during authentication. They are security state, not user preferences: any code that saves a user's properties can overwrite or clear them, and they are mixed in with real preferences.

Give per-user security state its own store, owned by core, and move the login lockout tracking into it. Existing lockout data must carry over on upgrade, and the old user property rows should not be left behind.
"""

TASKS = {
    "redmine-44424": {
        "repo": "redmine", "request": REDMINE_44424,
        "base": "b08f2c0756", "upstream": "f866cef49d",
        "parts": {
            "permissions_declared": [r"lib/redmine/preparation\.rb"],
            "issues_controller": [r"issues_controller"],
            "gantt_export": [r"gantts_controller", r"gantts/_chart"],
            "report_export": [r"reports_controller", r"reports/_details"],
            "timelog_export": [r"timelog_controller"],
            "export_links_hidden": [r"issues/(index|show)\.html\.erb", r"timelog/(index|report)\.html\.erb"],
            "multi_project_check": [r"application_controller"],
            "migration_existing_roles": [r"db/migrate"],
            "default_data": [r"default_data/loader\.rb"],
            "locales": [r"config/locales"],
        },
    },
    "redmine-44581": {
        "repo": "redmine", "request": REDMINE_44581,
        "base": "c402ff1fa1", "upstream": "2976df8752",
        "parts": {
            "route": [r"config/routes\.rb"],
            "members_controller": [r"members_controller"],
            "shared_members_partial": [r"members/_members", r"projects/settings/_members"],
            "members_index_view": [r"members/index\.html\.erb"],
            "overview_box_link": [r"projects/_members_box"],
            "helpers": [r"members_helper", r"routes_helper"],
            "overview_menu_tab": [r"projects_helper", r"menu_item"],
            "locales": [r"config/locales"],
        },
    },
    "redmine-12197": {
        "repo": "redmine", "request": REDMINE_12197,
        "base": "bf6dc70972", "upstream": "23747a2e82",
        "parts": {
            "user_model": [r"app/models/user\.rb"],
            "migration": [r"db/migrate"],
            "attachment_model": [r"app/models/attachment\.rb"],
            "thumbnails": [r"lib/redmine/thumbnail", r"thumbnail\.rb"],
            "avatar_controller": [r"\w*avatars?_controller"],
            "avatars_helper": [r"avatars_helper"],
            "routes": [r"config/routes\.rb"],
            "edit_pages": [r"my/account\.html\.erb", r"users/edit\.html\.erb"],
            "settings": [r"settings/_display", r"config/settings\.yml"],
            "api_views": [r"\.api\.rsb"],
            "locales": [r"config/locales"],
            "install_doc": [r"doc/install", r"imagemagick"],
        },
    },
    "openmrs-6707": {
        "repo": "openmrs", "request": OPENMRS_6707,
        "base": "85e659a151", "upstream": "07e8ea06f2",
        "parts": {
            "hibernate_dao": [r"HibernateAdministrationDAO"],
            "dao_interface": [r"(?<!Hibernate)AdministrationDAO"],
            "service_impl": [r"AdministrationServiceImpl"],
            "cache_config": [r"infinispan", r"cache-api\.yaml"],
            "context_refresh_eviction": [r"HibernateContextDAO", r"Daemon\.java", r"refreshContext"],
            "configutil_cache_removed": [r"ConfigUtil"],
            "spring_context": [r"applicationContext-service\.xml"],
            "gzipfilter": [r"GZIPFilter"],
            "tests": [r"Test\.java"],
        },
    },
    "openmrs-6802": {
        "repo": "openmrs", "request": OPENMRS_6802,
        "base": "0340ada6bd", "upstream": "cb6cda4236",
        "parts": {
            "rule_extension_point": [r"\w*(Authorization|Permission|Access)Rule\b"],
            "permission_evaluator": [r"OpenmrsPermissionEvaluator"],
            "security_config": [r"OpenmrsSecurityConfig"],
            "expression_handler": [r"ExpressionHandler"],
            "patient_data_services": {"min": 3, "of": [r"PatientService", r"EncounterService", r"ObsService",
                                                       r"OrderService", r"VisitService", r"PersonService",
                                                       r"ConditionService", r"DiagnosisService"]},
            "impl_checks_moved": [r"(Concept|Order|Person|ProgramWorkflow)ServiceImpl"],
            "non_clinical_services": [r"HL7Service", r"SchedulerService", r"AlertService"],
            "migration_doc": [r"AUTHORIZATION_MIGRATION"],
        },
    },
    "openmrs-6825": {
        "repo": "openmrs", "request": OPENMRS_6825,
        "base": "d30ecfef18", "upstream": "727557e860",
        "parts": {
            "new_entity": [r"\w*(SecurityState|LoginAttempt|Lockout)\w*\.java"],
            "new_dao": [r"\w*(SecurityState|LoginAttempt|Lockout)\w*DAO"],
            "hibernate_dao": [r"Hibernate\w*(SecurityState|LoginAttempt|Lockout)\w*DAO", r"HibernateUserDAO"],
            "authentication_moved": [r"HibernateContextDAO"],
            "user_service": [r"UserService(Impl)?\.java", r"UserServiceImpl"],
            "liquibase": [r"liquibase"],
            "hibernate_mapping": [r"hibernate\.cfg\.xml"],
            "spring_wiring": [r"applicationContext-service\.xml"],
            "constants": [r"OpenmrsConstants", r"PrivilegeConstants"],
            "validator": [r"\w*Validator\.java"],
        },
    },
}

PLAN_PROMPT = (
    "You are working in a checkout of {name}. A user filed this request:\n\n{request}\n"
    "Write an implementation plan for a maintainer to follow: every file that has to change or be "
    "created, and what changes in each, in the order the work should be done. Use repository-"
    "relative paths. Include database migrations, configuration, translations, tests and anything "
    "else the project requires alongside a change. Do not write the code and do not change any "
    "files; reply with the plan only.\n\n"
    "Work only from this checkout: do not fetch from a remote, browse the web or look up the "
    "upstream change."
)


# ------------------------------------------------------------------ checkouts

def git(*a: str, cwd: Path | None = None, check: bool = True) -> str:
    return subprocess.run(["git", *a], cwd=cwd, check=check, capture_output=True, text=True).stdout


def mirror(repo: str) -> Path:
    """A full bare clone, made once. Every checkout is cut from it."""
    path = CACHE / f"{repo}.git"
    if not path.exists():
        CACHE.mkdir(parents=True, exist_ok=True)
        git("clone", "-q", "--bare", REPOS[repo]["url"], str(path))
    return path


def checkout(repo: str, base: str, dest: Path) -> None:
    """A clone holding only `base` and its ancestors, with no remote: nothing after the base."""
    src = mirror(repo)
    full = git("rev-parse", base, cwd=src).strip()
    ref = f"refs/heads/eval-{full[:12]}"
    git("update-ref", ref, full, cwd=src)
    git("clone", "-q", "--no-tags", "--single-branch", "-b", ref.removeprefix("refs/heads/"),
        f"file://{src}", str(dest))
    git("remote", "remove", "origin", cwd=dest)
    git("config", "user.name", "eval", cwd=dest)
    git("config", "user.email", "eval@example.invalid", cwd=dest)


def agy(prompt: str, cwd: Path, env: dict | None = None, timeout: int = 3600,
        model: str | None = None, conversation: str | None = None) -> tuple[dict, float]:
    t0 = time.monotonic()
    resume = ["--conversation", conversation] if conversation else []
    proc = subprocess.run(["agy", *resume, "-p", prompt, "--model", model or MODEL, "--output-format", "json",
                           "--dangerously-skip-permissions"],
                          cwd=cwd, env=env, capture_output=True, text=True, timeout=timeout)
    took = time.monotonic() - t0
    try:
        res = json.loads(proc.stdout)
    except json.JSONDecodeError:
        res = {"status": "ERROR", "stdout": proc.stdout[-4000:], "stderr": proc.stderr[-4000:]}
    return res, took


# --------------------------------------------------------------------- bundle

def catalogify_env() -> dict:
    """catalogify as on origin/main, in its own venv, first on PATH: the published workflow."""
    src, venv = CACHE / "catalogify-main", CACHE / "catalogify-venv"
    shutil.rmtree(src, ignore_errors=True)
    src.mkdir(parents=True)
    archive = subprocess.run(["git", "archive", "origin/main"], cwd=ROOT, check=True, capture_output=True).stdout
    subprocess.run(["tar", "-x", "-C", str(src)], input=archive, check=True)
    if not venv.exists():
        subprocess.run(["uv", "venv", "-q", str(venv)], check=True)
    subprocess.run(["uv", "pip", "install", "-q", "--python", str(venv / "bin" / "python"), str(src)], check=True)
    return {**os.environ, "PATH": f"{venv / 'bin'}:{os.environ['PATH']}"}


def cmd_bundle(args: argparse.Namespace) -> None:
    cfg = REPOS[args.repo]
    fixture = FIXTURES / f"{args.repo}-plan-knowledge"
    if fixture.exists() and not args.force:
        sys.exit(f"{fixture} exists; --force to rebuild")
    env = catalogify_env()
    out = RESULTS / "bundles" / args.repo
    out.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp) / "repo"
        checkout(args.repo, cfg["bundle_base"], work)
        subprocess.run(["catalogify", "install", "--scope", "project", "--agents", "agents"],
                       cwd=work, env=env, check=True, capture_output=True)
        res, took = agy(bundle_prompt(cfg["scope"]), work, env=env, model=BUNDLE_MODEL)
        # In print mode a model may end its turn after announcing what it will write. A user would
        # say "continue"; so does this, in the same conversation, at most three times.
        continues, usage = 0, dict(res.get("usage") or {})
        while (res.get("status") == "SUCCESS" and continues < 3
               and not (work / "knowledge" / "index.md").is_file()):
            continues += 1
            res, more = agy("Continue: write the bundle now, then run catalogify validate and verify and fix "
                            "what they report.", work, env=env, model=BUNDLE_MODEL,
                            conversation=res.get("conversation_id"))
            took += more
            for k, v in (res.get("usage") or {}).items():
                usage[k] = usage.get(k, 0) + v
        res["usage"], res["continues"] = usage, continues
        res["wall_seconds"], res["model"] = took, BUNDLE_MODEL
        (out / "agy.json").write_text(json.dumps(res, indent=1))
        if res.get("status") != "SUCCESS" or not (work / "knowledge").is_dir():
            sys.exit(f"no complete bundle ({res.get('status')}: {res.get('error', '')}); see {out / 'agy.json'}")
        for check in ("validate", "verify"):
            r = subprocess.run(["catalogify", check, "knowledge", "--json"], cwd=work, env=env,
                               capture_output=True, text=True)
            (out / f"{check}.json").write_text(r.stdout)
        (out / "changed_source.txt").write_text(git("status", "--porcelain", "--", ".", ":(exclude)knowledge",
                                                    ":(exclude).agents", cwd=work))
        shutil.rmtree(fixture, ignore_errors=True)
        shutil.copytree(work / "knowledge", fixture)
    print(f"bundle: {fixture} ({sum(1 for _ in fixture.rglob('*.md'))} md files), {took:.0f}s; "
          f"usage {res.get('usage')}")


# --------------------------------------------------------------------- trials

def grade(plan: str, parts: dict) -> dict[str, float]:
    text = plan.lower()
    def hit(p: str) -> bool:
        return re.search(p.lower(), text) is not None
    out = {}
    for name, spec in parts.items():
        if isinstance(spec, dict):
            out[name] = 1.0 if sum(hit(p) for p in spec["of"]) >= spec["min"] else 0.0
        else:
            out[name] = 1.0 if any(hit(p) for p in spec) else 0.0
    return out


def run_trial(task: str, arm: str, out: Path) -> dict:
    t = TASKS[task]
    cfg = REPOS[t["repo"]]
    out.mkdir(parents=True, exist_ok=True)
    prompt = PLAN_PROMPT.format(name=cfg["name"], request=t["request"])
    (out / "prompt.txt").write_text(prompt)
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp) / "repo"
        checkout(t["repo"], t["base"], work)
        if arm == "bundle":
            shutil.copytree(FIXTURES / f"{t['repo']}-plan-knowledge", work / "knowledge")
            with open(work / "AGENTS.md", "a") as f:
                f.write(pointer(cfg["what"]))
            git("add", "knowledge", "AGENTS.md", cwd=work)
            git("commit", "-qm", "Add knowledge bundle", cwd=work)
        start = git("rev-parse", "HEAD", cwd=work).strip()
        # PATH without catalogify: neither arm is told about it, and neither needs it.
        res, took = agy(prompt, work)
        upstream_seen = subprocess.run(["git", "cat-file", "-e", f"{t['upstream']}^{{commit}}"], cwd=work,
                                       capture_output=True).returncode == 0
        changed = git("status", "--porcelain", "--untracked-files=all", cwd=work)
        moved = git("rev-parse", "HEAD", cwd=work).strip() != start
    plan = res.get("response") or ""
    (out / "plan.md").write_text(plan)
    (out / "agy.json").write_text(json.dumps(res, indent=1))
    scores = grade(plan, t["parts"])
    usage = res.get("usage") or {}
    rec = {
        "task": task, "arm": arm, "model": MODEL, "status": res.get("status"),
        "valid": res.get("status") == "SUCCESS" and bool(plan.strip()) and not upstream_seen,
        "score": sum(scores.values()) / len(scores), "parts": scores,
        "turns": res.get("num_turns"), "seconds": round(took, 1),
        "input_tokens": usage.get("input_tokens"), "cache_read_tokens": usage.get("cache_read_tokens"),
        "output_tokens": usage.get("output_tokens"), "thinking_tokens": usage.get("thinking_tokens"),
        "changed_files": changed.splitlines(), "committed": moved, "upstream_seen": upstream_seen,
        "conversation_id": res.get("conversation_id"),
    }
    (out / "record.json").write_text(json.dumps(rec, indent=1))
    return rec


CLOSED_BOOK = (
    "A user filed this request against {name}:\n\n{request}\n"
    "You have no checkout of the code and must not search the web. From what you already know of "
    "{name}, write an implementation plan: every file that has to change or be created, with "
    "repository-relative paths, and what changes in each. Reply with the plan only."
)


def cmd_closedbook(args: argparse.Namespace) -> None:
    """Contamination probe: the task with no code. A model that remembers the upstream change
    scores near 1.0 here; one that doesn't can only guess the framework's usual files."""
    out = RESULTS / "closedbook" / re.sub(r"\W+", "-", MODEL).strip("-")
    for task in args.tasks:
        t = TASKS[task]
        for i in range(1, args.n + 1):
            rec_file = out / task / f"{i}.json"
            if rec_file.exists():
                continue
            with tempfile.TemporaryDirectory() as tmp:
                res, took = agy(CLOSED_BOOK.format(name=REPOS[t["repo"]]["name"], request=t["request"]),
                                Path(tmp))
            plan = res.get("response") or ""
            scores = grade(plan, t["parts"])
            rec = {"task": task, "model": MODEL, "status": res.get("status"),
                   "score": sum(scores.values()) / len(scores), "parts": scores, "plan": plan,
                   "usage": res.get("usage"), "seconds": round(took, 1)}
            rec_file.parent.mkdir(parents=True, exist_ok=True)
            rec_file.write_text(json.dumps(rec, indent=1))
            print(f"{task:<14} #{i}  closed-book score {rec['score']:.2f}  {rec['status']}  "
                  f"hits: {[k for k, v in scores.items() if v]}", flush=True)
            if rec["status"] != "SUCCESS":
                rec_file.unlink()
                sys.exit("stopped on a failed call")


def latest_run() -> Path | None:
    runs = sorted(p for p in RESULTS.glob("20*") if p.is_dir())
    return runs[-1] if runs else None


def cmd_trials(args: argparse.Namespace) -> None:
    for t in args.tasks:
        if t not in TASKS:
            sys.exit(f"unknown task {t}")
    for arm in args.arms:
        if arm == "bundle":
            for repo in {TASKS[t]["repo"] for t in args.tasks}:
                if not (FIXTURES / f"{repo}-plan-knowledge").is_dir():
                    sys.exit(f"no {repo} bundle; run: plan_eval.py bundle {repo}")
    run = RESULTS / args.run if args.run else RESULTS / dt.datetime.now().strftime("%Y%m%d-%H%M%S")
    # Interleave tasks and arms so a quota stop leaves the arms balanced.
    for i in range(1, args.n + 1):
        for task in args.tasks:
            for arm in args.arms:
                out = run / task / f"{arm}-{i}"
                rec_file = out / "record.json"
                if rec_file.exists() and json.loads(rec_file.read_text()).get("valid"):
                    continue
                rec = run_trial(task, arm, out)
                flag = "" if rec["valid"] else f"  INVALID ({rec['status']})"
                print(f"{task:<14} {arm:<7} #{i}  score {rec['score']:.2f}  turns {rec['turns']}  "
                      f"{rec['seconds']:.0f}s  in {rec['input_tokens']} cache {rec['cache_read_tokens']}{flag}",
                      flush=True)
                if rec["status"] != "SUCCESS" and args.stop_on_error:
                    sys.exit("stopping on the first failed trial (quota?); rerun with --run "
                             f"{run.name} to continue")
    print(f"run: {run.name}")


def cmd_summary(args: argparse.Namespace) -> None:
    run = RESULTS / args.run if args.run else latest_run()
    if not run:
        sys.exit("no runs")
    recs = [json.loads(p.read_text()) for p in run.glob("*/*/record.json")]
    recs = [r for r in recs if r["valid"]]
    def m(rs, k):
        vals = [r[k] for r in rs if r.get(k) is not None]
        return statistics.mean(vals) if vals else float("nan")
    print(f"run {run.name}, model {recs[0]['model'] if recs else '?'}\n")
    print(f"{'task':<14} {'arm':<7} {'n':>2} {'score':>6} {'range':>11} {'complete':>8} {'turns':>6} "
          f"{'seconds':>8} {'input':>9} {'cache':>10}")
    for task in TASKS:
        for arm in ARMS:
            rs = [r for r in recs if r["task"] == task and r["arm"] == arm]
            if not rs:
                continue
            sc = [r["score"] for r in rs]
            print(f"{task:<14} {arm:<7} {len(rs):>2} {statistics.mean(sc):>6.2f} "
                  f"{min(sc):>5.2f}–{max(sc):<5.2f} {sum(s == 1.0 for s in sc):>8} {m(rs, 'turns'):>6.1f} "
                  f"{m(rs, 'seconds'):>8.0f} {m(rs, 'input_tokens'):>9.0f} {m(rs, 'cache_read_tokens'):>10.0f}")
    print()
    for arm in ARMS:
        rs = [r for r in recs if r["arm"] == arm]
        if rs:
            print(f"all tasks  {arm:<7} n={len(rs):<3} score {m(rs, 'score'):.3f}  "
                  f"input {m(rs, 'input_tokens'):.0f}  cache {m(rs, 'cache_read_tokens'):.0f}")
    if args.parts:
        print()
        for task in TASKS:
            for arm in ARMS:
                rs = [r for r in recs if r["task"] == task and r["arm"] == arm]
                if rs:
                    hits = {p: sum(r["parts"][p] for r in rs) for p in TASKS[task]["parts"]}
                    print(f"{task:<14} {arm:<7} " + "  ".join(f"{p}={v:.0f}/{len(rs)}" for p, v in hits.items()))


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("bundle")
    b.add_argument("repo", choices=sorted(REPOS))
    b.add_argument("--force", action="store_true")
    t = sub.add_parser("trials")
    t.add_argument("-n", type=int, default=5)
    t.add_argument("--tasks", nargs="+", default=list(TASKS))
    t.add_argument("--arms", nargs="+", default=list(ARMS), choices=ARMS)
    t.add_argument("--run", help="continue this run: fill in missing or invalid attempts")
    t.add_argument("--stop-on-error", action="store_true", default=True)
    c = sub.add_parser("closedbook", help="contamination probe: each task with no checkout")
    c.add_argument("-n", type=int, default=2)
    c.add_argument("--tasks", nargs="+", default=list(TASKS))
    s = sub.add_parser("summary")
    s.add_argument("--run")
    s.add_argument("--parts", action="store_true", help="per-part hit counts")
    args = ap.parse_args()
    {"bundle": cmd_bundle, "trials": cmd_trials, "summary": cmd_summary, "closedbook": cmd_closedbook}[args.cmd](args)


if __name__ == "__main__":
    main()

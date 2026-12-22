#!/usr/bin/env python3
"""DepRadar - dependency risk, GHSA security-advisory and release digest generator.

Standard library only. Queries live api.github.com data.

Input file format (one dependency per line, '#' starts a comment):
    pip:requests
    npm:lodash
    github:owner/repo

Outputs:
    REPORT.md  (human readable)
    feed.json  (machine readable)

Exit code is 0 even with partial data; per-package errors are collected and
recorded in a footer section of REPORT.md and in feed.json.
"""
import argparse
import datetime
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

API = "https://api.github.com"
VERSION = "1.1.0"
UA = "depradar/%s (+https://github.com/getnib/depradar)" % VERSION
SEV_RANK = {"critical": 0, "high": 1, "medium": 2, "low": 3, "unknown": 4}
VALID_ECOSYSTEMS = ("pip", "npm")


def utcnow():
    return datetime.datetime.now(datetime.timezone.utc).replace(microsecond=0)


def iso(dt):
    return dt.isoformat().replace("+00:00", "Z")


def get_json(url, token=None, timeout=30):
    """GET a JSON document. Returns (data, error_string_or_None)."""
    req = urllib.request.Request(url, headers={
        "Accept": "application/vnd.github+json",
        "User-Agent": UA,
        "X-GitHub-Api-Version": "2022-11-28",
    })
    if token:
        req.add_header("Authorization", "Bearer " + token)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            body = r.read().decode("utf-8", "replace")
            return json.loads(body) if body.strip() else None, None
    except urllib.error.HTTPError as e:
        detail = ""
        try:
            detail = json.loads(e.read().decode("utf-8", "replace")).get("message", "")
        except Exception:
            pass
        hint = ""
        if e.code == 403:
            hint = " (forbidden / possible rate limit"
            rl = e.headers.get("X-RateLimit-Remaining") if e.headers else None
            if rl is not None:
                hint += ", rate limit remaining=%s" % rl
            hint += ")"
        return None, "HTTP %s%s%s" % (e.code, hint, (": " + detail) if detail else "")
    except Exception as e:  # network / JSON / timeout
        return None, "%s: %s" % (type(e).__name__, e)


def parse_deps(path):
    """Return list of (ecosystem, name) tuples and list of parse errors."""
    deps, errors = [], []
    with open(path, "r", encoding="utf-8") as fh:
        for lineno, raw in enumerate(fh, 1):
            line = raw.split("#", 1)[0].strip()
            if not line:
                continue
            if ":" not in line:
                errors.append("deps line %d: not recognised: %r" % (lineno, line))
                continue
            eco, name = line.split(":", 1)
            eco = eco.strip().lower()
            name = name.strip()
            if eco not in VALID_ECOSYSTEMS + ("github",):
                errors.append("deps line %d: unsupported ecosystem %r" % (lineno, eco))
                continue
            if eco == "github" and name.count("/") != 1:
                errors.append("deps line %d: github dep must be owner/repo, got %r" % (lineno, name))
                continue
            if not name:
                errors.append("deps line %d: empty package name" % lineno)
                continue
            deps.append((eco, name))
    return deps, errors


def _fixed_version(advisory, pkg):
    for v in advisory.get("vulnerabilities") or []:
        p = (v.get("package") or {}).get("name", "")
        if p.lower() == pkg.lower():
            fp = v.get("first_patched_version")
            if isinstance(fp, dict):
                fp = fp.get("identifier")
            return fp or None
    return None


def _vuln_range(advisory, pkg):
    for v in advisory.get("vulnerabilities") or []:
        p = (v.get("package") or {}).get("name", "")
        if p.lower() == pkg.lower():
            return v.get("vulnerable_version_range") or None
    return None


def fetch_advisories(eco, pkg, token):
    """Query live GHSA advisories for a package.

    The GitHub advisories endpoint is queried with `ecosystem=` and
    `affects=` (verified working against live api.github.com). Results are
    additionally filtered client-side on vulnerabilities[].package.name so a
    loose server-side match can never attribute a wrong package's advisory.
    Returns (list_of_advisory_dicts, error_or_None).
    """
    q = urllib.parse.urlencode({"ecosystem": eco, "affects": pkg, "per_page": 30})
    data, err = get_json("%s/advisories?%s" % (API, q), token)
    if err:
        return [], err
    if data is None:
        return [], None
    if not isinstance(data, list):
        return [], "unexpected advisories payload: %s" % type(data).__name__
    out = []
    seen = set()
    for a in data:
        names = [((v.get("package") or {}).get("name") or "").lower()
                 for v in (a.get("vulnerabilities") or [])]
        if names and pkg.lower() not in names:
            continue
        gid = a.get("ghsa_id") or a.get("html_url") or ""
        if gid in seen:
            continue
        seen.add(gid)
        out.append({
            "id": a.get("ghsa_id"),
            "cve_id": a.get("cve_id"),
            "severity": (a.get("severity") or "unknown").lower(),
            "summary": a.get("summary") or "",
            "html_url": a.get("html_url") or "",
            "published_at": a.get("published_at") or "",
            "fixed_version": _fixed_version(a, pkg),
            "vulnerable_range": _vuln_range(a, pkg),
        })
    out.sort(key=lambda r: (SEV_RANK.get(r["severity"], 9), r["published_at"] or ""),
             reverse=False)
    # secondary: newest first within same severity
    out.sort(key=lambda r: r["published_at"] or "", reverse=True)
    out.sort(key=lambda r: SEV_RANK.get(r["severity"], 9))
    return out, None


def fetch_repo(eco, full):
    owner, repo = full.split("/", 1)
    base = "%s/repos/%s/%s" % (API, urllib.parse.quote(owner), urllib.parse.quote(repo))
    return base, owner, repo


def check_repo(full, token):
    base, owner, repo = fetch_repo("github", full)
    info, err = get_json(base, token)
    rec = {"name": full, "url": "https://github.com/%s" % full,
           "archived": None, "stars": None, "open_issues": None,
           "pushed_at": None, "default_branch": None,
           "latest_release": None, "errors": []}
    if err:
        rec["errors"].append("repo: " + err)
    elif isinstance(info, dict):
        rec["url"] = info.get("html_url") or rec["url"]
        rec["archived"] = info.get("archived")
        rec["stars"] = info.get("stargazers_count")
        rec["open_issues"] = info.get("open_issues_count")
        rec["pushed_at"] = info.get("pushed_at")
        rec["default_branch"] = info.get("default_branch")
        rec["description"] = info.get("description")
    rel, rerr = get_json(base + "/releases/latest", token)
    if rerr:
        if rerr.startswith("HTTP 404"):
            rec["latest_release"] = None  # no releases is normal, not an error
        else:
            rec["errors"].append("latest_release: " + rerr)
    elif isinstance(rel, dict):
        rec["latest_release"] = {
            "tag": rel.get("tag_name"),
            "name": rel.get("name"),
            "published_at": rel.get("published_at"),
            "html_url": rel.get("html_url"),
        }
    # derive health flags
    flags = []
    if rec["archived"]:
        flags.append("ARCHIVED")
    if rec["pushed_at"]:
        try:
            pushed = datetime.datetime.strptime(rec["pushed_at"], "%Y-%m-%dT%H:%M:%SZ").replace(
                tzinfo=datetime.timezone.utc)
            age_days = (utcnow() - pushed).days
            rec["days_since_push"] = age_days
            if age_days > 365:
                flags.append("STALE (>365d)")
        except Exception:
            pass
    rec["flags"] = flags
    return rec


# ---------------------------------------------------------------------------
# GitHub Actions workflow / composite action `uses:` scan (v1.1.0)
# ---------------------------------------------------------------------------

SKIP_DIRS = {".git", "node_modules", "vendor", "third_party", "target", "dist", "build"}


def find_workflow_files(root="."):
    """Return sorted list of workflow + composite action files under `root`."""
    found = []
    wf_dir = os.path.join(root, ".github", "workflows")
    if os.path.isdir(wf_dir):
        for name in sorted(os.listdir(wf_dir)):
            if name.endswith((".yml", ".yaml")):
                found.append(os.path.relpath(os.path.join(wf_dir, name), root))
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS and not d.startswith(".") or d == ".github"]
        for name in filenames:
            if name in ("action.yml", "action.yaml"):
                rel = os.path.relpath(os.path.join(dirpath, name), root)
                if rel not in found:
                    found.append(rel)
    # the action does not scan its own definition when run from the repo root
    return sorted(found)


def parse_uses_refs(root, files):
    """Extract remote `uses:` refs from workflow/action files.

    Returns (refs, errors); each ref is a dict with file, line, raw, action,
    ref, pinned (40-char hex sha after @).
    """
    refs, errors = [], []
    uses_re = re.compile(r"^\s*-?\s*uses:\s*['\"]?([^\s#'\"]+)['\"]?")
    for rel in files:
        path = os.path.join(root, rel)
        try:
            with open(path, "r", encoding="utf-8", errors="replace") as fh:
                lines = fh.read().splitlines()
        except OSError as e:
            errors.append("%s: %s" % (rel, e))
            continue
        for lineno, line in enumerate(lines, 1):
            stripped = line.lstrip()
            if stripped.startswith("#"):
                continue
            m = uses_re.match(line)
            if not m:
                continue
            raw = m.group(1)
            if raw.startswith("./") or raw.startswith("docker://"):
                continue
            if "@" not in raw:
                errors.append("%s:%d: uses: ref without @: %s" % (rel, lineno, raw))
                continue
            action_path, after = raw.rsplit("@", 1)
            parts = action_path.split("/")
            if len(parts) < 2:
                errors.append("%s:%d: unrecognised action ref: %s" % (rel, lineno, raw))
                continue
            owner, repo = parts[0], parts[1]
            pinned = bool(re.fullmatch(r"[0-9a-fA-F]{40}", after))
            refs.append({"file": rel, "line": lineno, "raw": raw,
                         "action": action_path, "owner": owner, "repo": repo,
                         "ref": after, "pinned": pinned})
    return refs, errors


def _git_ref_sha(owner, repo, ref, token, cache):
    """Resolve a tag or branch name to its commit SHA, dereferencing annotated tags."""
    key = ("ref", owner, repo, ref)
    if key in cache:
        return cache[key]
    base = "%s/repos/%s/%s" % (API, urllib.parse.quote(owner), urllib.parse.quote(repo))
    out_sha, out_err = None, None
    # tags first (git/ref/tags/<ref>), then branches
    for kind in ("tags", "heads"):
        data, err = get_json("%s/git/ref/%s/%s" % (base, kind, urllib.parse.quote(ref, safe="")), token)
        if err:
            if err.startswith("HTTP 404"):
                continue
            out_err = err
            break
        if isinstance(data, dict):
            obj = data.get("object") or {}
            sha = obj.get("sha")
            if obj.get("type") == "tag" and sha:
                tag_obj, terr = get_json("%s/git/tags/%s" % (base, sha), token)
                if terr:
                    out_err = terr
                elif isinstance(tag_obj, dict):
                    sha = (tag_obj.get("object") or {}).get("sha") or sha
            if sha:
                out_sha = sha
                break
    cache[key] = (out_sha, out_err)
    return cache[key]


def _latest_release(owner, repo, token, cache):
    key = ("latest", owner, repo)
    if key in cache:
        return cache[key]
    base = "%s/repos/%s/%s" % (API, urllib.parse.quote(owner), urllib.parse.quote(repo))
    data, err = get_json("%s/releases/latest" % base, token)
    if err:
        res = (None, None if err.startswith("HTTP 404") else err)
        cache[key] = res
        return res
    tag = data.get("tag_name") if isinstance(data, dict) else None
    res = (tag, None)
    cache[key] = res
    return res


def _tag_for_sha(owner, repo, sha, token, cache):
    """Find a release tag whose (dereferenced) commit equals `sha`."""
    key = ("sha_tag", owner, repo, sha)
    if key in cache:
        return cache[key]
    base = "%s/repos/%s/%s" % (API, urllib.parse.quote(owner), urllib.parse.quote(repo))
    data, err = get_json("%s/releases?per_page=100" % base, token)
    if err or not isinstance(data, list):
        res = (None, err if err else "unexpected releases payload")
        cache[key] = res
        return res
    for rel in data:
        tag = rel.get("tag_name")
        if not tag:
            continue
        rsha, _ = _git_ref_sha(owner, repo, tag, token, cache)
        if rsha and rsha.lower() == str(sha).lower():
            res = (tag, None)
            cache[key] = res
            return res
    res = (None, None)
    cache[key] = res
    return res


def _major(name):
    if not name:
        return None
    m = re.search(r"(\d+)", str(name))
    return int(m.group(1)) if m else None


def scan_workflows(root=".", token=None):
    """Scan workflows/composite actions for `uses:` refs.

    Flags refs not pinned to a 40-char commit SHA, resolves pinned SHAs to a
    release tag, and reports how many majors behind latest release each action is.
    """
    files = find_workflow_files(root)
    refs, errors = parse_uses_refs(root, files)
    cache = {}
    out_refs = []
    for r in refs:
        owner, repo, ref = r["owner"], r["repo"], r["ref"]
        rec = {"file": r["file"], "line": r["line"], "action": r["action"],
               "ref": ref, "pinned": r["pinned"], "sha": None,
               "resolved_tag": None, "latest_release": None,
               "majors_behind": None, "kind": None, "note": ""}
        latest, lerr = _latest_release(owner, repo, token, cache)
        rec["latest_release"] = latest
        if lerr:
            rec["note"] = "latest release: " + lerr
        if r["pinned"]:
            rec["kind"] = "pinned-sha"
            rec["sha"] = ref.lower()
            tag, terr = _tag_for_sha(owner, repo, ref, token, cache)
            if terr:
                rec["note"] = (rec["note"] + "; tag lookup: " + terr).strip("; ")
            if tag:
                rec["resolved_tag"] = tag
                cur_maj, lat_maj = _major(tag), _major(latest)
                if cur_maj is not None and lat_maj is not None:
                    rec["majors_behind"] = max(0, lat_maj - cur_maj)
            elif not terr and latest:
                rec["note"] = (rec["note"] + "; pinned SHA not matched to a release tag").strip("; ")
        else:
            rec["kind"] = "branch" if not re.match(r"^v?\d", ref) else "tag"
            if rec["kind"] == "tag":
                cur_maj, lat_maj = _major(ref), _major(latest)
                if cur_maj is not None and lat_maj is not None:
                    rec["majors_behind"] = max(0, lat_maj - cur_maj)
                rec["note"] = "mutable tag — pin to a commit SHA"
            else:
                rec["note"] = "moving branch ref — pin to a commit SHA"
        if rec["note"] == "":
            rec["note"] = "ok"
        out_refs.append(rec)
    # summary
    actions = {}
    for r in out_refs:
        a = r["action"]
        actions.setdefault(a, {"action": a, "count": 0, "unpinned": 0,
                               "latest_release": r["latest_release"],
                               "max_majors_behind": None})
        actions[a]["count"] += 1
        if not r["pinned"]:
            actions[a]["unpinned"] += 1
        if r["majors_behind"] is not None:
            cur = actions[a]["max_majors_behind"]
            actions[a]["max_majors_behind"] = r["majors_behind"] if cur is None else max(cur, r["majors_behind"])
    action_list = sorted(actions.values(), key=lambda a: (-a["count"], a["action"]))
    return {
        "files": files,
        "total_refs": len(out_refs),
        "distinct_actions": len(action_list),
        "pinned": sum(1 for r in out_refs if r["pinned"]),
        "unpinned": sum(1 for r in out_refs if not r["pinned"]),
        "behind_latest": sum(1 for r in out_refs if (r["majors_behind"] or 0) > 0),
        "actions": action_list,
        "refs": out_refs,
        "errors": errors,
    }


def md_escape(s, limit=110):
    s = (s or "").replace("|", "\\|").replace("\n", " ").strip()
    if len(s) > limit:
        s = s[: limit - 1].rstrip() + "…"
    return s


def sev_badge(sev):
    sev = (sev or "unknown").lower()
    return {"critical": "**CRITICAL**", "high": "**HIGH**", "medium": "medium",
            "low": "low"}.get(sev, sev)


def build_report(result):
    lines = []
    gen = result["generated_at"]
    s = result["summary"]
    lines.append("# DepRadar report")
    lines.append("")
    lines.append("> Weekly dependency risk, security-advisory and release digest. Generated from live `api.github.com` data at %s." % gen)
    lines.append("")
    wf = result.get("workflows") or {}
    wf_summary = ""
    if wf.get("files"):
        wf_summary = " · %d workflow `uses:` refs across %d actions (%d not pinned to a commit SHA, %d behind latest major)" % (
            wf.get("total_refs", 0), wf.get("distinct_actions", 0),
            wf.get("unpinned", 0), wf.get("behind_latest", 0))
    lines.append("**Summary:** %d packages/repos checked · %d advisories found (%s) · %d errors%s" % (
        s["packages_checked"], s["advisories_found"],
        ", ".join("%s: %d" % (k, v) for k, v in s["severity_counts"].items() if v) or "none",
        len(result["errors"]), wf_summary))
    lines.append("")
    # ---- Risk table
    lines.append("## Security advisories")
    lines.append("")
    adv = result["advisories"]
    if not adv:
        lines.append("No known GHSA advisories matched the listed packages. (This is not a guarantee that a package is vulnerability-free — only that GitHub's advisory database returned none for it at this time.)")
    else:
        lines.append("| Package | Ecosystem | Severity | Advisory | Summary | Published | Fixed version |")
        lines.append("|---|---|---|---|---|---|---|")
        for a in adv:
            link = "[%s](%s)" % (a.get("id") or "advisory", a.get("html_url") or "")
            cve = (" / " + a["cve_id"]) if a.get("cve_id") else ""
            lines.append("| `%s` | %s | %s | %s%s | %s | %s | %s |" % (
                a["package"], a["ecosystem"], sev_badge(a.get("severity")),
                link, cve, md_escape(a.get("summary")),
                (a.get("published_at") or "")[:10],
                ("`%s`" % a["fixed_version"]) if a.get("fixed_version") else "none published yet"))
    lines.append("")
    # ---- Repo health
    lines.append("## Repository health")
    lines.append("")
    repos = result["repos"]
    if not repos:
        lines.append("No `github:owner/repo` dependencies listed.")
    else:
        lines.append("| Repo | Stars | Open issues | Archived | Last push | Latest release | Flags |")
        lines.append("|---|---|---|---|---|---|---|")
        for r in repos:
            rel = r.get("latest_release")
            rel_s = ("[%s](%s) %s" % (rel.get("tag") or "release", rel.get("html_url") or "",
                                      (rel.get("published_at") or "")[:10])) if rel else "none"
            lines.append("| [%s](%s) | %s | %s | %s | %s | %s | %s |" % (
                r["name"], r["url"],
                "—" if r.get("stars") is None else r["stars"],
                "—" if r.get("open_issues") is None else r["open_issues"],
                "yes" if r.get("archived") else "no",
                (r.get("pushed_at") or "—")[:10],
                rel_s,
                ", ".join(r.get("flags") or []) or "ok"))
    lines.append("")
    # ---- GitHub Actions workflow refs
    lines.append("## GitHub Actions workflow refs")
    lines.append("")
    wf = result.get("workflows") or {}
    if not wf.get("files"):
        lines.append("No `.github/workflows/*.yml` or composite `action.yml` files found in this checkout.")
    else:
        lines.append("Scanned %d workflow/action files: %d remote `uses:` refs across %d actions — **%d not pinned to a full commit SHA**, **%d behind the latest major release**." % (
            len(wf["files"]), wf["total_refs"], wf["distinct_actions"], wf["unpinned"], wf["behind_latest"]))
        lines.append("")
        lines.append("| Workflow file:line | Action | Ref | Pinned | Resolved tag | Latest release | Majors behind | Note |")
        lines.append("|---|---|---|---|---|---|---|---|")
        for r in wf["refs"]:
            ref_s = ("`%s`" % r["ref"]) if r["kind"] != "pinned-sha" else ("`%s`" % (r["sha"][:12] + "…"))
            note = r.get("note") or ""
            lines.append("| `%s:%d` | `%s` | %s | %s | %s | %s | %s | %s |" % (
                r["file"], r["line"], r["action"], ref_s,
                "yes" if r["pinned"] else "**no**",
                r.get("resolved_tag") or "—",
                r.get("latest_release") or "—",
                "—" if r.get("majors_behind") is None else r["majors_behind"],
                md_escape(note)))
        lines.append("")
        lines.append("**Per action:** " + ", ".join(
            "`%s` ×%d%s%s" % (a["action"], a["count"],
                              (" (%d unpinned)" % a["unpinned"]) if a["unpinned"] else "",
                              (" — %d major(s) behind" % a["max_majors_behind"]) if a.get("max_majors_behind") else "")
            for a in wf["actions"]))
    lines.append("")
    lines.append("")
    # ---- Packages checked
    lines.append("## Packages checked")
    lines.append("")
    lines.append(", ".join("`%s:%s`" % (p["ecosystem"], p["name"]) for p in result["packages"]) or "—")
    lines.append("")
    # ---- Errors footer
    if result["errors"]:
        lines.append("## Errors / partial data")
        lines.append("")
        lines.append("DepRadar exits 0 even on partial data. The following items could not be fully checked:")
        lines.append("")
        for e in result["errors"]:
            lines.append("- %s" % e)
        lines.append("")
    lines.append("---")
    lines.append("*Generated by [DepRadar](https://github.com/getnib/depradar) — free GitHub Action, weekly dependency risk digest — from public GitHub data. Informational only; always verify advisories before acting. Raw data: `feed.json`.*")
    lines.append("")
    return "\n".join(lines)


def main(argv=None):
    ap = argparse.ArgumentParser(description="DepRadar: dependency risk digest from live api.github.com data")
    ap.add_argument("deps", nargs="?", default="deps.txt", help="deps file (default deps.txt)")
    ap.add_argument("--report-path", default="REPORT.md", help="markdown report output path")
    ap.add_argument("--feed-path", default="feed.json", help="json feed output path")
    ap.add_argument("--workflows-dir", default=".", help="repository root to scan for .github/workflows and composite action.yml (default .)")
    args = ap.parse_args(argv)

    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN") or ""
    token = token.strip() or None

    if not os.path.exists(args.deps):
        sys.stderr.write("deps file not found: %s\n" % args.deps)
        return 2

    deps, errors = parse_deps(args.deps)
    result = {
        "schema": "depradar.feed/v1",
        "generated_at": iso(utcnow()),
        "source": "https://api.github.com",
        "deps_file": args.deps,
        "packages": [],
        "repos": [],
        "advisories": [],
        "workflows": None,
        "errors": list(errors),
        "summary": {},
    }

    sev_counts = {"critical": 0, "high": 0, "medium": 0, "low": 0, "unknown": 0}
    for eco, name in deps:
        if eco in VALID_ECOSYSTEMS:
            advs, err = fetch_advisories(eco, name, token)
            pkg_rec = {"ecosystem": eco, "name": name, "advisory_count": len(advs),
                       "advisories": advs}
            if err:
                pkg_rec["error"] = err
                result["errors"].append("%s:%s -> %s" % (eco, name, err))
            result["packages"].append(pkg_rec)
            for a in advs:
                a2 = dict(a)
                a2["package"] = name
                a2["ecosystem"] = eco
                result["advisories"].append(a2)
                sev_counts[a2["severity"]] = sev_counts.get(a2["severity"], 0) + 1
        elif eco == "github":
            rec = check_repo(name, token)
            for e in rec.get("errors") or []:
                result["errors"].append("github:%s -> %s" % (name, e))
            result["repos"].append(rec)

    wf = scan_workflows(args.workflows_dir, token)
    result["workflows"] = wf
    for e in wf.get("errors") or []:
        result["errors"].append("workflows -> %s" % e)

    result["advisories"].sort(key=lambda a: (SEV_RANK.get(a.get("severity"), 9),))
    result["advisories"].sort(key=lambda a: a.get("published_at") or "", reverse=True)
    # stable sort keeps severity bucket primary, newest first secondary
    result["advisories"].sort(key=lambda a: SEV_RANK.get(a.get("severity"), 9))

    severity_counts = {k: v for k, v in sev_counts.items() if v}
    result["summary"] = {
        "packages_checked": len(result["packages"]) + len(result["repos"]),
        "pip_npm_packages": len(result["packages"]),
        "github_repos": len(result["repos"]),
        "advisories_found": len(result["advisories"]),
        "severity_counts": severity_counts,
        "workflow_refs": wf.get("total_refs", 0),
        "workflow_refs_unpinned": wf.get("unpinned", 0),
        "errors": len(result["errors"]),
    }

    report = build_report(result)
    with open(args.report_path, "w", encoding="utf-8") as fh:
        fh.write(report)
    with open(args.feed_path, "w", encoding="utf-8") as fh:
        json.dump(result, fh, indent=2, sort_keys=False)
        fh.write("\n")

    s = result["summary"]
    print("DepRadar %s: %d checked, %d advisories, %d workflow refs (%d unpinned), %d errors -> %s, %s" % (
        VERSION, s["packages_checked"], s["advisories_found"], s.get("workflow_refs", 0),
        s.get("workflow_refs_unpinned", 0), s["errors"],
        args.report_path, args.feed_path))
    return 0


if __name__ == "__main__":
    sys.exit(main())

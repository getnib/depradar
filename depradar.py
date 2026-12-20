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
import sys
import urllib.error
import urllib.parse
import urllib.request

API = "https://api.github.com"
UA = "depradar/0.1 (+https://github.com/getnib/depradar)"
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
    lines.append("**Summary:** %d packages/repos checked · %d advisories found (%s) · %d errors" % (
        s["packages_checked"], s["advisories_found"],
        ", ".join("%s: %d" % (k, v) for k, v in s["severity_counts"].items() if v) or "none",
        len(result["errors"])))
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
        "errors": len(result["errors"]),
    }

    report = build_report(result)
    with open(args.report_path, "w", encoding="utf-8") as fh:
        fh.write(report)
    with open(args.feed_path, "w", encoding="utf-8") as fh:
        json.dump(result, fh, indent=2, sort_keys=False)
        fh.write("\n")

    s = result["summary"]
    print("DepRadar: %d checked, %d advisories, %d errors -> %s, %s" % (
        s["packages_checked"], s["advisories_found"], s["errors"],
        args.report_path, args.feed_path))
    return 0


if __name__ == "__main__":
    sys.exit(main())

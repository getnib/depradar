#!/usr/bin/env python3
"""Generate example Org Risk Scorecards for the DepRadar Pages site.

Reproducible: pulls live data from api.github.com (advisories + repo metadata)
via depradar.py helpers, writes:
    docs/scorecards/data.json            - all scorecards in one file
    docs/scorecards/<slug>.json          - one JSON per sample org/repo
    docs/scorecards/index.html           - self-contained summary page

Usage: python3 scorecards.py [--out docs/scorecards]
"""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import depradar  # noqa: E402

# Sample stacks: public repos from the getnib org + well-known public projects.
SCORECARDS = [
    {"slug": "getnib", "title": "getnib (org)",
     "deps": ["github:getnib/nib", "github:getnib/homebrew-tap", "github:getnib/depradar"]},
    {"slug": "psf-requests", "title": "psf/requests (Python)",
     "deps": ["pip:requests", "pip:urllib3", "github:psf/requests"]},
    {"slug": "lodash", "title": "lodash/lodash (JavaScript)",
     "deps": ["npm:lodash", "github:lodash/lodash"]},
    {"slug": "expressjs-express", "title": "expressjs/express (JavaScript)",
     "deps": ["npm:express", "github:expressjs/express"]},
    {"slug": "pallets-flask", "title": "pallets/flask (Python)",
     "deps": ["pip:flask", "pip:jinja2", "github:pallets/flask"]},
]


def build_scorecard(spec, token):
    sc = {"slug": spec["slug"], "title": spec["title"], "generated_at": depradar.iso(depradar.utcnow()),
          "deps": spec["deps"], "packages": [], "repos": [], "errors": [],
          "severity_counts": {"critical": 0, "high": 0, "medium": 0, "low": 0, "unknown": 0},
          "advisories_total": 0, "advisories_recent_12m": 0,
          "recent_severity_counts": {"critical": 0, "high": 0, "medium": 0, "low": 0, "unknown": 0},
          "stale_or_archived": 0,
          "last_push": None, "lowest_latest_release": None}
    for dep in spec["deps"]:
        eco, name = dep.split(":", 1)
        if eco in ("pip", "npm"):
            advs, err = depradar.fetch_advisories(eco, name, token)
            rec = {"ecosystem": eco, "name": name, "advisory_count": len(advs),
                   "top": [{"id": a["id"], "severity": a["severity"],
                            "html_url": a["html_url"], "fixed_version": a["fixed_version"]}
                           for a in advs[:3]]}
            if err:
                rec["error"] = err
                sc["errors"].append("%s -> %s" % (dep, err))
            sc["packages"].append(rec)
            sc["advisories_total"] += len(advs)
            cutoff = (depradar.utcnow() - __import__("datetime").timedelta(days=365)).strftime("%Y-%m-%d")
            for a in advs:
                sc["severity_counts"][a["severity"]] = sc["severity_counts"].get(a["severity"], 0) + 1
                if (a.get("published_at") or "")[:10] >= cutoff:
                    sc["advisories_recent_12m"] += 1
                    sc["recent_severity_counts"][a["severity"]] = sc["recent_severity_counts"].get(a["severity"], 0) + 1
        elif eco == "github":
            r = depradar.check_repo(name, token)
            for e in r.get("errors") or []:
                sc["errors"].append("%s -> %s" % (dep, e))
            sc["repos"].append(r)
            if r.get("flags"):
                sc["stale_or_archived"] += 1
            if r.get("pushed_at") and (sc["last_push"] is None or r["pushed_at"] > sc["last_push"]):
                sc["last_push"] = r["pushed_at"]
    # simple 0-100 risk score: advisories published in the last 12 months and
    # stale/archived repos reduce the score; older history is shown separately.
    c = sc["recent_severity_counts"]
    penalty = min(100, c.get("critical", 0) * 25 + c.get("high", 0) * 12
                  + c.get("medium", 0) * 4 + c.get("low", 0) * 1
                  + sc["stale_or_archived"] * 15)
    sc["risk_score"] = max(0, 100 - penalty)
    sc["risk_grade"] = ("A" if sc["risk_score"] >= 85 else "B" if sc["risk_score"] >= 70
                        else "C" if sc["risk_score"] >= 50 else "D")
    return sc


def page_html(cards):
    e = depradar.md_escape
    css = """
:root{--bg:#0b1020;--card:#141a2e;--ink:#e8ecf7;--mut:#9aa4bf;--acc:#4cc9f0;--line:#2a3350;
--crit:#ff5c7a;--high:#ff9f43;--med:#ffd166;--low:#8ecae6}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);
font:16px/1.55 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif}
.wrap{max-width:980px;margin:0 auto;padding:32px 20px 64px}
a{color:var(--acc)}h1{font-size:30px;margin:0 0 6px}h2{font-size:20px;margin:0 0 8px}
.sub{color:var(--mut);margin:0 0 24px}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:16px}
.card{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:18px}
.score{display:flex;align-items:baseline;gap:10px;margin:6px 0 10px}
.score b{font-size:34px}.grade{font-weight:700;padding:2px 9px;border-radius:8px;background:#1f2a4a}
.pills{display:flex;flex-wrap:wrap;gap:6px;margin:8px 0}
.pill{font-size:12px;padding:2px 8px;border-radius:999px;border:1px solid var(--line);color:var(--mut)}
.pill.crit{color:var(--crit);border-color:var(--crit)}.pill.high{color:var(--high);border-color:var(--high)}
.pill.med{color:var(--med);border-color:var(--med)}
.small{font-size:13px;color:var(--mut)}ul{margin:8px 0 0;padding-left:18px}
.foot{margin-top:28px;font-size:13px;color:var(--mut)}
.nav{margin-bottom:18px;font-size:14px}
"""
    out = ["<!doctype html><html lang='en'><head><meta charset='utf-8'>",
           "<meta name='viewport' content='width=device-width,initial-scale=1'>",
           "<title>DepRadar — Example Org Risk Scorecards</title>",
           "<style>%s</style></head><body><div class='wrap'>" % css,
           "<div class='nav'><a href='../index.html'>← DepRadar</a></div>",
           "<h1>Example Org Risk Scorecards</h1>",
           "<p class='sub'>Real scorecards generated from live api.github.com data by <code>scorecards.py</code> "
           "(%s). Risk score = 100 − penalties for advisories published in the last 12 months (critical/high/medium/low) and stale or archived repos; lifetime advisory totals are shown too. "
           "Informational only; absence of advisories is not a guarantee of safety.</p>" % cards[0]["generated_at"],
           "<div class='grid'>"]
    for c in cards:
        sc = c["severity_counts"]
        pills = "".join("<span class='pill %s'>%s %d</span>" % (cls, label, sc.get(key, 0))
                        for key, cls, label in (("critical", "crit", "critical"), ("high", "high", "high"),
                                                ("medium", "med", "medium"), ("low", "", "low")))
        pkg_lines = []
        for p in c["packages"]:
            top = ", ".join("%s (%s)" % (t["id"], e(t["severity"], 12)) for t in p["top"]) or "no known advisories"
            pkg_lines.append("<li><code>%s:%s</code> — %d advisories%s</li>" % (
                p["ecosystem"], e(p["name"]), p["advisory_count"],
                (": " + top) if p["top"] else ""))
        repo_lines = []
        for r in c["repos"]:
            rel = r.get("latest_release")
            repo_lines.append("<li><a href='%s'>%s</a> — %s★, last push %s%s%s</li>" % (
                e(r["url"], 120), e(r["name"]), r.get("stars") if r.get("stars") is not None else "—",
                (r.get("pushed_at") or "—")[:10],
                (", latest " + e(rel["tag"], 20)) if rel and rel.get("tag") else "",
                (", " + e(", ".join(r["flags"]), 40)) if r.get("flags") else ""))
        out.append(
            "<div class='card'><h2>%s</h2>"
            "<div class='score'><b>%d</b><span class='grade'>%s</span>"
            "<span class='small'>risk score / 100</span></div>"
            "<div class='pills'>%s</div>"
            "<div class='small'>%d advisories in the last 12 months (%d lifetime) across %d packages · %d repos · last push %s</div>"
            "<ul>%s%s</ul>"
            "<div class='small' style='margin-top:10px'><a href='%s.json'>JSON</a></div></div>" % (
                e(c["title"]), c["risk_score"], c["risk_grade"], pills,
                c["advisories_recent_12m"], c["advisories_total"], len(c["packages"]), len(c["repos"]),
                (c["last_push"] or "—")[:10],
                "".join(pkg_lines), "".join(repo_lines), c["slug"]))
    out.append("</div>")
    out.append("<div class='foot'>Scores are heuristic and based only on public data. "
               "<a href='../index.html'>Back to DepRadar</a> · <a href='data.json'>data.json</a></div>")
    out.append("</div></body></html>")
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="docs/scorecards")
    args = ap.parse_args()
    token = (os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN") or "").strip() or None
    os.makedirs(args.out, exist_ok=True)
    cards = []
    for spec in SCORECARDS:
        c = build_scorecard(spec, token)
        cards.append(c)
        with open(os.path.join(args.out, spec["slug"] + ".json"), "w", encoding="utf-8") as fh:
            json.dump(c, fh, indent=2)
            fh.write("\n")
    with open(os.path.join(args.out, "data.json"), "w", encoding="utf-8") as fh:
        json.dump({"generated_at": cards[0]["generated_at"], "scorecards": cards}, fh, indent=2)
        fh.write("\n")
    with open(os.path.join(args.out, "index.html"), "w", encoding="utf-8") as fh:
        fh.write(page_html(cards))
    for c in cards:
        print(c["slug"], "score", c["risk_score"], c["risk_grade"], "adv_lifetime", c["advisories_total"], "recent12m", c["advisories_recent_12m"],
              "errors", len(c["errors"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())

# DepRadar

**Know what breaks in your dependencies before it does.**

DepRadar is a free GitHub Action that generates a weekly dependency risk, GHSA security-advisory and release digest for your stack — straight from live `api.github.com` data, with no external services and no pip installs (Python 3 standard library only).

- Site: **https://getnib.github.io/depradar/**
- Sample output: **[docs/sample-report.md](docs/sample-report.md)** ([rendered](https://getnib.github.io/depradar/sample-report.html)) — a real digest of the public repo `Python-Markdown/markdown` (deps pulled from its public SBOM), 23 advisories across 12 packages
- Weekly digests produced by the Action in this repo: [`reports/`](reports/)

## What it does

For each entry in your `deps.txt`:

- `pip:<package>` / `npm:<package>` — queries the live GitHub Security Advisory database (`/advisories?ecosystem=…&affects=…`) for known vulnerabilities, with severity, advisory ID + link, summary, publish date and the first patched version.
- `github:<owner>/<repo>` — checks repository health: archived flag, stars, open issues, last push (stale >365 days is flagged) and latest release.

It writes:

- `REPORT.md` — a human-readable risk table + repository health section.
- `feed.json` — machine-readable version of the same data for your own dashboards or alerts.

DepRadar exits `0` even on partial data and records any API errors in the report footer.

## Install (2 minutes)

1. Copy [`deps.txt`](deps.txt) into your repo and edit it:

   ```
   # one dep per line, # comments allowed
   pip:requests
   npm:lodash
   github:psf/requests
   ```

2. Add `.github/workflows/depradar.yml`:

   ```yaml
   name: DepRadar weekly digest
   on:
     schedule:
       - cron: '0 6 * * 1'
     workflow_dispatch:
   permissions:
     contents: write
   jobs:
     digest:
       runs-on: ubuntu-latest
       steps:
         - uses: actions/checkout@v4
         - uses: getnib/depradar@v1
           with:
             deps-file: deps.txt
             report-path: REPORT.md
         - uses: actions/upload-artifact@v4
           with:
             name: depradar-report
             path: REPORT.md
   ```

3. Run the workflow (or wait for Monday 06:00 UTC) and open the uploaded `REPORT.md`. See this repo's own [`reports/latest.md`](reports/latest.md) for a real output.

## Inputs & outputs

| Input | Default | Description |
|---|---|---|
| `deps-file` | `deps.txt` | Dependency list (`pip:`, `npm:`, `github:owner/repo`, `#` comments) |
| `report-path` | `REPORT.md` | Markdown report output path |
| `feed-path` | `feed.json` | Machine-readable JSON feed output path |
| `commit-report` | `false` | If `true`, commit the report to `reports/` (dated file + `latest.md`/`latest.json`) and push (needs `contents: write`) |
| `github-token` | `${{ github.token }}` | Token for GitHub API requests (rate limits) |

You can also run it locally:

```bash
GH_TOKEN=$(gh auth token) python3 depradar.py deps.txt
```

## Free vs Pro (Pro is planned — not part of today's offer)

| | | Free Action | Pro — planned, not priced yet |
|---|---|---|
| Weekly `REPORT.md` + `feed.json` digest | ✅ | ✅ |
| GHSA advisories for pip/npm + repo health | ✅ | ✅ |
| Filtered early-warning feed (only what affects your stack, prioritised) | — | ✅ (planned) |
| Org rollup across all repositories | — | ✅ (planned) |
| Licence key | — | ✅ (planned) |
| Monthly re-run delivered as an issue/PR in your own repo | — | ✅ (planned) |

**Why not just Dependabot / `pip-audit` / `npm audit`?** Those tools list GHSA advisories. DepRadar's report tells you (1) **what to upgrade first** — risk-ranked, not a flat CVE dump; (2) **breaking changes** pulled from release notes/changelogs; (3) **abandoned or single-maintainer dependencies**; (4) **transitive exposure** — what pulls risky packages in. Pro extends this to a monthly re-run delivered as an issue/PR in your repo.

**Pro is not on sale yet.** Checkout is coming; join the waitlist and we'll email you when it opens:

👉 **[Join the Pro waitlist](https://github.com/getnib/depradar/issues/new?template=waitlist.yml&title=Waitlist)** (one-click form, or use the [waitlist issue template](https://github.com/getnib/depradar/issues/new?template=waitlist.yml))

### Dependency Risk Report & Upgrade Plan — $19 one-time (founding price; standard price $29 after the founding batch)

Want a human-reviewed, prioritized plan now? **[Request a Dependency Risk Report & Upgrade Plan](https://github.com/getnib/depradar/issues/new?template=audit-request.yml&title=Report+request)** — $19 one-time (founding price; standard price $29 after the founding batch). Reservation only — no payment is taken today; we reply in the issue with a checkout link when it is live. Not a security audit — a prioritization and upgrade plan from public data: what to upgrade first, breaking changes from release notes, abandoned/single-maintainer deps and transitive exposure.

- Scope: **public or private repos** — the form asks only for the repo URL (`owner/repo`); no manifests, versions or secrets needed. For a private repo the paid report is delivered as a private link once checkout is live (we reply in your issue to arrange it); for a public repo it is a public unlisted link.
- Delivery: an **unlisted link** to your report within 24h (an unlisted link is public to anyone who has the URL).
- Refund: **7-day refund, no questions asked** — reply in your request issue.
- The report is a plan from public data — **not execution-verified**.
- Checkout link coming; we reply in the issue to arrange it.
- Sample: **[See a full sample report →](docs/sample-upgrade-plan.md)** ([rendered](https://getnib.github.io/depradar/sample-upgrade-plan.html)) — a complete report for the same public repo as the free digest (`Python-Markdown/markdown`): 12 ranked upgrades with effort estimates, 24 breaking-change quotes from upstream release notes, stale/single-maintainer evidence with dates, and transitive chains from its 45-package SBOM.

## Worked remediation example (our own repo)

See **[docs/worked-example.md](docs/worked-example.md)** ([rendered](https://getnib.github.io/depradar/worked-example.html)) — a real worked example on our own public repo [`getnib/nib`](https://github.com/getnib/nib): inputs (98 locked crates + 17 workflow action refs), findings (0 applicable GHSA advisories across 98 locked crates; 14 near-misses explained; all 17 Actions refs unpinned and 1–4 majors behind), a concrete proposed change (pin to commit SHAs; upgrade table), explicit limitations (plan from public data, not execution-verified), and the $29 reservation CTA.

## Example Org Risk Scorecards

See **[example scorecards](https://getnib.github.io/depradar/scorecards/)** generated from live data for public repos (getnib org + well-known projects) — reproducible with [`scorecards.py`](scorecards.py).

## Honesty notes

- DepRadar is brand new: no users, logos or testimonials are claimed because there are none yet.
- The advisory data comes from GitHub's public Advisory Database as-is; absence of advisories is not a guarantee of safety.
- Informational only; always verify before acting. See [Terms](https://getnib.github.io/depradar/terms.html) and [Privacy](https://getnib.github.io/depradar/privacy.html).

## License

MIT — see [LICENSE](LICENSE).

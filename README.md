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
- **GitHub Actions workflow refs (v1.1.0+)** — scans `.github/workflows/*.yml` / `*.yaml` and composite `action.yml` files in the repository: flags every `uses:` ref that is **not pinned to a full 40-character commit SHA**, resolves each pinned SHA to its release tag (dereferencing annotated tags through the Git tags API) and reports how many majors behind the latest release it is; tag refs behind the latest major and moving branch refs (e.g. `@stable`) are flagged too. Local `./…` and `docker://…` refs are skipped.

It writes:

- `REPORT.md` — a human-readable risk table, repository health section and a **GitHub Actions workflow refs** table (per-ref: pinned yes/no, resolved tag, latest release, majors behind).
- `feed.json` — machine-readable version of the same data (`packages`, `repos`, `advisories`, `workflows`) for your own dashboards or alerts.

DepRadar exits `0` even on partial data and records any API errors in the report footer.

## Questions / report delivery

Questions or report delivery: [open an issue with the report-request form](https://github.com/getnib/depradar/issues/new?template=audit-request.yml). Issue requests are public GitHub issues — include only the repo URL (`owner/repo`), never manifests, secrets or email addresses.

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
         - uses: actions/checkout@11d5960a326750d5838078e36cf38b85af677262 # v4.4.0
         - uses: getnib/depradar@5d62c452e45d5c34504b2a030883675ea3c0b133 # v1.1.0
           with:
             deps-file: deps.txt
             report-path: REPORT.md
         - uses: actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02 # v4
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

## Free Action vs the one paid offer

| | Free Action | Dependency Risk Report & Upgrade Plan — $19 founding / $29 standard, one-time |
|---|---|---|
| Weekly `REPORT.md` + `feed.json` digest | ✅ | ✅ (same data, deeper) |
| GHSA advisories for pip/npm + repo health | ✅ | ✅ |
| Works on public repos | ✅ runs in your CI, no backend | ✅ public SBOM (private-repo reports: planned, pending terms approval) |
| Ranked upgrade order with effort estimates | — | ✅ |
| Breaking changes quoted from release notes/changelogs | — | ✅ |
| Abandoned / single-maintainer dependencies + transitive exposure | — | ✅ |
| Delivery | — | 24h — unlisted link to the report (public to anyone who has the URL) |

**More repos or monthly monitoring:** [Team pack — $79 (up to 5 repos)](https://buy.stripe.com/dRm4gz18HfVsepNe4ZfrW05) · [Org audit — $199 (up to 10 repos)](https://buy.stripe.com/00w28reZx10y2H53qlfrW06) · [Org audit — $499 (up to 25 repos)](https://buy.stripe.com/00w4gz7x524C95t7GBfrW07) · [Pro monitoring — $99/month](https://buy.stripe.com/aFaaEX8B99x4a9x6CxfrW08) (monthly re-run as an issue/PR in your repo + org rollup). Payments are processed by AgentSteer, Inc. (statement shows AGENTSTEER); 7-day full refund, no questions asked.

**Pin PR in 24h — $29:** we open a PR pinning every action in one repo to full commit SHAs (version kept as a comment) + a plain-English report. [Order a Pin PR — $29 (1 repo)](https://buy.stripe.com/9B6eVdbNlfVs0yXgd7frW0f) · [$79 (up to 5 repos)](https://buy.stripe.com/dRm4gz18HfVsepNe4ZfrW05) · [$199 (up to 10 repos)](https://buy.stripe.com/00w28reZx10y2H53qlfrW06). Delivered within 24h; 7-day refund, no questions asked; payments processed by AgentSteer, Inc. (statement shows AGENTSTEER). See the [worked example](https://getnib.github.io/depradar/worked-example.html). Want a free mini-report for your repo first, or a question answered before paying? **[Open an issue](https://github.com/getnib/depradar/issues/new?template=audit-request.yml&title=Question)** — we reply within 1 business day.

**Why not just Dependabot / `pip-audit` / `npm audit`?** Those tools list GHSA advisories. DepRadar's report tells you (1) **what to upgrade first** — risk-ranked, not a flat CVE dump; (2) **breaking changes** pulled from release notes/changelogs; (3) **abandoned or single-maintainer dependencies**; (4) **transitive exposure** — what pulls risky packages in.

### Dependency Risk Report & Upgrade Plan — $19 one-time founding price (standard $29 one-time after)

Want a human-reviewed, prioritized plan now? **[Buy a Dependency Risk Report & Upgrade Plan — $19 founding, card via Stripe](https://buy.stripe.com/7sY7sL5oX38GbdB6CxfrW00)** or **[buy the $29 standard report](https://buy.stripe.com/14A3cv7x56kSgxV8KFfrW01)** (or [ask by GitHub issue](https://github.com/getnib/depradar/issues/new?template=audit-request.yml&title=Report+request) and we reply within 1 business day with the payment link) — **$19 one-time founding price for the first 25 reports; $29 standard one-time after.** Checkout is live on Stripe's secure page; the 7-day refund window starts when your report is delivered. **Payments are processed by **AgentSteer, Inc.** (operator of DepRadar); your card statement shows `AGENTSTEER`. 7-day full refund, no questions asked, starting when your report is delivered.** Not a security audit — a prioritization and upgrade plan from public data: what to upgrade first, breaking changes from release notes, abandoned/single-maintainer deps and transitive exposure.

- Scope: **public repos only** today — the form asks only for the repo URL (`owner/repo`); never a manifest, secret or source file. (Private-repo reports are planned, pending terms approval.) The free Action runs inside your own CI with your `GITHUB_TOKEN`, so no code leaves your repo.
- Delivery (within 24h): an **unlisted link** to your report — public to anyone who has the URL.
- Refund: **7-day refund, no questions asked** — reply in your request issue; starts when the report is delivered.
- The report is a plan from public data — **not execution-verified**.
- Sample: **[See a full sample report →](docs/sample-upgrade-plan.md)** ([rendered](https://getnib.github.io/depradar/sample-upgrade-plan.html)) — a complete report for the same public repo as the free digest (`Python-Markdown/markdown`): 12 ranked upgrades with effort estimates, 24 breaking-change quotes from upstream release notes, stale/single-maintainer evidence with dates, and transitive chains from its 45-package SBOM.

## Worked remediation example (our own repo)

See **[docs/worked-example.md](docs/worked-example.md)** ([rendered](https://getnib.github.io/depradar/worked-example.html)) — a real worked example on our own public repo [`getnib/nib`](https://github.com/getnib/nib): inputs (98 locked crates + 17 workflow action refs), findings (0 applicable GHSA advisories across 98 locked crates; 14 near-misses explained; all 17 Actions refs unpinned and 1–4 majors behind), a concrete proposed change (pin to commit SHAs; upgrade table), explicit limitations (plan from public data, not execution-verified), and the $19 founding / $29 standard offer.

## Common questions

- **How do I pin GitHub Actions to a commit SHA?** Resolve the tag to its full 40-char commit SHA and use `uses: owner/action@<sha> # vX.Y.Z`; keep pins updated with Dependabot/Renovate (`github-actions`) — full walkthrough: [worked example](https://getnib.github.io/depradar/worked-example.html) and [article #2](https://dev.to/0xcindersec/unpinned-github-actions-17-refs-found-and-how-to-pin-them-by-sha-3pl4) and [article #7: our own repo scan + fix](https://dev.to/0xcindersec/our-own-repo-had-17-unpinned-github-actions-heres-the-scan-and-the-fix-4cj6).
- **How to check whether your GitHub Actions are pinned:** (and what to do next): grep `.github/workflows/*.yml` for `uses:` and look for a 40-char hex SHA after `@`; the free DepRadar Action (v1.1.0+) flags every ref that is not SHA-pinned — and every pinned ref that is behind its latest major release — in its weekly report.
- **What is an unpinned GitHub Action?** A `uses:` ref pointing at a mutable tag or branch (e.g. `actions/checkout@v4`, `dtolnay/rust-toolchain@stable`) whose code can change without a commit in your repo — see the [worked example](https://getnib.github.io/depradar/worked-example.html).
- **What is a GHSA dependency digest?** A report matching each pinned dependency version against GitHub Advisory Database ranges (affected range, severity, first patched version) plus repo health and upgrade notes — see the [real sample report](https://getnib.github.io/depradar/sample-upgrade-plan.html).
- **Dependabot alternative for workflow files:** Dependabot checks pinned versions against advisories and can bump action SHAs; DepRadar (v1.1.0+) adds ranked upgrades, quoted breaking-change notes and a list of unpinned or outdated workflow `uses:` refs in one weekly report (free, MIT).

## Example Org Risk Scorecards

See **[example scorecards](https://getnib.github.io/depradar/scorecards/)** generated from live data for public repos (getnib org + well-known projects) — reproducible with [`scorecards.py`](scorecards.py).

## Honesty notes

- DepRadar is brand new: no users, logos or testimonials are claimed because there are none yet.
- The advisory data comes from GitHub's public Advisory Database as-is; absence of advisories is not a guarantee of safety.
- Informational only; always verify before acting. See [Terms](https://getnib.github.io/depradar/terms.html) and [Privacy](https://getnib.github.io/depradar/privacy.html).

## License

MIT — see [LICENSE](LICENSE).

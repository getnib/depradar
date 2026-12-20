# DepRadar — Privacy Policy

_Last updated: 2026-12-20_

Plain-language summary: we collect almost nothing, and we don't sell data.

- **This website.** The static pages on https://getnib.github.io/depradar/ are served by GitHub Pages. We do not run analytics, ads or tracking scripts, and we load no third-party assets. GitHub may keep standard server logs under its own privacy policy.
- **The GitHub Action.** DepRadar runs inside your own CI. It reads your dependency list and calls `api.github.com` using the token you provide (by default the workflow's `GITHUB_TOKEN`). Nothing is sent to us or to any third party — there is no DepRadar backend.
- **Reports.** `REPORT.md` and `feed.json` are written to your workspace and only go wherever your workflow puts them (artifacts, a commit in your repo).
- **Waitlist and audit requests.** If you open a waitlist or audit-request issue, GitHub publicly shows what you write there (for example an email address, if you include one). We use it only to contact you about DepRadar. You can ask us to delete it by commenting on the issue or opening a new one.
- **Payments.** When paid tiers launch, payment processing will be handled by a third-party provider; card details will never touch our systems or GitHub issues.
- **Contact.** Open an issue at https://github.com/getnib/depradar/issues.

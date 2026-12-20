# DepRadar — Privacy Policy

_Last updated: 2026-12-20_

Plain-language summary: we collect almost nothing, we don't publish your repo, and we don't sell data.

- **This website.** The static pages on https://getnib.github.io/depradar/ are served by GitHub Pages. We do not run analytics, ads or tracking scripts, and we load no third-party assets. GitHub may keep standard server logs under its own privacy policy.
- **The GitHub Action.** DepRadar runs inside your own CI — public or private repo. It reads your dependency list and calls `api.github.com` using the token you provide (by default the workflow's `GITHUB_TOKEN`). Nothing is sent to us or to any third party — there is no DepRadar backend. No code leaves your repo.
- **Reports.** `REPORT.md` and `feed.json` are written to your workspace and only go wherever your workflow puts them (artifacts, a commit in your repo). We never receive them unless you choose to share them .
- **Reservations and notify requests.** A reservation or "notify me" issue is a public GitHub issue: GitHub publicly shows what you write there. We ask only for the public repo URL (`owner/repo`) — never paste manifests, code, private repo names or secrets, and never an email address. We use the issue only to contact you about DepRadar; ask us to delete it by commenting on the issue or opening a new one.
- **What is public and what is not.** Public: this site, and the text of your reservation/notify issue. Reports are delivered as an unlisted link — public to anyone who has the URL. Not public: your repo contents (never sent to us by the Action). Private-repo reports are not offered today.
- **Payments.** When checkout launches, payment processing will be handled by a third-party provider; card details will never touch our systems or GitHub issues.
- **Contact.** Open an issue at https://github.com/getnib/depradar/issues.

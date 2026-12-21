# Sample: Dependency Risk Report & Upgrade Plan — Python-Markdown/markdown (public repo)

**Generated:** 2026-12-20T09:05Z (box UTC) · **Repo:** [Python-Markdown/markdown](https://github.com/Python-Markdown/markdown) · **Scope:** this public repository only · **Method:** public data only, fetched live at generation time.

This is a real sample of what the **$19 founding / $29 standard Dependency Risk Report & Upgrade Plan** buys. It is **not a security audit**: it ranks what to upgrade first, quotes breaking-change notes from the projects' own release notes, and flags maintenance concentration and stale dependencies. Every claim below traces to a public URL fetched at generation time; nothing is estimated, inferred from memory, or fabricated.

## Scope & method

**What was fetched (public endpoints only, 2026-12-20 ~09:05–09:12Z):**

| Source | What it gave us |
|---|---|
| `api.github.com/repos/Python-Markdown/markdown` | 4,263 stars · 33 open issues · BSD-3-Clause · last push `2026-12-14` · not archived · default branch `master` |
| `api.github.com/repos/.../contributors?per_page=100&anon=1` | 100+ listed contributors; top commit author = Waylan Limberg (719, 44% of top-100 commits) |
| `api.github.com/repos/.../dependency-graph/sbom` | SPDX-2.3 SBOM, created `2026-12-20T09:05:41Z`: **45 packages, 67 relationships** (32 PyPI names + 7 GitHub Actions) |
| `api.github.com/repos/.../releases?per_page=10` | Releases 3.11.4 (2026-11-25) back to 3.9.0 (2025-09-04) |
| `api.github.com/advisories?ecosystem=pip&affects=<pkg>` | Run for all 32 PyPI names in the SBOM plus `markdown` itself; each advisory range evaluated against the **installed version in the SBOM** |
| `pypi.org/pypi/<pkg>/json` (32 packages) | Latest version, release dates, `requires_dist`, project URLs |
| `api.github.com/repos/<owner>/<repo>` + `/releases` (30 dep repos + 7 Actions repos) | `pushed_at`, archived flag, open issues, release notes |
| `raw` `pyproject.toml` of the repo | Confirms **no runtime `dependencies`**; direct tooling is pinned in `[project.optional-dependencies]` (`docs` extra pins 8 exact versions) |

**Limits, stated plainly:** SBOM package versions come from GitHub's dependency graph and cover docs/test/CI tooling (the library itself has no runtime dependencies). One SBOM entry, `setuptools`, carries no version, so its patch level is unverifiable from public data — called out below. SBOM transitive edges are **declared** dependencies, not what is actually installed at runtime.

**Headline result:** 23 advisory records exist across 12 packages, and **0 of them match a version currently pinned in this SBOM**. `setuptools` is the one package where that match cannot be checked (no version in the SBOM). The real risk in this repo is not a known CVE — it is **version drift, hard pins, and maintainer concentration**.

## (a) Upgrades in priority order

Risk = drift + maintenance exposure, not "known exploited". **Effort:** S ≤ 1h, M = half day, L = multi-day.

| # | Package | Current (SBOM) | Risk | Recommended target | Effort | Why |
|---|---|---|---|---|---|---|
| 1 | `setuptools` | **no version in SBOM** (build req `>=77.0`) | Medium | Pin `setuptools>=84.1.0` (latest 84.2.1) | S | Only unpinned build dep with an advisory range that cannot be ruled out: GHSA-xmj3-9gf7-h52w affects `>=38.2.2, <84.1.0` (low, published 2026-10-23). Without a version you cannot prove you're patched. |
| 2 | `codecov/codecov-action` (CI) | `3.*.*` | Medium | `v7.1.1` | S | 4 majors behind. v6.0.0: "introduces support for node24 which make cause breaking changes"; v7.0.0: keybase keys migrated to `codecovsecops`. |
| 3 | `actions/checkout` (CI) | `4` / `4.*.*` | Medium | `v7.0.1` | S | 3 majors behind. v4.4.0 / v5.1.0 / v6.1.0 notes: **[BREAKING]** backport of `allow-unsafe-pr-checkout` for `pull_request_target`; v6 moves to Node 24. |
| 4 | `actions/setup-python` (CI) | `4` / `4.*.*` | Medium | `v7.1.0` | S | 3 majors behind. v6.0.0 "Breaking Changes: Upgrade to node 24"; v7.0.0 removes the `pip-install` input. |
| 5 | `pymdown-extensions` | `11.0.2` (hard-pinned) | **High** | `14.0.1` | M | **3 majors behind**; BREAK notes in 12.0, 13.0 and 14.0 (section b). 13.0 requires Python ≥3.11.5 and Python-Markdown ≥3.10.3. Installed 11.0.2 sits one patch above the 11.0.1 fix for HIGH GHSA-gm37-52c6-37mw (ReDoS) — the pin has no floor to absorb a revert. 5 historical advisories. |
| 6 | `justhtml` | `3.11.2` (hard-pinned) | Medium | `3.21.0` | S | 10 minor versions behind inside ~2 months (3.21.0 released 2026-12-13). 11 historical advisories (all patched at ≤1.22.0; none matches 3.11.2), 99% of commits by one maintainer, 0 open issues. High churn on a pinned dep. |
| 7 | `mkdocstrings-python` | `1.16.8` (hard-pinned) | Medium | `2.0.11` | M | Major bump: 2.0.0 "Remove deprecated code for v2"; 2.0.10 "Drop support for Python 3.10". Comes with `griffe` 2.x, so do #7 and #10 together. 91% of commits by pawamoy. |
| 8 | `zensical` | `0.0.62` (hard-pinned) | Medium | `0.1.7` (keep pin exact) | M | Pre-1.0 site generator the repo moved to in 3.11.0. v0.1.0 (2026-11-05) states it "enters **beta for the next three months**" and "closes the major remaining compatibility gaps with MkDocs". 0.x means API churn; pin and review each step. |
| 9 | `python-dateutil` | `2.9.0.post0` (via `ghp-import`) | Medium | `4.0.0` | M | **2 majors** behind. 3.0.0 removed the mutable `dateutil.tz.TZPATHS`; 4.0.0 dropped Python <3.11 and removed the `six` dependency — which also retires `six` from the tree (section d). |
| 10 | `watchdog` | `6.0.0` (via `mkdocs`) | Low–Med | `7.1.1` | S | v7.0.0 breaking: drops Python 3.9/3.10 and changes pattern matching from `path.match()` to `path.full_match()` (`*.py` → `**/*.py`). Only bites if you configure `watch` patterns. |
| 11 | `deepmerge` | `3.0` (via `zensical`) | Low–Med | `4.0.1` | S | v4.0.0 "(fix with breaking changes): Deduplicate incoming values in append_unique"; v3.0 changed `override_if_not_empty` for falsy values. Small blast radius (config merging only). |
| 12 | `mkdocs` + `mkdocs-nature` | `1.6.1` / `0.6` (unpinned in SBOM) | Medium | Retire, or keep pinned + documented | M | Repo release 3.11.0 says: "Switch static site generator for documentation from MkDocs to Zensical". Yet `mkdocs` and `mkdocs-nature` are still direct SBOM deps; `mkdocs/mkdocs` last pushed 2025-10-20 with 182 open issues, no release since 1.6.1; `mkdocs-nature` last release 2023-09-14 (1,193 days). Dead weight in the dependency tree. |
| 13 | Minor/patch refresh | `click` 8.4.2→8.5.1, `coverage` 7.15.4→7.18.0, `griffe`/`griffecli`/`griffelib` 2.2.0→2.4.1, `markupsafe` 3.0.3→3.0.4, `mkdocs-autorefs` 1.4.4→1.4.5, `mkdocstrings` 1.0.6→1.0.8, `packaging` 26.3→26.4, `platformdirs` 4.11.4→4.16.0, `pyyaml` 6.0.3→6.0.5, `tomli` 2.4.1→2.5.0 | Low | Latest in-range | S | 10 minor/patch bumps, none with an advisory matching the installed version. Do them as one sweep after #5–#9. Caveats: `click` 8.5.0 warns it "may include … potentially breaking changes"; `pyyaml` 6.0.4 dropped Python 3.8/3.9 (repo needs ≥3.11, so safe); `griffe` 2.3.x dropped Python 3.10. |

**Already current (no action):** `colorama` 0.4.6, `ghp-import` 2.1.0, `jinja2` 3.1.6, `mdx-gh-links` 0.4, `mergedeep` 1.3.4, `mkdocs-get-deps` 0.2.2, `pathspec` 1.1.1, `pygments` 2.21.0, `pyyaml-env-tag` 1.1, `six` 1.17.0 — plus the repo's own releases (3.11.4 is latest).

**Counts:** 19 of 30 version-pinned PyPI packages are behind latest; 5 are behind by at least one major version (`pymdown-extensions` ×3, `python-dateutil` ×2, `mkdocstrings-python`, `watchdog`, `deepmerge`); 3 of 7 GitHub Actions are ≥3 majors behind. 5 SBOM PyPI entries appear without a version. 0 packages archived.

## (b) Breaking changes — quoted from release notes actually fetched

Nothing here is paraphrased as fact without a source. Quotes are copied from the release bodies retrieved via `api.github.com/repos/<repo>/releases`.

**`pymdown-extensions` (11.0.2 → 14.0.1) — three majors, each with BREAK notes**
- [14.0](https://github.com/facelessuser/pymdown-extensions/releases/tag/14.0) (2026-12-13): "**BREAK**: BetterEm, Caret, Tilde, Mark: When CommonMark punctuation rules are enabled, escaped punctuation is now treated as punctuation, as it is in CommonMark (e.g. `**a\-**b` is no longer bold)." Also: "Caret, Tilde: `punctuation` now defaults to `None`".
- [13.0](https://github.com/facelessuser/pymdown-extensions/releases/tag/13.0) (2026-11-08): "**BREAK**: Arithmatex: Generic mode is now the default mode as the old MathJax script approach has not been supported in MathJax for a long time now." · "**NEW**: Drop Python 3.10 and require Python >= 3.11.5" · "**NEW**: Require at least Python Markdown 3.10.3".
- [12.0](https://github.com/facelessuser/pymdown-extensions/releases/tag/12.0) (2026-09-15): "**BREAK**: BetterEm: Complete rewrite. There may be some subtle differences between legacy behavior and new CommonMark behavior." · "**BREAK**: Tilde, Caret, Mark: Rewritten and now built upon the latest BetterEm logic."
- [11.0.1](https://github.com/facelessuser/pymdown-extensions/releases/tag/11.0.1) (2026-07-02) is the patch for GHSA-gm37-52c6-37mw: "**FIX**: BetterEm: Fix regex pattern inefficiencies." (also Tilde, Caret, MagicLink).

**`mkdocstrings-python` (1.16.8 → 2.0.11)**
- [2.0.0](https://github.com/mkdocstrings/python/releases/tag/2.0.0) (2025-11-27): "### Code Refactoring — Remove deprecated code for v2".
- [2.0.10](https://github.com/mkdocstrings/python/releases/tag/2.0.10) (2026-10-19): "Drop support for Python 3.10".

**`python-dateutil` (2.9.0.post0 → 4.0.0)**
- [4.0.0](https://github.com/dateutil/dateutil/releases/tag/4.0.0) (2026-11-01): "Dropped support for Python versions older than 3.11 and removed the dependency on `six`, along with Python 2 compatibility helpers…".
- [3.0.0](https://github.com/dateutil/dateutil/releases/tag/3.0.0) (2026-10-21): "These replace the mutable `dateutil.tz.TZPATHS` list, which has been removed."

**`watchdog` (6.0.0 → 7.1.1)**
- [v7.0.0](https://github.com/gorakhargosh/watchdog/releases/tag/v7.0.0) (2026-10-31): "Drop support for Python 3.9 and 3.10." · "Changed pattern matching mechanism from using `path.match()` to `path.full_match()`. Users must update patterns to glob-like syntax: e.g., `*.py` to `**/*.py`." · "Added `FileAttribEvent` and `DirAttribEvent` … These events no longer trigger `on_modified()`".

**`deepmerge` (3.0 → 4.0.1)**
- [v4.0.0](https://github.com/toumorokoshi/deepmerge/releases/tag/v4.0.0) (2026-10-25): "(fix with breaking changes): Deduplicate incoming values in append_unique".
- [v3.0](https://github.com/toumorokoshi/deepmerge/releases/tag/v3.0) (2026-08-17): "override_if_not_empty should not skip falsy primitives (0, False, 0.0) … (considered a breaking change…)".

**`zensical` (0.0.62 → 0.1.7)**
- [v0.1.0](https://github.com/zensical/zensical/releases/tag/v0.1.0) (2026-11-05): "With 0.1.0, Zensical enters **beta for the next three months**." · "This release closes the major remaining compatibility gaps with MkDocs, including support for many of its most widely used plugins."

**GitHub Actions majors**
- [codecov/codecov-action v6.0.0](https://github.com/codecov/codecov-action/releases/tag/v6.0.0) (2026-03-26): "This version introduces support for node24 which make cause breaking changes for systems that do not currently support node24." · [v7.0.0](https://github.com/codecov/codecov-action/releases/tag/v7.0.0) (2026-06-07): "Due to migration issues with keybase, we are unable to update our keys under the `codecovsecurity` account. We have deleted the account and are using `codecovsecops`…".
- [actions/checkout v4.4.0](https://github.com/actions/checkout/releases/tag/v4.4.0) (backport also in v5.1.0/v6.1.0): "**[BREAKING]** backport `allow-unsafe-pr-checkout` to v4" — relevant only to `pull_request_target`/`workflow_run` jobs. [v7.0.0](https://github.com/actions/checkout/releases/tag/v7.0.0): "block checking out fork pr for pull_request_target and workflow_run".
- [actions/setup-python v6.0.0](https://github.com/actions/setup-python/releases/tag/v6.0.0) (2025-09-04): "### Breaking Changes — Upgrade to node 24". [v7.0.0](https://github.com/actions/setup-python/releases/tag/v7.0.0) (2026-07-20): "Remove the pip-install input".

**The repo itself, `Python-Markdown/markdown` 3.11.0** — [release notes](https://github.com/Python-Markdown/markdown/releases/tag/3.11.0) (2026-09-25): "Officially support Python 3.15 and drop support for Python 3.10" · "Switch static site generator for documentation from MkDocs to Zensical".

**`click` 8.5.0** — [release notes](https://github.com/pallets/click/releases/tag/8.5.0) (2026-08-27): "A feature release may include new features, remove previously deprecated code, add new deprecation, or introduce potentially breaking changes."

**Found nothing:** no breaking-change note was found in the fetched notes for `justhtml` v3.12–v3.21, `mkdocstrings` 1.0.7/1.0.8, `mkdocs-autorefs` 1.4.5, `markupsafe` 3.0.4, `packaging` 26.4, `platformdirs` 4.16.0, `tomli` 2.5.0, `pypa/gh-action-pypi-publish` 1.14.x, `ncipollo/release-action` v1.21.0 or `mindsers/changelog-reader-action` v2.4.0. `pyyaml` 6.0.4 notes only: "Dropped support for EoL Python 3.8, 3.9." (repo requires ≥3.11). Absence of a note is not proof of compatibility — it means the upstream release notes did not state one.

## (c) Abandoned, single-maintainer and stale dependencies

No dependency repo is archived (all 30 checked, `archived=false`). What follows is measured, with dates.

**Stale releases** (latest release date vs generated-at 2026-12-20):

| Package | Latest | Last release | Age | Repo last push | Open issues | Note |
|---|---|---|---|---|---|---|
| `mergedeep` | 1.3.4 | 2021-02-05 | 2,144 d | 2024-04-02 | 14 | 3 contributors; clarketm 95% of top-100 commits. Pulled in by `mkdocs` and `mkdocs-get-deps`. |
| `ghp-import` | 2.1.0 | 2022-05-02 | 1,693 d | 2024-02-08 | 6 | 22 contributors, davisp 50%. Source of the `python-dateutil` → `six` chain. |
| `colorama` | 0.4.6 | 2022-10-25 | 1,517 d | 2026-05-13 | 155 | Reachable over 4+ paths (see d). |
| `mdx-gh-links` | 0.4 | 2023-12-22 | 1,094 d | 2025-09-04 | 0 | Direct `docs` dep. Repo `Python-Markdown/github-links`: 15 stars, 5 contributors, waylan 81%. |
| `mkdocs-nature` | 0.6 | 2023-09-14 | 1,193 d | — | — | Direct SBOM dep. **PyPI metadata lists no repository URL**, so upstream activity cannot be verified from public data. |
| `six` | 1.17.0 | 2024-12-04 | 746 d | 2026-02-23 | 116 | Transitive only; disappears when `python-dateutil` reaches 4.0.0. |
| `jinja2` | 3.1.6 | 2025-03-05 | 655 d | 2025-06-14 | 105 | Latest; 10 historical advisories, newest patched at 3.1.6. |
| `mkdocs` | 1.6.1 | 2024-08-30 (GH tag) / 2026-09-15 (PyPI upload) | — | 2025-10-20 | 182 | No release tag newer than 1.6.1; superseded in this repo by Zensical. |

**Single-maintainer concentration** (top-1 share of commits among up to 100 listed contributors, `anon=1`):

| Package | Top contributor | Share | Contributors listed | Risk read |
|---|---|---|---|---|
| `justhtml` | EmilStenstrom | 99% (2,068) | 15 | Direct pinned dep, fastest-moving project in the tree. |
| `mergedeep` | clarketm | 95% | 3 | Effectively one person, no release in ~6 years. |
| `griffe` | pawamoy | 93% (1,345) | 60 | One person also maintains mkdocstrings (80%), mkdocstrings-python (91%), mkdocs-autorefs (89%) — **4 packages, 1 maintainer**. |
| `coverage` | nedbat | 93% (7,148) | 100 | Mature, high volume, but one person. |
| `mkdocstrings-python` | pawamoy | 91% | 33 | See above. |
| `mkdocs-autorefs` | pawamoy | 89% | 9 | See above. |
| `pathspec` | cpburnz | 82% | 71 | Latest release; reached via `mkdocs`. |
| `mdx-gh-links` | waylan | 81% | 5 | Same maintainer as Python-Markdown itself. |
| `mkdocstrings` | pawamoy | 80% | 56 | See above. |
| `six` | benjaminp | 72% | 68 | Retired by dateutil 4.0.0. |
| `zensical` | squidfunk | 70% | 24 | Pre-1.0; team includes pawamoy (193 commits). |
| `python-dateutil` | pganssle | 69% | 100 | 535 open issues. |
| `pymdown-extensions` | facelessuser | 67% | 74 | Hard-pinned direct dep, 3 majors behind. |
| `deepmerge` | toumorokoshi | 65% | 21 | Transitive via zensical. |
| `pyyaml-env-tag` | waylan | 100% | **1** | Literally a one-contributor package (11 commits); last push 2025-05-13. |
| `mkdocs-get-deps` | oprypin | 100% (10) | **1** | One-contributor package; repo 3 stars, last push 2024-02-11. |

**Repo itself:** not abandoned — 4,263 stars, 33 open issues, 10 releases fetched (3.11.4 on 2026-11-25, 8 of them published in 2026), last push 2026-12-14, active maintainers Waylan Limberg + Isaac Muse in `pyproject.toml` (`maintainers`). Top commit author accounts for 44% of top-100 commits.

## (d) Transitive exposure (from the public SBOM)

SBOM available: `GET /repos/Python-Markdown/markdown/dependency-graph/sbom` returned SPDX-2.3 with **45 packages / 67 DEPENDS_ON relationships** (created 2026-12-20T09:05:41Z). The library has **no runtime dependencies** (`pyproject.toml` has no `[project] dependencies`), so everything below is documentation, test and CI tooling — the practical blast radius of a bad upgrade is "docs build breaks", not "production breaks". That is itself a finding: this is a low-runtime-risk repo, so the plan optimises for build reproducibility and maintenance risk.

**Declared direct deps** (`pyproject.toml [project.optional-dependencies]`): `docs` pins 8 exact versions (`zensical==0.0.62`, `mdx_gh_links==0.4`, `mkdocstrings==1.0.6`, `mkdocstrings-python==1.16.8`, `pygments==2.21.0`, `pymdown-extensions==11.0.2`, `justhtml==3.11.2`, `ghp-import==2.1.0`); `testing` adds `coverage`, `pyyaml`; build-system requires `setuptools>=77.0`. Plus 7 GitHub Actions references.

**Chains worth knowing** (from SBOM `DEPENDS_ON` edges; `A -> B` = A depends on B):

- `ghp-import -> python-dateutil 2.9.0.post0 -> six 1.17.0` — the only 2-hop chain to a dated dep; upgrading `python-dateutil` to 4.0.0 removes `six` entirely.
- `mkdocs 1.6.1` is the fan-out hub: `mkdocs -> click`, `colorama`, `ghp-import`, `jinja2`, `markupsafe`, `mergedeep`, `mkdocs-get-deps`, `packaging`, `pathspec`, `pyyaml`, `pyyaml-env-tag`, `watchdog`. It is reached from `mkdocstrings -> mkdocs` and `mkdocs-autorefs -> mkdocs`, so retiring MkDocs (finding #12) removes ~12 packages in one move.
- `zensical 0.0.62 -> deepmerge 3.0, tomli 2.4.1, click 8.4.2, pyyaml 6.0.3, pymdown-extensions 11.0.2, jinja2, pygments`.
- `mkdocstrings-python -> griffe 2.2.0 -> griffecli 2.2.0 -> colorama 0.4.6`; and `mkdocstrings-python -> mkdocstrings -> ... -> mkdocs`.
- `pymdown-extensions` is reached from three direct deps (`mkdocstrings`, `zensical`, and itself) → **highest fan-in of any pinned package** (finding #5).
- `colorama 0.4.6` is reached over 4+ distinct paths (`mkdocs -> click -> colorama`, `mkdocs -> colorama`, `griffe -> griffecli -> colorama`) while its last release was 2022-10-25 — harmless, but it propagates.
- `watchdog 6.0.0` (major behind) is 3 hops deep: `mkdocstrings-python -> mkdocstrings -> mkdocs -> watchdog`.
- `mergedeep 1.3.4` (2,144 days stale) arrives twice: `mkdocs -> mergedeep` and `mkdocs -> mkdocs-get-deps -> mergedeep`.

Five SBOM PyPI entries appear **without a version** (`mkdocstrings`, `setuptools`, `mdx-gh-links`, `mkdocs`, `mkdocs-nature`) — treat those as unpinned until proven otherwise.

## (e) What the paid report adds vs the free digest

The free teaser (`docs/sample-report.md`, same repo, same data source) is a flat auto-generated list: "13 packages/repos checked · 23 advisories found (high: 10, medium: 8, low: 5)". It cannot tell you which of those 23 matter. For this repo, most do not.

| | Free digest | This paid report |
|---|---|---|
| Advisories | 23 rows, sorted by severity | Same 23 records, **each evaluated against the pinned version**: 0 match; `setuptools` flagged as unverifiable |
| E.g. `mkdocs` GHSA-qh9q-34h6-hcv9 (HIGH) | Listed as HIGH | Range is `= 1.2.2`; installed 1.6.1 → not affected |
| E.g. `setuptools` GHSA-27x4-j476-jp5f (HIGH, CVE-2013-1633) | Listed as HIGH | Range `< 0.7`; a 2013 record, not actionable |
| Ranking | Severity order | 12 ranked upgrades with effort S/M/L and the specific pin to change |
| Breaking changes | none | 24 quoted snippets from the release notes of 11 upstream projects, each with a URL |
| Abandoned / single-maintainer | repo-level "flags: ok" | Staleness table with day counts + maintainer-share table + one-contributor packages |
| Transitive exposure | not shown | 45-package SBOM, fan-out/fan-in chains, retirement plan |
| Recommendation | — | Do #1–#4 this week (CI + pin hygiene, ~2h), #5–#9 as one docs-tooling PR, #12 to delete MkDocs from the tree |

## (f) Buy a report for your repo

**→ [Buy a Dependency Risk Report & Upgrade Plan — $19 founding one-time for the first 25 reports (standard $29)](https://buy.stripe.com/7sY7sL5oX38GbdB6CxfrW00)** — checkout is live ([standard $29 report](https://buy.stripe.com/14A3cv7x56kSgxV8KFfrW01)). Payments are processed by AgentSteer, Inc. (card statement shows AGENTSTEER). 7-day full refund, no questions asked, starting when your report is delivered. Scope today: **public repos only** — checkout asks only for your repo URL (`owner/repo`); the paid report uses only your repo's public dependency data (SBOM, advisory database, release notes) — never a manifest, secret or source file. Delivery within 24h: unlisted link (public to anyone who has the URL). Prefer to ask first? [Open an issue](https://github.com/getnib/depradar/issues/new?template=audit-request.yml&title=Report+request) and we reply within 1 business day. Not a security audit — a prioritisation and upgrade plan from public data; not execution-verified.

---

Generated by DepRadar — public data only. Not a security audit.

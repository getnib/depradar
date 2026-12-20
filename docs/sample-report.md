# DepRadar report

> Weekly dependency risk, security-advisory and release digest. Generated from live `api.github.com` data at 2026-12-20T08:48:12Z.

**Summary:** 13 packages/repos checked · 23 advisories found (high: 10, medium: 8, low: 5) · 0 errors

## Security advisories

| Package | Ecosystem | Severity | Advisory | Summary | Published | Fixed version |
|---|---|---|---|---|---|---|
| `justhtml` | pip | **HIGH** | [GHSA-892m-gcq8-2468](https://github.com/advisories/GHSA-892m-gcq8-2468) | Duplicate Advisory: Uncontrolled recursion DoS in JustHTML() via deeply nested HTML | 2026-08-23 | none published yet |
| `pymdown-extensions` | pip | **HIGH** | [GHSA-gm37-52c6-37mw](https://github.com/advisories/GHSA-gm37-52c6-37mw) / CVE-2026-67422 | pymdown-extensions: exponential-backtracking ReDoS in caret, tilde, betterem, and magiclink inline processors | 2026-08-07 | `11.0.1` |
| `justhtml` | pip | **HIGH** | [GHSA-5vp3-3cg6-2rq3](https://github.com/advisories/GHSA-5vp3-3cg6-2rq3) | JustHTML is vulnerable to XSS via code fence breakout in <pre> content | 2026-03-24 | `1.13.0` |
| `justhtml` | pip | **HIGH** | [GHSA-v7cf-c9rm-wm3j](https://github.com/advisories/GHSA-v7cf-c9rm-wm3j) / CVE-2026-9769 | Uncontrolled recursion DoS in JustHTML() via deeply nested HTML | 2026-03-17 | `1.10.0` |
| `setuptools` | pip | **HIGH** | [GHSA-5rjg-fvgr-3xxf](https://github.com/advisories/GHSA-5rjg-fvgr-3xxf) / CVE-2025-47273 | setuptools has a path traversal vulnerability in PackageIndex.download that leads to Arbitrary File Write | 2025-05-19 | `78.1.1` |
| `setuptools` | pip | **HIGH** | [GHSA-cx63-2mw6-8hw5](https://github.com/advisories/GHSA-cx63-2mw6-8hw5) / CVE-2024-6345 | setuptools vulnerable to Command Injection via package URL | 2024-07-15 | `70.0.0` |
| `pymdown-extensions` | pip | **HIGH** | [GHSA-jh85-wwv9-24hv](https://github.com/advisories/GHSA-jh85-wwv9-24hv) / CVE-2023-32309 | Any file can be included with the pymdown-snippets extension | 2023-05-15 | `10.0` |
| `setuptools` | pip | **HIGH** | [GHSA-r9hx-vwmv-q579](https://github.com/advisories/GHSA-r9hx-vwmv-q579) / CVE-2022-40897 | pypa/setuptools vulnerable to Regular Expression Denial of Service (ReDoS) | 2022-12-23 | `65.5.1` |
| `setuptools` | pip | **HIGH** | [GHSA-27x4-j476-jp5f](https://github.com/advisories/GHSA-27x4-j476-jp5f) / CVE-2013-1633 | Setuptools vulnerable to Man-in-the-middle attacks | 2022-05-17 | `0.7` |
| `mkdocs` | pip | **HIGH** | [GHSA-qh9q-34h6-hcv9](https://github.com/advisories/GHSA-qh9q-34h6-hcv9) / CVE-2021-40978 | Directory traversal in mkdocs | 2021-10-12 | `1.2.3` |
| `pymdown-extensions` | pip | medium | [GHSA-9xwg-3r6f-jcx2](https://github.com/advisories/GHSA-9xwg-3r6f-jcx2) / CVE-2026-61632 | PyMdown Extensions: Path traversal in the b64 extension lets <img src> read files outside base_path | 2026-07-24 | `11.0.0` |
| `setuptools` | pip | medium | [GHSA-h35f-9h28-mq5c](https://github.com/advisories/GHSA-h35f-9h28-mq5c) / CVE-2026-59890 | setuptools: MANIFEST.in exclusion bypass in sdist via Unicode normalization collision (NFC/NFD) on macOS APFS… | 2026-07-21 | `83.0.0` |
| `justhtml` | pip | medium | [GHSA-jf6w-2mvx-633j](https://github.com/advisories/GHSA-jf6w-2mvx-633j) | justhtml: to_markdown() code-span blank-line breakout enables XSS | 2026-06-25 | `1.22.0` |
| `pymdown-extensions` | pip | medium | [GHSA-62q4-447f-wv8h](https://github.com/advisories/GHSA-62q4-447f-wv8h) / CVE-2026-46338 | Regression in pymdownx.snippets reintroduces sibling-prefix path traversal bypass despite restrict_base_path | 2026-05-19 | `10.21.3` |
| `justhtml` | pip | medium | [GHSA-vrx2-77f2-ww34](https://github.com/advisories/GHSA-vrx2-77f2-ww34) | justhtml has sanitization bypass in custom policies and programmatic DOM | 2026-04-22 | `1.17.0` |
| `justhtml` | pip | medium | [GHSA-c9vm-hv86-f23r](https://github.com/advisories/GHSA-c9vm-hv86-f23r) | justhtml includes multiple security fixes | 2026-04-10 | `1.15.0` |
| `justhtml` | pip | medium | [GHSA-3rcm-vjrc-p45j](https://github.com/advisories/GHSA-3rcm-vjrc-p45j) | JustHTML has a Sanitizer Bypass (in Markdown) | 2026-03-18 | `1.12.0` |
| `justhtml` | pip | medium | [GHSA-qvc2-mg72-jjhx](https://github.com/advisories/GHSA-qvc2-mg72-jjhx) | JustHTML Affected by Mutation XSS via Literal Text Serialization in Raw Text Elements (style/script) | 2026-03-18 | `1.12.0` |
| `setuptools` | pip | low | [GHSA-xmj3-9gf7-h52w](https://github.com/advisories/GHSA-xmj3-9gf7-h52w) | setuptools: Windows path escape via namespace_packages.txt during legacy wheel installation  Description | 2026-10-23 | `84.1.0` |
| `justhtml` | pip | low | [GHSA-r8cj-3554-33mr](https://github.com/advisories/GHSA-r8cj-3554-33mr) | justhtml introduces denial-of-service hardening | 2026-05-08 | `1.18.0` |
| `justhtml` | pip | low | [GHSA-4p64-v8f5-r2gx](https://github.com/advisories/GHSA-4p64-v8f5-r2gx) | Multiple security fixes in justhtml | 2026-04-14 | `1.16.0` |
| `justhtml` | pip | low | [GHSA-r758-8hxw-4845](https://github.com/advisories/GHSA-r758-8hxw-4845) | justhtml: Mutation XSS with custom foreign-namespace sanitization policies | 2026-04-08 | `1.14.0` |
| `pymdown-extensions` | pip | low | [GHSA-r6h4-mm7h-8pmq](https://github.com/advisories/GHSA-r6h4-mm7h-8pmq) / CVE-2025-68142 | PyMdown Extensions has a ReDOS bug in its Figure Capture extension | 2025-12-16 | `10.16.1` |

## Repository health

| Repo | Stars | Open issues | Archived | Last push | Latest release | Flags |
|---|---|---|---|---|---|---|
| [Python-Markdown/markdown](https://github.com/Python-Markdown/markdown) | 4263 | 33 | no | 2026-12-14 | [3.11.4](https://github.com/Python-Markdown/markdown/releases/tag/3.11.4) 2026-11-25 | ok |

## Packages checked

`pip:mkdocstrings`, `pip:setuptools`, `pip:mdx-gh-links`, `pip:mkdocs`, `pip:mkdocs-nature`, `pip:ghp-import`, `pip:tomli`, `pip:griffelib`, `pip:click`, `pip:pymdown-extensions`, `pip:justhtml`, `pip:pathspec`

---
*Generated by [DepRadar](https://github.com/getnib/depradar) — free GitHub Action, weekly dependency risk digest — from public GitHub data. Informational only; always verify advisories before acting. Raw data: `feed.json`.*

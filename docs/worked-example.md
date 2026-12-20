# Worked example: dependency risk & remediation plan for our own repo (`getnib/nib`)

**Generated:** 2026-12-20T10:50Z (box UTC) · **Repo:** [getnib/nib](https://github.com/getnib/nib) (public, MIT) at commit [`74460fd`](https://github.com/getnib/nib/commit/74460fdd57cd17ea766bdda310e9977e82893800) (`v0.3.2`) · **Scope:** this public repository only · **Method:** public `api.github.com` data only, fetched live at generation time.

This is a real worked example of what the **Dependency Risk Report & Upgrade Plan** buys — run on our own flagship repository, with the warts shown. It is **not a security audit**: it is a prioritisation and upgrade plan built from public data. Every claim below traces to a public URL fetched at generation time; nothing is estimated or fabricated. The proposed change is a **plan from public data — not execution-verified** (we did not apply it or run CI; see Limitations).

## 1. Inputs

| Input | Value | Source |
|---|---|---|
| Repository | `getnib/nib` (public, MIT) | https://github.com/getnib/nib |
| Commit examined | `74460fdd57cd17ea766bdda310e9977e82893800` (main, 2026-12-20T09:07:45Z) | GitHub API `/repos/getnib/nib/commits/main` |
| Locked dependency graph | `Cargo.lock`: **98 package entries**, **94 unique crates**, 12 direct dependencies in `Cargo.toml` | https://raw.githubusercontent.com/getnib/nib/main/Cargo.lock |
| Advisory source | GitHub Advisory Database (GHSA), ecosystem `rust`, one `affects=<crate>@<version>` query per locked crate (98 queries) plus 94 name-level queries | `https://api.github.com/advisories?ecosystem=rust&affects=<name>@<version>` |
| CI/build dependencies | `.github/workflows/ci.yml`, `pages.yml`, `release.yml`: **17 `uses:` references** to **8 distinct GitHub Actions** | https://github.com/getnib/nib/tree/main/.github/workflows |
| Upstream action releases | `releases/latest` per action repo, fetched 2026-12-20T10:48Z | `https://api.github.com/repos/<owner>/<action>/releases/latest` |
| Data collected at | 2026-12-20T10:45–10:49Z | — |

## 2. What the scan found

### 2a. Crate advisories: 0 applicable matches (with 14 near-misses to explain)

Across **98 locked crate versions**, the GHSA `rust` advisory query returned **0 advisories that apply to the locked versions** (every returned range was evaluated against the locked version both by the API `affects=<name>@<version>` filter and by a local semver range check — 0 matches, 0 unparseable ranges).

That is not because the database is empty: **14 of the 94 crate names have 32 advisory records in GHSA** (5 critical, 7 high, 13 medium, 7 low across the records). Every one of them has a vulnerable range that the locked version is *already past*. This is why a raw advisory count is misleading and why each record must be checked against the pinned version:

| Crate | Locked version | Advisory | Severity | Vulnerable range | First patched | Applies? |
|---|---|---|---|---|---|---|
| `rustix` | 0.38.44 | [GHSA-c827-hfw6-qwvm](https://github.com/advisories/GHSA-c827-hfw6-qwvm) | medium | `>= 0.38.0, < 0.38.19` | 0.38.19 | no — locked is newer |
| `rustls` | 0.23.48 | [GHSA-c8m5-c952-6cm4](https://github.com/advisories/GHSA-c8m5-c952-6cm4) | medium | `< 0.23.46` | 0.23.46 | no — locked is newer |
| `rustls-webpki` | 0.103.17 | [GHSA-82j2-j2ch-gfr8](https://github.com/advisories/GHSA-82j2-j2ch-gfr8) | high | `< 0.103.13` | 0.103.13 | no — locked is newer |
| `smallvec` | 1.16.6 | [GHSA-43w2-9j62-hq99](https://github.com/advisories/GHSA-43w2-9j62-hq99) | critical | `>= 1.0.0, < 1.6.1` | 1.6.1 | no — 1.16.6 > 1.6.1 |
| `base64` | 0.22.1 | [GHSA-x67x-vg9m-65c3](https://github.com/advisories/GHSA-x67x-vg9m-65c3) | critical | `< 0.5.2` | 0.5.2 | no — locked is newer |
| `idna` | 1.1.0 | [GHSA-h97m-ww89-6jmq](https://github.com/advisories/GHSA-h97m-ww89-6jmq) | medium | `< 1.0.0` | 1.0.0 | no — locked is newer |
| `nix` | 0.26.4, 0.32.0 | [GHSA-wgrg-5h56-jg27](https://github.com/advisories/GHSA-wgrg-5h56-jg27) | high | `>= 0.16.0, < 0.22.2` (several bands) | 0.20.2 / 0.21.2 / 0.22.2 | no — locked is newer |
| `ring` | 0.17.14 | [GHSA-c86p-w88r-qvqr](https://github.com/advisories/GHSA-c86p-w88r-qvqr) | medium | `< 0.17.13` | 0.17.13 | no — locked is newer |
| `once_cell` | 1.21.4 | [GHSA-7j44-fv4x-79g9](https://github.com/advisories/GHSA-7j44-fv4x-79g9) | high | `>= 0.2.5, < 1.0.1` | 1.0.1 | no — locked is newer |
| `zerovec` | 0.11.9 | [GHSA-xrv3-jmcp-374j](https://github.com/advisories/GHSA-xrv3-jmcp-374j) | medium | `>= 0.10.0, < 0.10.4` | 0.10.4 | no — locked is newer |
| `untrusted` | 0.9.0 | [GHSA-wq8f-46ww-6c2h](https://github.com/advisories/GHSA-wq8f-46ww-6c2h) | high | `< 0.6.2` | 0.6.2 | no — locked is newer |
| `zlib-rs` | 0.6.9 | [GHSA-j3px-q95c-9683](https://github.com/advisories/GHSA-j3px-q95c-9683) | medium | `<= 0.3.1` | 0.4.0 | no — locked is newer |

*(Full set: the other two names in the 14 are `shlex` 2.0.1 vs `< 1.3.0` and `zerovec-derive` 0.11.7 vs `< 0.10.3`, both already newer than the patched version. Crate versions are the entries in `Cargo.lock` at the commit above.)*

### 2b. Real actionable risk: build-time dependencies (GitHub Actions) are unpinned AND 3–4 majors behind

The crate graph is clean today, but the repo's **CI/build dependencies** carry a concrete, fixable risk:

- All **17 `uses:` references** across the 3 workflows point at **mutable tags or a moving branch**, not immutable commit SHAs. A tag like `v4` can be re-pointed upstream; `dtolnay/rust-toolchain@stable` is a **branch**, which moves on every upstream push.
- Every action is also **several major versions behind** its current release:

| Action | Refs in our 3 workflows | Currently pinned | Latest release (2026-12-20) | Majors behind |
|---|---|---|---|---|
| `actions/checkout` | 6 (`ci.yml`, `pages.yml`, `release.yml` ×4) | `v4` (mutable tag) | `v7.0.1` (2026-07-20) | 3 |
| `actions/upload-artifact` | 2 (`release.yml`) | `v4` (mutable tag) | `v7.0.2` (2026-10-07) | 3 |
| `actions/download-artifact` | 1 (`release.yml`) | `v4` (mutable tag) | `v8.0.2` (2026-10-07) | 4 |
| `actions/configure-pages` | 1 (`pages.yml`) | `v5` (mutable tag) | `v6.0.0` (2026-03-25) | 1 |
| `actions/upload-pages-artifact` | 1 (`pages.yml`) | `v3` (mutable tag) | `v5.0.1` (2026-12-17) | 2 |
| `actions/deploy-pages` | 1 (`pages.yml`) | `v4` (mutable tag) | `v5.0.1` (2026-09-01) | 1 |
| `Swatinem/rust-cache` | 1 (`ci.yml`) | `v2` (mutable tag) | `v2.9.3` (2026-10-20) | same major; tag floats within v2 |
| `dtolnay/rust-toolchain` | 4 (`ci.yml`, `release.yml` ×3) | `stable` (**branch ref**) | latest release `v1` (2022-07-15); `stable` is a moving branch | n/a — never immutable |

### 2c. Lockfile hygiene (non-security, low priority)

Four crate names appear twice at different versions in `Cargo.lock` — `bitflags` (1.3.2 + 2.13.2), `nix` (0.26.4 + 0.32.0), `webpki-roots` (0.26.11 + 1.0.12), `windows-sys` (0.52.0 + 0.61.2). Duplicate versions inflate build time and binary size; deduplicating needs a `cargo update` that we did not run (see Limitations).

## 3. Proposed change (a plan — NOT applied by this example)

**Step 1 — zero-behaviour-change hardening: pin every `uses:` to the commit SHA it resolves to today** (keep the tag as a comment so upgrades stay explicit). SHAs resolved via the GitHub API on 2026-12-20T10:48Z:

| Ref | Pin to full commit SHA |
|---|---|
| `actions/checkout@v4` | `11d5960a326750d5838078e36cf38b85af677262` |
| `actions/upload-artifact@v4` | `ea165f8d65b6e75b540449e92b4886f43607fa02` |
| `actions/download-artifact@v4` | `d3f86a106a0bac45b974a628896c90dbdf5c8093` |
| `actions/configure-pages@v5` | `983d7736d9b0ae728b81ab479565c72886d7745b` |
| `actions/upload-pages-artifact@v3` | `56afc609e74202658d3ffba0e8f6dda462b719fa` |
| `actions/deploy-pages@v4` | `d6db90164ac5ed86f2b6aed7e0febac5b3c0c03e` |
| `Swatinem/rust-cache@v2` | `d1527c8f67ef9af357290475d4af4b0fab8f12e0` |
| `dtolnay/rust-toolchain@stable` | `e3de266d830a87de7ef0d2a8fd0427848d6e58f1` (branch head today — pin it, review on upgrade) |

Example diff for `.github/workflows/ci.yml`:

> `- uses: actions/checkout@v4` → `+ uses: actions/checkout@11d5960a326750d5838078e36cf38b85af677262 # v4`
>
> `- uses: dtolnay/rust-toolchain@stable` → `+ uses: dtolnay/rust-toolchain@e3de266d830a87de7ef0d2a8fd0427848d6e58f1 # stable`
>
> `- uses: Swatinem/rust-cache@v2` → `+ uses: Swatinem/rust-cache@d1527c8f67ef9af357290475d4af4b0fab8f12e0 # v2.9.3`

**Step 2 — upgrade majors deliberately, one PR per action, reading each release's breaking-change notes first.** Latest major pins resolved the same day:

| Action | Upgrade to | Commit SHA for the latest release |
|---|---|---|
| `actions/checkout` | `v7.0.1` | `3d3c42e5aac5ba805825da76410c181273ba90b1` |
| `actions/upload-artifact` | `v7.0.2` | `cf430e030ddbb5b0abf93d22962f4752f3646cd9` |
| `actions/download-artifact` | `v8.0.2` | `9000827ccba6bdab643e8b6fd33ac0654aef8333` |
| `actions/configure-pages` | `v6.0.0` | `45bfe0192ca1faeb007ade9deae92b16b8254a0d` |
| `actions/upload-pages-artifact` | `v5.0.1` | `184611a949513b20f61dfa428290541c8711cfdf` |
| `actions/deploy-pages` | `v5.0.1` | `368f82528645a54fb793d4d04e342629a3f51346` |
| `Swatinem/rust-cache` | `v2.9.3` | `d1527c8f67ef9af357290475d4af4b0fab8f12e0` |

**Step 3 — verify after applying:** re-run `ci.yml` (build, clippy, tests), confirm `pages.yml` still publishes, confirm `release.yml` still produces the 6 platform archives + `SHA256SUMS.txt`, and re-run the advisory scan. Then revisit the duplicate crates (`nix`, `webpki-roots`, `bitflags`, `windows-sys`) with `cargo update` in a separate PR.

## 4. Limitations

- **Not a security audit.** Only GitHub's Advisory Database (GHSA) was queried. RustSec advisories not mirrored to GHSA, unmaintained/yanked crates, licence risk and logic bugs are out of scope. **Zero matching advisories does not mean the code is safe.**
- **Snapshot in time.** Advisory data, upstream action releases and ref SHAs were fetched on 2026-12-20T10:45–10:49Z and change over time; re-check before acting.
- **Plan only — not execution-verified.** The diff in section 3 was **not applied** to `getnib/nib`: this environment has no `cargo`/`rustc` toolchain, so nothing was built or tested, and CI was not re-run. Major-version bumps (e.g. artifact actions v4 → v7/v8, pages actions v3/v4 → v5/v6) may require workflow input/output changes; treat step 2 as review-required work, not a paste-in patch.
- **Pinning a SHA is not a guarantee.** It stops a tag from being silently re-pointed, but it does not vet the commit itself or the action's transitive dependencies. The SHAs above are where the tags pointed on 2026-12-20; re-resolve independently before use.
- **Inputs for this example are public only.** No private code, manifests or secrets were needed or used; inputs are the public `Cargo.toml`, `Cargo.lock` and workflow YAML at the commit above. (The offer itself works for private repos — see section 5.)
- **Delivered to you as a plan, within 24h.** For a public repo: an unlisted link (unlisted means public to anyone who has the URL). For a private repo: an email link once checkout is live — until then we reply in your issue with a private delivery option. Price: **$19 one-time founding price for the first 25 reservations, $29 standard one-time after**; 7-day refund, no questions asked (starts when your report is delivered).

## 5. Reserve a report for your repo

**→ [Reserve a Dependency Risk Report & Upgrade Plan — $19 founding one-time for the first 25 reservations (standard $29)](https://github.com/getnib/depradar/issues/new?template=audit-request.yml&title=Report+request)** — *Reservation only — no payment is taken today.* **Works for public and private repos**: the form asks only for your repo URL. The free Action runs inside your own CI with your own `GITHUB_TOKEN`, so no code leaves your repo; the paid report uses only your repo's dependency data (public SBOM, or the `REPORT.md` the Action generates in your private repo — never a manifest, secret or source file). Delivery within 24h: public repo → unlisted link (public to anyone who has the URL); private repo → email link once checkout is live (until then we reply in the issue with a private delivery option). We reply within 1 business day; you pay only when checkout opens; 7-day refund starts when your report is delivered. Not a security audit — a prioritisation and upgrade plan from public data; the plan is not execution-verified.

## 6. Reproduce this scan

- Crate advisory check (per locked crate): `GET https://api.github.com/advisories?ecosystem=rust&affects=<crate>%40<version>`
- Locked graph: `GET https://raw.githubusercontent.com/getnib/nib/main/Cargo.lock`
- Action refs in use: `GET https://api.github.com/repos/getnib/nib/contents/.github/workflows/<file>`
- Action latest releases: `GET https://api.github.com/repos/<owner>/<action>/releases/latest`
- Tag → commit SHA: `GET https://api.github.com/repos/<owner>/<action>/git/ref/tags/<tag>` (dereference annotated tags via `/git/tags/<sha>`)

*Free DepRadar Action covers GHSA advisories for pip/npm and repo health today; Rust crate ranges in this example were evaluated with the same public GHSA endpoint. See the [sample report for Python-Markdown/markdown](sample-upgrade-plan.html) for a full second example.*

# Reservation records (durable)

Durable, versioned store of reservations for the **Dependency Risk Report & Upgrade Plan**
($19 founding price, planned $29 one-time; reservation only — no payment is taken today).

Submitted through the GitHub issue form (`.github/ISSUE_TEMPLATE/audit-request.yml`) and recorded
automatically by `.github/workflows/reservation-intake.yml` → `scripts/record_reservation.py`.
Every change is a git commit, so the record survives worker/box restarts and can be audited in history.

## Layout

- `reservations/index.json` — **real** reservations only: `count` + one entry per reserved repo (`repo`, `slug`, `issue_number`, `issue_url`, `author`, `reserved_at`).
- `reservations/<owner__repo>.json` — one durable record per reserved repo (normalized lowercase slug). First valid reservation for a repo wins.
- `reservations/duplicates/<slug>-issue-<n>.json` — later issues reserving an already-reserved repo (also labelled `duplicate-reservation`, never counted twice).
- `reservations/invalid/issue-<n>.json` — submissions that did not resolve to a public repo (labelled `invalid-reservation`).
- `reservations/test/…` — the same layout for **smoke-test** issues (labelled `test-reservation` or titled `[test] …`). Test records are **excluded from real counts**: they live only under `test/` and `reservations/test/index.json`.

## Rules

1. **Validation**: the repo value must resolve via `GET /repos/{owner}/{repo}` to a public repository.
2. **Dedup**: key = normalized `owner/repo` (case-insensitive). If a record already exists from a different issue, the new issue is labelled `duplicate-reservation`, commented with a link to the original, and recorded under `duplicates/` — the primary record and `index.json` are unchanged.
3. **Test exclusion**: issues labelled `test-reservation`/`smoke-test` or titled `[test] …` are recorded under `test/` only and never appear in `reservations/index.json`.
4. **Idempotency**: `edited`/`labeled` events recompute the same files; unchanged content produces no commit and no duplicate comment (bot comments carry a `<!-- depradar-reservation:<kind>:v1 -->` marker).
5. **Price at reservation time**: record embeds `price` (`founding_price_usd: 19`, `planned_price_usd: 29`, `payment_taken: false`).

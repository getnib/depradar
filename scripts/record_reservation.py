#!/usr/bin/env python3
"""Durable reservation intake for getnib/depradar issue-form reservations.

Reads the GitHub issue object from the event payload (GITHUB_EVENT_PATH), parses
the `audit-request` issue form's "Repo URL (owner/repo)" field, checks the repo
against the GitHub API (public -> verified; 404 -> unverified private/missing, which
is allowed because the offer covers private repos), then durably records the reservation
as a JSON file committed under reservations/ (or reservations/test/ for smoke
tests, which are excluded from real counts). Duplicate reservations for the same
repo are detected by normalized slug: the first issue wins, later issues get the
`duplicate-reservation` label and a pointer to the original — never double counted.
Idempotent across issue `edited`/`labeled` events (no file or comment churn).

Standard library only. Never prints tokens.
"""
import argparse
import datetime as _dt
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

API = "https://api.github.com"
MARKER_PREFIX = "depradar-reservation"
TEST_LABELS = {"test-reservation", "smoke-test"}
PRICE = {"currency": "USD", "founding_price_usd": 19, "standard_price_usd": 29,
         "billing": "one-time", "payment_taken": False}
SLUG_RE = re.compile(r"^[A-Za-z0-9_.-]+$")
REPO_PART_RE = re.compile(r"^[A-Za-z0-9_.-]+$")


def now_iso(override=None):
    if override:
        return override
    return _dt.datetime.now(_dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


class Api:
    def __init__(self, token, dry_run=False):
        self.token = token
        self.dry_run = dry_run

    def call(self, method, path, data=None):
        url = API + path
        body = json.dumps(data).encode() if data is not None else None
        headers = {
            "Authorization": "Bearer " + self.token,
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
            "User-Agent": "depradar-reservation-intake",
        }
        if body is not None:
            headers["Content-Type"] = "application/json"
        req = urllib.request.Request(url, data=body, headers=headers, method=method)
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                raw = r.read().decode() or "{}"
                return r.status, (json.loads(raw) if raw.strip() else {})
        except urllib.error.HTTPError as e:
            raw = e.read().decode() or "{}"
            try:
                parsed = json.loads(raw)
            except Exception:
                parsed = {"message": raw[:300]}
            return e.code, parsed


def extract_repo(issue_body):
    """Return raw repo value from the issue-form body (first submitted field)."""
    body = issue_body or ""
    m = re.search(r"^#{1,6}\s*Public repo URL[^\n]*\n+\s*([^\n]+)", body, re.M | re.I)
    if m:
        return m.group(1).strip()
    m = re.search(r"github\.com/([^\s/?#]+/[^\s/?#]+)", body)
    if m:
        return m.group(1).strip().rstrip(".,;)")
    for line in body.splitlines():
        line = line.strip()
        if re.match(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$", line):
            return line
    return ""


def normalize_repo(raw):
    """Return (display 'owner/repo', slug 'owner__repo') or (None, error)."""
    v = (raw or "").strip()
    v = re.sub(r"^https?://", "", v, flags=re.I)
    v = re.sub(r"^(www\.)?github\.com/", "", v, flags=re.I)
    v = v.split("#", 1)[0].split("?", 1)[0].strip().strip("/")
    if v.endswith(".git"):
        v = v[:-4]
    parts = v.split("/")
    if len(parts) != 2 or not all(REPO_PART_RE.match(p) for p in parts):
        return None, "not in owner/repo form"
    owner, name = parts
    return "%s/%s" % (owner, name), "%s__%s" % (owner.lower(), name.lower())


def load_json(path, default=None):
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return default


def dump_if_changed(path, obj):
    """Write pretty JSON; return True if the file content changed."""
    text = json.dumps(obj, indent=2, sort_keys=False) + "\n"
    old = None
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            old = f.read()
    if old == text:
        return False
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)
    return True


def list_records(ns_dir):
    """All primary reservation records in a namespace dir (slug -> record)."""
    out = {}
    if not os.path.isdir(ns_dir):
        return out
    for fn in sorted(os.listdir(ns_dir)):
        if not fn.endswith(".json") or fn in ("index.json",):
            continue
        p = os.path.join(ns_dir, fn)
        if not os.path.isfile(p):
            continue
        rec = load_json(p)
        if isinstance(rec, dict) and rec.get("slug") and rec.get("issue_number") is not None:
            out[rec["slug"]] = rec
    return out


def rebuild_index(ns_dir, namespace, now):
    recs = list_records(ns_dir)
    reservations = []
    for slug in sorted(recs):
        r = recs[slug]
        reservations.append({
            "repo": r["repo"], "slug": r["slug"],
            "issue_number": r["issue_number"], "issue_url": r["issue_url"],
            "author": r.get("author"), "reserved_at": r.get("reserved_at"),
        })
    idx_path = os.path.join(ns_dir, "index.json")
    existing = load_json(idx_path) or {}
    if (existing.get("schema") == "depradar.reservations.index.v1"
            and existing.get("namespace") == namespace
            and existing.get("reservations") == reservations
            and existing.get("count") == len(reservations)):
        return len(reservations), False  # deterministic: unchanged -> no write
    payload = {
        "schema": "depradar.reservations.index.v1",
        "namespace": namespace,
        "excluded_from_real_count": namespace == "test",
        "count": len(reservations),
        "reservations": reservations,
        "updated_at": now,
    }
    return len(reservations), dump_if_changed(idx_path, payload)


def cleanup_issue_aux(ns_dir, issue_number):
    """Remove stale invalid/duplicate side-records for this issue (e.g. after an edit)."""
    for sub in ("invalid", "duplicates"):
        d = os.path.join(ns_dir, sub)
        if not os.path.isdir(d):
            continue
        for fn in os.listdir(d):
            if fn.endswith("-issue-%d.json" % issue_number) or fn == "issue-%d.json" % issue_number:
                try:
                    os.remove(os.path.join(d, fn))
                except FileNotFoundError:
                    pass


def marker(kind):
    return "<!-- %s:%s:v1 -->" % (MARKER_PREFIX, kind)


def has_comment_marker(api, repo_full, issue_number, kind):
    code, comments = api.call("GET", "/repos/%s/issues/%d/comments?per_page=100" % (repo_full, issue_number))
    if code != 200 or not isinstance(comments, list):
        return False
    needle = marker(kind)
    return any(needle in (c.get("body") or "") for c in comments)


def ensure_labels(api, repo_full, issue_number, add=(), remove=()):
    if api.dry_run:
        return
    add = list(add)
    if add:
        api.call("POST", "/repos/%s/issues/%d/labels" % (repo_full, issue_number), {"labels": add})
    for name in remove:
        api.call("DELETE", "/repos/%s/issues/%d/labels/%s" % (
            repo_full, issue_number, urllib.parse.quote(name, safe="")))


def post_comment(api, repo_full, issue_number, kind, text):
    if api.dry_run:
        return False
    if has_comment_marker(api, repo_full, issue_number, kind):
        return False
    api.call("POST", "/repos/%s/issues/%d/comments" % (repo_full, issue_number),
             {"body": text.strip() + "\n\n" + marker(kind)})
    return True


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--event", help="path to GitHub event JSON (default: $GITHUB_EVENT_PATH)")
    ap.add_argument("--repo", default=os.environ.get("GITHUB_REPOSITORY", "getnib/depradar"),
                    help="repository that hosts the issues (default: $GITHUB_REPOSITORY)")
    ap.add_argument("--root", default=os.getcwd(), help="repo working tree root")
    ap.add_argument("--dry-run", action="store_true", help="compute + write local files, no GitHub mutations")
    ap.add_argument("--now", help="override timestamp (ISO-8601 UTC) for deterministic tests")
    args = ap.parse_args()

    event_path = args.event or os.environ.get("GITHUB_EVENT_PATH")
    if not event_path or not os.path.exists(event_path):
        print(json.dumps({"action": "skip", "reason": "no event payload"}))
        return 0
    event = load_json(event_path) or {}
    issue = event.get("issue") or {}
    if not issue.get("number"):
        print(json.dumps({"action": "skip", "reason": "no issue in event"}))
        return 0
    labels = sorted({(l.get("name") if isinstance(l, dict) else str(l)) for l in issue.get("labels", [])})
    if "audit-request" not in labels:
        print(json.dumps({"action": "skip", "reason": "issue not labelled audit-request", "issue": issue["number"]}))
        return 0

    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN") or ""
    api = Api(token, dry_run=args.dry_run)
    now = now_iso(args.now)
    issue_number = int(issue["number"])
    issue_url = issue.get("html_url") or "https://github.com/%s/issues/%d" % (args.repo, issue_number)
    author = ((issue.get("user") or {}).get("login")) or ""
    title = issue.get("title") or ""
    is_test = bool(TEST_LABELS & set(labels)) or title.strip().lower().startswith("[test]") or "smoke-test" in title.lower()
    namespace = "test" if is_test else "real"
    ns_dir = os.path.join(args.root, "reservations", "test") if is_test else os.path.join(args.root, "reservations")

    raw = extract_repo(issue.get("body") or "")
    display, slug_or_err = normalize_repo(raw)
    result = {"action": None, "namespace": namespace, "issue": issue_number, "issue_url": issue_url,
              "raw_input": raw, "test": is_test}

    if display is None:
        # invalid input
        rec_path = os.path.join(ns_dir, "invalid", "issue-%d.json" % issue_number)
        prev = load_json(rec_path) or {}
        rec = {"schema": "depradar.reservation.invalid.v1", "namespace": namespace, "test": is_test,
               "issue_number": issue_number, "issue_url": issue_url, "author": author,
               "raw_input": raw, "reason": slug_or_err, "recorded_at": prev.get("recorded_at", now)}
        changed = dump_if_changed(rec_path, rec)
        count, idx_changed = rebuild_index(ns_dir, namespace, now)
        comment = ("Could not find a public repository at `%s` — the value does not look like a public "
                   "`owner/repo` URL. Please edit this issue with a public repo URL "
                   "(https://github.com/owner/repo). No reservation was recorded." % (raw or "(empty)"))
        posted = post_comment(api, args.repo, issue_number, "invalid", comment)
        ensure_labels(api, args.repo, issue_number, add=["invalid-reservation"],
                      remove=["reservation-recorded", "duplicate-reservation"])
        result.update({"action": "invalid", "record_written": changed, "index_count": count,
                       "index_written": idx_changed, "comment_posted": posted})
        print(json.dumps(result))
        return 0

    code, repo_meta = api.call("GET", "/repos/%s" % display)
    if code == 200:
        visibility = "private" if repo_meta.get("private") else "public"
        canonical = repo_meta.get("full_name") or display
    elif code == 404:
        # Not visible to our token: either a private repo (supported!) or a typo.
        # Private-repo path is allowed, so record the reservation as unverified rather than rejecting it.
        visibility = "unverified_private_or_missing"
        canonical = display
    else:
        # transient API error: fail loudly so the workflow retries / is visible
        print(json.dumps({"action": "error", "repo": display, "api_status": code,
                          "message": str(repo_meta)[:200]}))
        return 1
    if normalize_repo(canonical)[1] != slug_or_err:
        canonical = display
    slug = slug_or_err
    verified_public = visibility == "public"
    rec_path = os.path.join(ns_dir, slug + ".json")

    # Remove stale record files for this same issue under a different slug (issue edited).
    for other_slug, other in list_records(ns_dir).items():
        if other_slug != slug and other.get("issue_number") == issue_number:
            try:
                os.remove(os.path.join(ns_dir, other_slug + ".json"))
            except FileNotFoundError:
                pass

    existing = load_json(rec_path)
    if isinstance(existing, dict) and existing.get("issue_number") != issue_number:
        # Duplicate: repo already reserved by another issue in this namespace.
        dup_path = os.path.join(ns_dir, "duplicates", "%s-issue-%d.json" % (slug, issue_number))
        prev = load_json(dup_path) or {}
        dup = {"schema": "depradar.reservation.duplicate.v1", "namespace": namespace, "test": is_test,
               "repo": canonical, "slug": slug, "issue_number": issue_number, "issue_url": issue_url,
               "author": author, "duplicate_of_issue": existing.get("issue_number"),
               "duplicate_of_url": existing.get("issue_url"), "recorded_at": prev.get("recorded_at", now)}
        changed = dump_if_changed(dup_path, dup)
        inv = os.path.join(ns_dir, "invalid", "issue-%d.json" % issue_number)
        if os.path.exists(inv):
            try: os.remove(inv)
            except FileNotFoundError: pass
        count, idx_changed = rebuild_index(ns_dir, namespace, now)
        if is_test:
            comment = ("Smoke-test duplicate detected: `%s` is already reserved in #%s (%s). "
                       "Not counted twice — no new record created; labelled `duplicate-reservation`."
                       % (canonical, existing.get("issue_number"), existing.get("issue_url")))
        else:
            comment = ("Duplicate reservation — **not counted twice**. `%s` is already reserved in #%s (%s). "
                       "The original reservation stands; this issue is labelled `duplicate-reservation` and no "
                       "additional reservation was recorded." % (canonical, existing.get("issue_number"), existing.get("issue_url")))
        posted = post_comment(api, args.repo, issue_number, "duplicate", comment)
        ensure_labels(api, args.repo, issue_number, add=["duplicate-reservation"],
                      remove=["reservation-recorded"] if not is_test else [])
        result.update({"action": "duplicate", "repo": canonical, "slug": slug,
                       "duplicate_of_issue": existing.get("issue_number"),
                       "duplicate_of_url": existing.get("issue_url"),
                       "record_written": changed, "index_count": count, "index_written": idx_changed,
                       "comment_posted": posted})
        print(json.dumps(result))
        return 0

    # New reservation, or idempotent re-run / update for the same issue.
    if isinstance(existing, dict) and existing.get("issue_number") == issue_number:
        rec = dict(existing)
        rec["repo"] = canonical
        rec["author"] = author or rec.get("author", "")
        rec["issue_url"] = issue_url
        rec["visibility"] = visibility
        rec["verified_public_repo"] = verified_public
        action = "updated"
    else:
        rec = {
            "schema": "depradar.reservation.v1",
            "namespace": namespace,
            "excluded_from_real_count": is_test,
            "test": is_test,
            "repo": canonical,
            "slug": slug,
            "issue_number": issue_number,
            "issue_url": issue_url,
            "author": author,
            "issue_created_at": issue.get("created_at"),
            "reserved_at": now,
            "status": "reserved",
            "visibility": visibility,
            "verified_public_repo": verified_public,
            "price": PRICE,
            "payment_taken": False,
        }
        action = "recorded"
    changed = dump_if_changed(rec_path, rec)
    cleanup_issue_aux(ns_dir, issue_number)
    count, idx_changed = rebuild_index(ns_dir, namespace, now)

    if action == "recorded":
        if is_test:
            comment = ("🧪 **Smoke-test reservation recorded and excluded from real counts** — `%s` "
                       "(visibility: %s). This issue is labelled `test-reservation`, so the durable record lives at "
                       "`reservations/test/%s.json` and is never included in `reservations/index.json` "
                       "(real reservations only)." % (canonical, visibility, slug))
            posted = post_comment(api, args.repo, issue_number, "test", comment)
            ensure_labels(api, args.repo, issue_number, add=["reservation-recorded"],
                          remove=["invalid-reservation", "duplicate-reservation"])
        else:
            if verified_public:
                comment = ("✅ **Reservation recorded** — `%s` (public repo; durable record: `reservations/%s.json`). "
                           "Reservation only — no payment is taken today. Price: $19 one-time founding price for the first "
                           "reservations, $29 standard one-time after. We reply within 1 business day; you pay only when "
                           "checkout opens, and the 7-day refund window starts when your report is delivered. Delivery "
                           "within 24h: for a public repo an unlisted link (unlisted means public to anyone who has the "
                           "URL). Private repos are supported too — the free Action runs inside your own CI with your "
                           "GITHUB_TOKEN, so no code leaves your repo. The report is a plan from public data, not "
                           "execution-verified, and not a security audit." % (canonical, slug))
            else:
                comment = ("✅ **Reservation recorded** — `%s` (not publicly visible to our API: private repo or typo — "
                           "recorded as `%s`; durable record: `reservations/%s.json`). **Private repos are supported:** "
                           "the free Action runs inside your own CI with your own `GITHUB_TOKEN`, so no code leaves your "
                           "repo. For a private repo the paid report is delivered by email link once checkout is live; "
                           "until then we will reply in this issue with a private delivery option. Only the repo URL you "
                           "typed is public in this issue — ask us to delete it any time. Reservation only — no payment "
                           "is taken today. Price: $19 one-time founding price for the first reservations, $29 standard "
                           "one-time after; 7-day refund starts when your report is delivered. The report is a plan from "
                           "public data, not execution-verified, and not a security audit."
                           % (canonical, visibility, slug))
            posted = post_comment(api, args.repo, issue_number, "recorded", comment)
            ensure_labels(api, args.repo, issue_number, add=["reservation-recorded"],
                          remove=["invalid-reservation", "duplicate-reservation"])
    else:
        posted = False
        ensure_labels(api, args.repo, issue_number, add=["reservation-recorded"],
                      remove=["invalid-reservation", "duplicate-reservation"])

    result.update({"action": action, "repo": canonical, "slug": slug, "visibility": visibility,
                   "record_path": os.path.relpath(rec_path, args.root),
                   "record_written": changed, "index_count": count, "index_written": idx_changed,
                   "comment_posted": posted})
    print(json.dumps(result))
    return 0


if __name__ == "__main__":
    sys.exit(main())

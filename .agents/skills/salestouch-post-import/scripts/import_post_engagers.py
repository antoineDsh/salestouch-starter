#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import re
import sqlite3
import ssl
import sys
import unicodedata
import urllib.request
import uuid
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z")


def blank_to_none(value):
    if value is None:
        return None
    if isinstance(value, str):
        value = value.strip()
        return value or None
    return value


def normalize_url(value: str | None) -> str | None:
    value = blank_to_none(value)
    if not value:
        return None
    try:
        parts = urlsplit(value)
        netloc = parts.netloc.lower().removeprefix("www.")
        path = re.sub(r"/+", "/", parts.path).rstrip("/").lower()
        return urlunsplit(("https", netloc, path, "", ""))
    except Exception:
        return value.lower()


def slugify(value: str | None, fallback: str = "relation") -> str:
    value = blank_to_none(value) or fallback
    value = unicodedata.normalize("NFKD", value)
    value = value.encode("ascii", "ignore").decode("ascii")
    value = re.sub(r"[^a-zA-Z0-9]+", "-", value).strip("-").lower()
    return value or fallback


def activity_id(post_id: str | None, post_url: str | None) -> str:
    post_id = blank_to_none(post_id)
    if post_id:
        return post_id.replace("urn:li:activity:", "")
    post_url = blank_to_none(post_url) or ""
    match = re.search(r"activity[-:](\d+)|activity:(\d+)|-(\d{12,})-", post_url)
    if match:
        return next(group for group in match.groups() if group)
    raise SystemExit("Could not infer activity id; pass --post-id urn:li:activity:<id>.")


def read_jsonl_source(path_or_url: str | None, insecure: bool) -> list[dict]:
    if not path_or_url:
        return []
    if re.match(r"^https?://", path_or_url):
        context = ssl._create_unverified_context() if insecure else None
        with urllib.request.urlopen(path_or_url, timeout=90, context=context) as response:
            text = response.read().decode("utf-8")
    else:
        text = Path(path_or_url).read_text(encoding="utf-8")
    rows: list[dict] = []
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        rows.append(json.loads(line))
    return rows


def read_post_text(args) -> str | None:
    if args.post_text_file:
        return Path(args.post_text_file).read_text(encoding="utf-8").strip() or None
    return blank_to_none(args.post_text)


def identity_key(item: dict) -> str:
    provider = blank_to_none(item.get("linkedin_provider_id"))
    if provider:
        return f"provider:{provider.lower()}"
    linkedin_url = normalize_url(item.get("linkedin_url"))
    if linkedin_url:
        return f"url:{linkedin_url}"
    linkedin_id = blank_to_none(item.get("linkedin_id"))
    if linkedin_id:
        return f"id:{linkedin_id.lower()}"
    return "name:" + slugify(item.get("display_name") or item.get("first_name") or str(uuid.uuid4()))


def merge_lead(base: dict, item: dict, interaction_bucket: str, post_id: str) -> dict:
    for key in [
        "linkedin_url",
        "linkedin_id",
        "linkedin_provider_id",
        "first_name",
        "last_name",
        "display_name",
        "headline",
        "job_title",
        "avatar_url",
        "location",
    ]:
        if not blank_to_none(base.get(key)) and blank_to_none(item.get(key)):
            base[key] = item.get(key)

    source = blank_to_none(item.get("source")) or f"linkedin_post_{interaction_bucket}"
    if source not in base["sources"]:
        base["sources"].append(source)

    evidence = item.get("evidence") if isinstance(item.get("evidence"), dict) else {}
    interaction = evidence.get("interaction_type") or interaction_bucket
    if interaction and interaction not in base["interactions"]:
        base["interactions"].append(interaction)

    evidence_entry = {
        "source": source,
        "interaction_type": interaction,
        "comment_text": evidence.get("comment_text"),
        "reaction_type": evidence.get("reaction_type"),
        "post_id": evidence.get("post_id") or post_id,
    }
    if evidence_entry not in base["evidence"]:
        base["evidence"].append(evidence_entry)
    return base


def dedupe_leads(comments: list[dict], reactions: list[dict], post_id: str) -> list[dict]:
    by_key: dict[str, dict] = {}
    for bucket, rows in [("comment", comments), ("reaction", reactions)]:
        for row in rows:
            key = identity_key(row)
            if key not in by_key:
                by_key[key] = {**row, "sources": [], "interactions": [], "evidence": []}
            by_key[key] = merge_lead(by_key[key], row, bucket, post_id)
    return list(by_key.values())


def find_existing(cur: sqlite3.Cursor, lead: dict, proposed_handle: str):
    linkedin_url = normalize_url(lead.get("linkedin_url"))
    if linkedin_url:
        row = cur.execute(
            "SELECT * FROM leads WHERE linkedin_url_normalized = ? LIMIT 1",
            (linkedin_url,),
        ).fetchone()
        if row:
            return row

    provider = blank_to_none(lead.get("linkedin_provider_id"))
    if provider:
        row = cur.execute(
            "SELECT * FROM leads WHERE linkedin_provider_id = ? LIMIT 1",
            (provider,),
        ).fetchone()
        if row:
            return row

    linkedin_id = blank_to_none(lead.get("linkedin_id"))
    if linkedin_id:
        row = cur.execute(
            "SELECT * FROM leads WHERE linkedin_id = ? OR linkedin_public_identifier = ? LIMIT 1",
            (linkedin_id, linkedin_id),
        ).fetchone()
        if row:
            return row

    return cur.execute("SELECT * FROM leads WHERE handle = ? LIMIT 1", (proposed_handle,)).fetchone()


def unique_handle(cur: sqlite3.Cursor, base: str, existing_id: str | None = None) -> str:
    base = slugify(base)
    candidate = base
    index = 2
    while True:
        row = cur.execute("SELECT id FROM leads WHERE handle = ? LIMIT 1", (candidate,)).fetchone()
        if not row or row["id"] == existing_id:
            return candidate
        candidate = f"{base}-{index}"
        index += 1


def json_object(value) -> dict:
    if not value:
        return {}
    try:
        parsed = json.loads(value)
        return parsed if isinstance(parsed, dict) else {}
    except Exception:
        return {}


def event_id(import_id: str, relation_id: str) -> str:
    safe_import = re.sub(r"[^a-zA-Z0-9:_-]+", "-", import_id)
    return f"import:{safe_import}:{relation_id}"


def run(args) -> dict:
    db = Path(args.db).expanduser()
    if not db.exists():
        raise SystemExit(f"DB not found: {db}")

    post_activity_id = activity_id(args.post_id, args.post_url)
    full_post_id = args.post_id or f"urn:li:activity:{post_activity_id}"
    import_id = args.import_id or f"linkedin-post-engagers:{post_activity_id}:{args.import_date}"
    source_key = args.source_key or f"desktop-scrape:linkedin-post-engagers:{post_activity_id}"
    timestamp = now_iso()

    comments = read_jsonl_source(args.comments_jsonl_url or args.comments_jsonl, args.insecure_download)
    reactions = read_jsonl_source(args.reactions_jsonl_url or args.reactions_jsonl, args.insecure_download)
    leads = dedupe_leads(comments, reactions, full_post_id)
    overlap_count = sum(
        1 for lead in leads if "comment" in lead["interactions"] and "reaction" in lead["interactions"]
    )

    con = sqlite3.connect(db)
    con.row_factory = sqlite3.Row
    con.execute("PRAGMA busy_timeout = 10000")

    created = updated = skipped = 0
    relation_ids: list[str] = []
    post_text = read_post_text(args)
    post_title = blank_to_none(args.post_title) or (post_text.splitlines()[0] if post_text else None)

    with con:
        cur = con.cursor()
        for lead in leads:
            display = blank_to_none(lead.get("display_name")) or "LinkedIn prospect"
            proposed_handle = slugify(lead.get("linkedin_id") or display)
            existing = find_existing(cur, lead, proposed_handle)
            if existing and existing["deleted_at"] and not args.reactivate_soft_deleted:
                skipped += 1
                continue

            linkedin_url = blank_to_none(lead.get("linkedin_url"))
            linkedin_url_norm = normalize_url(linkedin_url)
            custom_fields = {
                "salesTouchSource": "linkedin_post_engagers",
                "salesTouchImportId": import_id,
                "salesTouchSources": [import_id],
                "sourcePostId": full_post_id,
                "sourcePostAuthor": blank_to_none(args.post_author),
                "sourcePostTitle": post_title,
                "sourcePostLanguage": blank_to_none(args.post_language),
                "interactions": lead["interactions"],
                "sources": lead["sources"],
                "scrapeResultIds": {
                    "comments": blank_to_none(args.comments_result_id),
                    "reactions": blank_to_none(args.reactions_result_id),
                },
            }
            enrichment = {
                "salesTouchImport": {
                    "import_id": import_id,
                    "source_key": source_key,
                    "source_url": args.post_url,
                    "evidence": lead["evidence"],
                    "imported_at": timestamp,
                }
            }

            if not existing:
                relation_id = "rel_" + uuid.uuid4().hex
                handle = unique_handle(cur, proposed_handle, relation_id)
                cur.execute(
                    """
                INSERT INTO leads (
                        id, handle, first_name, last_name, display_name, headline, job_title,
                        avatar_url, location, linkedin_url, linkedin_url_normalized, linkedin_id,
                        linkedin_provider_id, linkedin_public_identifier, status,
                        custom_fields_json, enrichment_json, created_at, updated_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'New', ?, ?, ?, ?)
                    """,
                    (
                        relation_id,
                        handle,
                        blank_to_none(lead.get("first_name")),
                        blank_to_none(lead.get("last_name")),
                        display,
                        blank_to_none(lead.get("headline")),
                        blank_to_none(lead.get("job_title")),
                        blank_to_none(lead.get("avatar_url")),
                        blank_to_none(lead.get("location")),
                        linkedin_url,
                        linkedin_url_norm,
                        blank_to_none(lead.get("linkedin_id")),
                        blank_to_none(lead.get("linkedin_provider_id")),
                        blank_to_none(lead.get("linkedin_id")),
                        json.dumps(custom_fields, ensure_ascii=False),
                        json.dumps(enrichment, ensure_ascii=False),
                        timestamp,
                        timestamp,
                    ),
                )
                created += 1
            else:
                relation_id = existing["id"]
                updates: list[str] = []
                params: list[object] = []
                for col, src in {
                    "first_name": "first_name",
                    "last_name": "last_name",
                    "display_name": "display_name",
                    "headline": "headline",
                    "job_title": "job_title",
                    "avatar_url": "avatar_url",
                    "location": "location",
                    "linkedin_url": "linkedin_url",
                    "linkedin_id": "linkedin_id",
                    "linkedin_provider_id": "linkedin_provider_id",
                    "linkedin_public_identifier": "linkedin_id",
                }.items():
                    value = blank_to_none(lead.get(src))
                    if value and not blank_to_none(existing[col]):
                        updates.append(f"{col} = ?")
                        params.append(value)
                if linkedin_url_norm and not blank_to_none(existing["linkedin_url_normalized"]):
                    updates.append("linkedin_url_normalized = ?")
                    params.append(linkedin_url_norm)
                if existing["deleted_at"] and args.reactivate_soft_deleted:
                    updates.append("deleted_at = NULL")

                old_custom = json_object(existing["custom_fields_json"])
                old_custom.setdefault("salesTouchSources", [])
                if isinstance(old_custom["salesTouchSources"], list) and import_id not in old_custom["salesTouchSources"]:
                    old_custom["salesTouchSources"].append(import_id)
                old_custom["salesTouchImportId"] = import_id
                old_custom["lastSalesTouchSource"] = custom_fields
                updates.append("custom_fields_json = ?")
                params.append(json.dumps(old_custom, ensure_ascii=False))

                old_enrichment = json_object(existing["enrichment_json"])
                old_enrichment["lastSalesTouchImport"] = enrichment["salesTouchImport"]
                updates.append("enrichment_json = ?")
                params.append(json.dumps(old_enrichment, ensure_ascii=False))
                updates.append("updated_at = ?")
                params.append(timestamp)
                params.append(relation_id)
                cur.execute(f"UPDATE leads SET {', '.join(updates)} WHERE id = ?", params)
                updated += 1

            relation_ids.append(relation_id)

        import_metadata = {
            "post_id": full_post_id,
            "post_author": blank_to_none(args.post_author),
            "post_title": post_title,
            "post_text": post_text,
            "post_language": blank_to_none(args.post_language),
            "post_language_source": blank_to_none(args.post_language_source),
            "post_date": blank_to_none(args.post_date),
            "post_permalink": blank_to_none(args.post_permalink),
            "source_url": args.post_url,
            "scrape_result_ids": {
                "comments": blank_to_none(args.comments_result_id),
                "reactions": blank_to_none(args.reactions_result_id),
            },
            "raw_counts": {"comment": len(comments), "reaction": len(reactions)},
            "unique_count": len(leads),
            "overlap_comment_and_reaction": overlap_count,
            "scoring": {"fit_source": 60, "signal_source": 78, "import_activity_score": 75},
        }
        cur.execute(
            """
            INSERT INTO lead_imports (
                id, source_key, type, name, source_url, context, metadata_json,
                fit_source, signal_source, import_activity_score, lexical_samples_json,
                created_count, updated_count, skipped_count, created_at
            ) VALUES (?, ?, 'linkedin_post_engagers', ?, ?, ?, ?, 60, 78, 75, ?, ?, ?, ?, ?)
            ON CONFLICT(id) DO UPDATE SET
                source_key = excluded.source_key,
                type = excluded.type,
                name = excluded.name,
                source_url = excluded.source_url,
                context = excluded.context,
                metadata_json = excluded.metadata_json,
                fit_source = excluded.fit_source,
                signal_source = excluded.signal_source,
                import_activity_score = excluded.import_activity_score,
                lexical_samples_json = excluded.lexical_samples_json,
                created_count = excluded.created_count,
                updated_count = excluded.updated_count,
                skipped_count = excluded.skipped_count
            """,
            (
                import_id,
                source_key,
                args.import_name or f"{blank_to_none(args.post_author) or 'LinkedIn'} - post engagers",
                args.post_url,
                blank_to_none(args.context),
                json.dumps(import_metadata, ensure_ascii=False),
                json.dumps([], ensure_ascii=False),
                created,
                updated,
                skipped,
                timestamp,
            ),
        )

    return {
        "import_id": import_id,
        "source_key": source_key,
        "post_id": full_post_id,
        "post_language": blank_to_none(args.post_language),
        "raw_counts": {"comment": len(comments), "reaction": len(reactions)},
        "unique_count": len(leads),
        "overlap_comment_and_reaction": overlap_count,
        "created": created,
        "updated": updated,
        "skipped": skipped,
        "imported_relation_count": len(relation_ids),
    }


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Import SalesTouch LinkedIn post engagers JSONL exports into SQLite.")
    parser.add_argument("--db", required=True)
    parser.add_argument("--post-url", required=True)
    parser.add_argument("--post-id")
    parser.add_argument("--post-author")
    parser.add_argument("--post-title")
    parser.add_argument("--post-text")
    parser.add_argument("--post-text-file")
    parser.add_argument("--post-language")
    parser.add_argument("--post-language-source", default="linkedin_lookup_post")
    parser.add_argument("--post-date")
    parser.add_argument("--post-permalink")
    parser.add_argument("--comments-jsonl")
    parser.add_argument("--comments-jsonl-url")
    parser.add_argument("--comments-result-id")
    parser.add_argument("--reactions-jsonl")
    parser.add_argument("--reactions-jsonl-url")
    parser.add_argument("--reactions-result-id")
    parser.add_argument("--import-id")
    parser.add_argument("--source-key")
    parser.add_argument("--import-name")
    parser.add_argument("--import-date", default=datetime.now().strftime("%Y-%m-%d"))
    parser.add_argument("--context")
    parser.add_argument("--insecure-download", action="store_true")
    parser.add_argument("--reactivate-soft-deleted", action="store_true")
    return parser.parse_args(argv)


def main(argv: list[str]) -> int:
    result = run(parse_args(argv))
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))

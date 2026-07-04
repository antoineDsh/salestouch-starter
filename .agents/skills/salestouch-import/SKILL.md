---
name: salestouch-import
description: Generic SalesTouch prospect import workflow. Use for any import source that creates or refreshes leads in the local SalesTouch prospecting CRM, including LinkedIn posts, search results, lists, CSV/JSON exports, external scrapes, or future source-specific import skills that need shared DB, deduplication, provenance, verification, and reporting rules.
---

# SalesTouch Import

## Role

Use this as the common import contract for SalesTouch prospecting. Source-specific skills collect raw prospects; this skill defines how to normalize, deduplicate, persist, verify, and report them.

Do not send LinkedIn messages or mark leads as contacted from an import. Imports prepare leads for outreach.

## Local CRM

Default DB:

```text
./crm.sqlite
```

Allowed tables:

- `leads`: one row per prospect.
- `companies`: company records linked to prospects when available.
- `lead_imports`: one row per import batch/source.

Do not recreate legacy tables such as `events`, `daily_reviews`, `missions`, `workflows`, `runner_*`, `relation_events`, `relation_messages`, or `relation_imports`.

## Source Adapter Contract

Each source-specific importer must provide:

- `source_type`: short stable type, such as `linkedin_post_engagers`, `linkedin_search`, `csv`, or `manual_list`.
- `import_slug`: URL/id-safe slug for import ids, such as `linkedin-post-engagers`, `linkedin-search`, `csv`, or `manual-list`.
- `source_url` or `source_reference`.
- Stable `import_id`.
- Stable `source_key`.
- Raw rows or export URLs/files.
- Raw counts by bucket/source.
- Source metadata: title, author/owner, date, language when known, and collection tool/result ids.
- Normalized prospect fields when available: name, LinkedIn URL, provider id, public identifier, headline, title, company, location, avatar, language, evidence.

Prefer export-backed inputs for large source results. Do not treat truncated chat/tool output as the source of truth when a full export URL or file exists.

## Import Ids

Use stable import ids so reruns update the same import instead of duplicating.

Pattern:

```text
<import_slug>:<stable_source_id>:<YYYY-MM-DD>
```

Examples:

- `linkedin-post-engagers:7469965251892023296:2026-06-25`
- `linkedin-search:founders-ai-agency-fr:2026-07-04`
- `csv:conference-attendees-paris-ai:2026-07-04`

Use source keys to group provenance across reruns:

```text
desktop-scrape:<import_slug>:<stable_source_id>
```

## Normalize

For every incoming prospect:

- Normalize LinkedIn URLs to `https://linkedin.com/...` without query strings or trailing slashes.
- Keep useful nonblank existing values; never overwrite good data with blanks.
- Preserve evidence from the source: comment text, reaction type, search query, list name, row number, or other reason the person entered the CRM.
- Set new active prospects to `status = "New"` and `deleted_at = null`.
- Leave soft-deleted matches deleted unless the user explicitly asks to reactivate them.

## Deduplicate

Deduplicate before writing, then match existing DB rows in this order:

1. `linkedin_provider_id`
2. normalized `linkedin_url`
3. `linkedin_id` / `linkedin_public_identifier`
4. fallback stable handle from `display_name`

If several source rows match the same person, merge their sources, interactions, and evidence into one lead update.

## Persist

Always enable foreign keys and use a transaction for multi-step writes:

```sql
PRAGMA foreign_keys = ON;
BEGIN;
-- writes
COMMIT;
```

Write one `lead_imports` row with:

- `id` / import identifier according to the local schema.
- Created, updated, skipped, and unique counts when columns exist.
- `metadata_json` with source metadata, raw counts, scrape/export result ids, dedupe overlap, `source_url`, `source_key`, `post_language` or source language when known, and scoring defaults.

For each imported lead, preserve provenance in:

- `enrichment_json.lastSalesTouchImport`
- `custom_fields_json.salesTouchSources`

Include enough information for later scoring and outreach: import id, source key, source type, source URL/reference, evidence, language, and collection timestamp.

## Verify

After writing, verify against SQLite:

- the `lead_imports` row exists;
- the active imported lead count matches the script/result summary;
- each imported or updated lead keeps the import id in `custom_fields_json.salesTouchSources` or `enrichment_json.lastSalesTouchImport.import_id`;
- source language and source metadata were persisted when known;
- no lead was moved to `Contacted` by the import.

Inspect the live schema before writing or verifying if there is any doubt. Do not guess columns from old SalesTouch schemas.

## Report

Report concisely:

- source title/owner/reference;
- raw source counts;
- unique prospects imported;
- created / updated / skipped counts;
- import id;
- verification result;
- blockers or warnings.

If a live tool, export download, or DB write fails, stop before pretending success and state the exact blocker.

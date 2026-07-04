---
name: salestouch-post-import
description: Import LinkedIn post commenters and reactors into the user's local SalesTouch prospecting database using the live SalesTouch MCP. Use when the user gives a LinkedIn post URL, activity URN, or post id and asks to scrape commenters, likers/reactors, engagers, or prospects; save them in SalesTouch; refresh post metadata such as post_language; or prepare imported leads for the SalesTouch LinkedIn Outreach Runner.
---

# SalesTouch LinkedIn Post Import

## Dependency

First load and follow:

```text
../salestouch-import/SKILL.md
```

That generic skill owns the shared import rules: DB path, allowed tables, stable import ids, deduplication, provenance, transactions, verification, and reporting.

This skill only defines the LinkedIn post source adapter.

## Purpose

Turn a LinkedIn post URL into SalesTouch leads by importing:

- commenters;
- reactors/likers;
- merged unique engagers across both buckets.

Never scrape LinkedIn by browser automation when the SalesTouch MCP can do it.

## Inputs

Required:

- LinkedIn post URL, activity URN, or post id.

Default account selection:

- Call `linkedin.accounts` first.
- Use the connected account from the tool response.
- Do not hardcode the account id unless the live tool response is unavailable and the user explicitly accepts that risk.

## Source Adapter Contract

For the generic `salestouch-import` workflow, provide:

- `source_type`: `linkedin_post_engagers`
- `import_slug`: `linkedin-post-engagers`
- `import_id`: `linkedin-post-engagers:<activity_id>:<YYYY-MM-DD>`
- `source_key`: `desktop-scrape:linkedin-post-engagers:<activity_id>`
- `source_url`: canonical LinkedIn post permalink when available
- `source_reference`: `urn:li:activity:<activity_id>`
- raw buckets: `comments`, `reactions`
- raw counts: `comment`, `reaction`
- result ids: `scrape_result_ids.comments`, `scrape_result_ids.reactions`
- metadata: post author, title/first line, text when practical, date, permalink, counters, language

Strip `urn:li:activity:` from the activity id portion of the import id.

Example:

```text
linkedin-post-engagers:7469965251892023296:2026-06-25
```

## Live MCP Collection

Use the live SalesTouch MCP:

1. `linkedin.accounts`
2. `linkedin_lookup_post`
3. `scrape_linkedin_post_comments` with a broad limit, usually `500`
4. `scrape_linkedin_post_reactions` with a broad limit, usually `500`

Preserve:

- `result_id`;
- JSONL export URLs;
- raw counts;
- source metadata;
- warnings.

Use the full JSONL exports for DB import. Do not rely on truncated tool output as the data source.

## Post Metadata

Prefer `linkedin_lookup_post.post.text`, `post.published_at`, `post.permalink`, counters, and author.

If lookup lacks text, use `source_metadata.post_text` from a scrape result.

Set `post_language` when obvious or provided by a tool:

- English: `en`
- French: `fr`

Store `post_language_source`, such as `linkedin_lookup_post` or `salestouch_post_text`.

## Import Script

Use the local script for this source adapter:

```bash
python3 ./.agents/skills/salestouch-post-import/scripts/import_post_engagers.py \
  --db ./crm.sqlite \
  --post-url "<linkedin-post-url>" \
  --post-id "urn:li:activity:<id>" \
  --post-author "<author>" \
  --post-title "<title>" \
  --post-language "en" \
  --comments-jsonl-url "<signed-jsonl-export-url>" \
  --comments-result-id "<scrape-result-id>" \
  --reactions-jsonl-url "<signed-jsonl-export-url>" \
  --reactions-result-id "<scrape-result-id>"
```

Optional flags:

- `--post-text-file <path>` for long text.
- `--post-date <iso-date>`.
- `--post-permalink <url>`.
- `--context <text>`.
- `--insecure-download` for local Python CA issues against short-lived SalesTouch export URLs.
- `--reactivate-soft-deleted` only if the user explicitly wants deleted matching leads restored.

The script imports comments and reactions together so duplicates across both buckets are merged.

## Verification Additions

In addition to the generic `salestouch-import` verification, confirm:

- `lead_imports.metadata_json.post_id` or equivalent metadata contains the activity id;
- `post_language` exists on the import metadata when known;
- raw comment/reaction counts and overlap were stored;
- imported leads remain active with `status = "New"`;
- no imported lead was marked `Contacted`.

## Report Additions

Include:

- post author/title/id;
- raw comment count;
- raw reaction count;
- overlap between commenters and reactors when available.

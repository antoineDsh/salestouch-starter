---
name: salestouch-outreach-runner
description: Process a small safe batch of LinkedIn outreach sends from the user's local SalesTouch SQLite database using the live SalesTouch MCP.
---

# SalesTouch LinkedIn Outreach Runner

## Core Rule

Process at most six outreach sends per run, then stop. Use the live SalesTouch MCP for sending. Never fake an invite/message by only editing the local database.

Default local DB:

```text
./crm.sqlite
```

By default, this workflow is import-agnostic: it must work for the current leads and for future imports. Only restrict to a specific import id when the user explicitly provides one.

## Workflow

1. Read `AGENTS.md`, `goal.md`, `Offer/`, and `References/` before selecting leads or messages.
2. Discover SalesTouch MCP tools if needed. Start with `linkedin.accounts`; use `linkedin_invite_then_message` / `linkedin.invite_then_message` when available.
3. Select local candidates from `leads` where:
   - `leads.deleted_at is null`
   - `leads.status = "New"`
   - LinkedIn identity exists: `linkedin_url`, `linkedin_provider_id`, `linkedin_id`, or `linkedin_public_identifier`.
   - If an import id is explicitly provided, require it in `custom_fields_json.salesTouchSources` or `enrichment_json.lastSalesTouchImport.import_id`.
   - If no import id is provided, do not filter by import.
   - `leads.first_contact_at is null` and `leads.last_contact_at is null`.
   - Order by `leads.updated_at desc`, then `leads.created_at desc`, then `leads.id desc`.
4. Scan candidates until exactly one of these happens:
   - six live invite_then_message actions are successfully sent, queued, created, or already pending;
   - no eligible leads remain.
5. After each successful live action, update that lead and continue scanning until the batch is complete.

Use `SELECT DISTINCT leads.*` or an equivalent de-duplication strategy if joins are added later.

## Candidate Safety

Use the user's offer and persona files to decide fit:

- `Offer/offer.md`
- `Offer/personas.md`
- `Offer/positioning.md`
- `goal.md`

Do not exclude someone merely because they mention AI, lead generation, sales, growth, automation, or prospecting. Exclude only when the local offer/persona files clearly say the lead is a bad fit, a direct competitor, or a do-not-contact segment.

Check available local fields before sending: `display_name`, `headline`, `job_title`, company fields, custom fields, enrichment fields, and recent posts. If local fields create doubt, inspect the LinkedIn profile with the live MCP lookup before excluding.

Use this decision rule:

- If there is clear evidence of a bad fit or direct competitor according to the user's offer rules, exclude the lead.
- If the MCP/profile lookup is unavailable, keep the lead eligible (`New`) rather than marking `DoNotContact`.
- If the profile was inspected but the evidence is still ambiguous, show the relevant profile details to the user and ask whether to exclude or keep the lead.

If excluded:

- Set `leads.status = "DoNotContact"`.
- Set `do_not_contact_at` and `updated_at`.
- Merge `custom_fields_json.salesTouchOutreachExclusion` with a specific reason, matched terms, timestamp, and evidence.
- Continue scanning candidates in the same run.

## Name Cleaning

Build the first name from `first_name`, else `display_name`:

- trim whitespace;
- remove emojis and control characters;
- remove punctuation around the token;
- keep the first human-looking token.

Fallback to `there`.

## Language Choice

Send French only when the lead appears to speak French.

Treat as French if:

- `leads.languages` contains `French`, `Francais`, or standalone `fr`;
- `custom_fields_json` or `enrichment_json` indicates `preferred_language = fr` with medium/high confidence.

Do not use `post_language` alone to choose French. If uncertain, default to English.

## Message Reference

All prospect-facing copy lives in `References/`, not in this skill.

When the user does not specify custom copy, use `References/Messages/outreach_runner_first_touch.md` if it exists and has content. If it is empty, draft a short message from `Offer/` and ask the user to approve it before sending.

Send the selected reference message as `follow_up_message` / `message`, after acceptance. Do not include an invitation note unless the tool requires one.

## Live Send

Use `linkedin.accounts` first and select the connected account returned by the tool. Never hardcode an account id.

If the tool returns working-hours or limit errors with `queue_required`, retry with `queue: true` only when the user has asked to run or automate a batch. Do not update the local DB until the retry returns a successful live status such as `invitation_sent_waiting_acceptance`, `waiting_acceptance`, `queued`, `created`, or an already-pending equivalent.

For `linkedin_invite_then_message`, pass:

- `account_id`
- best available target identity, preferring `linkedin_url` when present; otherwise use `identifier`/`recipient` from `linkedin_public_identifier`, `linkedin_id`, `linkedin_provider_id`, or `handle`
- `follow_up_message`
- no invitation note by default

If the exact invite_then_message tool is not exposed, search SalesTouch MCP tools first. If still unavailable, do not fall back to local-only sending.

## DB Updates After Send

After live send/queue/create/already-pending succeeds for each lead:

- Set `leads.status = "Contacted"`.
- Set `first_contact_at = COALESCE(first_contact_at, live invitation/message timestamp or now)`.
- Set `last_contact_at = live invitation/message timestamp or now` and `updated_at = same timestamp`.
- Merge `custom_fields_json.salesTouchOutreach` with:
  - `contacted_at`
  - `language`
  - `template_key`
  - `automation_name = "SalesTouch LinkedIn Outreach Runner"`
  - `tool = "linkedin.invite_then_message"`
  - result status/id fields, including `linkedin_account_id`, `linkedin_public_identifier`, `invitation_status`, `invitation_sent_at`, `follow_up_id`, `follow_up_status`, and `message_status` when returned.
- Merge the live SalesTouch result into `custom_fields_json.salesTouchOutreach`.

Use SQLite JSON functions (`json_set`, `json_object`, `json_extract`) when available instead of string-building JSON by hand. Verify the DB row after updating by reading back `leads.status`, `first_contact_at`, `last_contact_at`, `custom_fields_json.salesTouchOutreach.follow_up_id`, and `custom_fields_json.salesTouchOutreach.follow_up_status`.

## Reporting

Keep the final report short, user-friendly, and action-oriented. Lead with business-readable outcomes rather than internal ids.

Use this presentation by default after a successful batch:

```markdown
**LinkedIn Batch - [N] prospects launched**

**Result:** [X] invitation(s) sent now, [Y] queued.
**DB:** [N] lead(s) moved to `Contacted`.

**Message sent**
\```text
[exact message template used, with [FirstName] placeholder if all leads used the same template]
\```

**Contacted prospects**

| Prospect | LinkedIn | Status |
|---|---|---|
| [Name] | [linkedin.com/in/handle](https://www.linkedin.com/in/handle) | Sent |
| [Name] | [linkedin.com/in/handle](https://www.linkedin.com/in/handle) | Queued |

**Takeaway:** [short concrete summary: live MCP actions created, blockers/exclusions if any].
```

Style rules:

- Put LinkedIn URLs before lead ids, queue ids, or follow-up ids.
- Keep internal ids secondary. Include them only when they help debug a blocker or verify a questionable send.
- Use simple status labels: `Sent`, `Queued`, `Already pending`, `Excluded`, or `Blocked`.
- If different messages or languages were used, add one short `Messages sent` section grouped by language/template.
- If no send happened, say whether there were no eligible leads, only exclusions, or a live MCP blocker, then give the next concrete action.

Do not modify `AGENTS.md` for this workflow unless the user explicitly asks.

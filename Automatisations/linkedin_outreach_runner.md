# LinkedIn Outreach Runner

## Purpose

Run a small, safe LinkedIn outreach batch from the local SalesTouch starter workspace.

The runner selects eligible leads from `./crm.sqlite`, sends or queues real LinkedIn invite-plus-message actions through the live SalesTouch MCP, and mirrors successful outcomes back into the local CRM.

## Default Limits

- Process at most **6 successful live outcomes** per run.
- Treat `sent`, `queued`, `created`, and `already pending` as successful live outcomes.
- Stop when 6 successful outcomes are reached or no eligible leads remain.
- Do not contact leads without a usable LinkedIn identity.
- Do not update the local CRM before a real live MCP outcome exists.

## Required Local Context

Read these files before selecting leads or drafting copy:

1. `AGENTS.md`
2. `goal.md`
3. `Offer/offer.md`
4. `Offer/personas.md`
5. `Offer/positioning.md`
6. `References/README.md`
7. `References/Messages/outreach_runner_first_touch.md`

If `References/Messages/outreach_runner_first_touch.md` is empty, draft a short message from the offer files and ask the user to approve it before running the batch.

## MCP Requirements

Use the live SalesTouch MCP.

Start each run with:

1. `linkedin.accounts`
2. Select the connected account returned by the tool.
3. Use `linkedin_invite_then_message` or `linkedin.invite_then_message` when available.

Never hardcode an account id.

If the exact invite-plus-message tool is not visible, search the available SalesTouch MCP tools first. If it is still unavailable, stop and report the blocker. Do not simulate the send locally.

## Candidate Query

Select candidates from `leads` where:

- `deleted_at is null`
- `status = "New"`
- `first_contact_at is null`
- `last_contact_at is null`
- at least one LinkedIn identity exists:
  - `linkedin_url`
  - `linkedin_provider_id`
  - `linkedin_id`
  - `linkedin_public_identifier`

If the user provides an `import_id`, require it in either:

- `custom_fields_json.salesTouchSources`
- `enrichment_json.lastSalesTouchImport.import_id`

If no `import_id` is provided, do not filter by import.

Order candidates by:

```sql
updated_at DESC,
created_at DESC,
id DESC
```

## Candidate Safety

Use `Offer/personas.md` and `Offer/positioning.md` to decide fit.

Do not exclude someone just because they mention AI, lead generation, sales, growth, automation, or prospecting.

Exclude only when there is clear evidence that the lead matches a bad-fit, do-not-contact, or direct-competitor rule from the user's offer files.

If the evidence is ambiguous:

1. Keep the lead as `New`.
2. Show the relevant profile details to the user.
3. Ask whether to keep or exclude the lead.

When excluding a lead:

- set `status = "DoNotContact"`
- set `do_not_contact_at`
- update `updated_at`
- store a specific exclusion reason in `custom_fields_json.salesTouchOutreachExclusion`

## Message Rules

Use `References/Messages/outreach_runner_first_touch.md` as the default message source when it contains approved copy.

Before sending, adapt placeholders such as:

- `[FirstName]`
- `[Company]`
- `[Context]`
- `[Offer]`

Do not invent pricing, guarantees, reply rates, revenue claims, urgency, or discounts.

Language choice:

- Use French only when the lead clearly appears French-speaking.
- Do not use import `post_language` alone to decide language.
- If uncertain, default to English or ask the user.

## Live Send Payload

For each selected lead, pass:

- `account_id`: from `linkedin.accounts`
- target identity: prefer `linkedin_url`; otherwise use `linkedin_public_identifier`, `linkedin_id`, `linkedin_provider_id`, or `handle`
- `follow_up_message`: the approved/adapted message
- no invitation note unless the tool requires one

If the MCP returns a scheduling, working-hours, or min-delay blocker with queue support, retry with `queue: true`.

Queued creation counts as a valid live outcome only after the MCP confirms it.

## Local CRM Update

After each successful live outcome:

- set `status = "Contacted"`
- set `first_contact_at = COALESCE(first_contact_at, live timestamp or current timestamp)`
- set `last_contact_at = live timestamp or current timestamp`
- set `updated_at = last_contact_at`
- merge live result metadata into `custom_fields_json.salesTouchOutreach`

Store useful metadata when returned:

- `contacted_at`
- `language`
- `template_key`
- `tool`
- `linkedin_account_id`
- `linkedin_public_identifier`
- `invitation_status`
- `invitation_sent_at`
- `queued_action_id`
- `queued_for`
- `follow_up_id`
- `follow_up_status`
- `message_status`

Use SQLite JSON functions when available. Avoid hand-built JSON strings.

Verify each updated row by reading back:

- `status`
- `first_contact_at`
- `last_contact_at`
- `custom_fields_json.salesTouchOutreach.follow_up_id`
- `custom_fields_json.salesTouchOutreach.follow_up_status`

## Final Report

Keep the final report short:

```markdown
**LinkedIn Batch - [N] prospects launched**

**Result:** [X] sent now, [Y] queued.
**DB:** [N] lead(s) moved to `Contacted`.

**Message**
\```text
[message template or short description]
\```

**Prospects**

| Prospect | LinkedIn | Status |
|---|---|---|
| [Name] | [URL or identifier] | Sent |
| [Name] | [URL or identifier] | Queued |

**Takeaway:** [blockers, exclusions, or next action].
```

If no send happened, say clearly whether the cause was:

- no eligible leads
- missing/empty message copy
- MCP auth/tool blocker
- queue/rate blocker
- ambiguous candidate safety

Then give the next concrete action.

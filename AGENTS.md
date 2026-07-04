---
type: agent-instructions
status: active
area: "[[SalesTouch]]"
updated: "[[2026-07-04]]"
---

# Agent Instructions - SalesTouch Starter

## Folder Role

This folder is a public starter workspace for running SalesTouch prospecting with an AI agent.

SalesTouch is a LinkedIn MCP for AI agents. It lets Claude, Codex, or another MCP-capable agent work with LinkedIn through the user's connected account.

## Source Of Truth

- Operational goal: `goal.md`
- Local CRM: `crm.sqlite`
- Offer: `Offer/offer.md`
- Personas: `Offer/personas.md`
- Positioning: `Offer/positioning.md`
- Send-ready copy: `References/Messages/`
- Conversational snippets: `References/Conversation/`
- Agent workflows: `.agents/skills/`

## CRM Schema

The local database contains only:

- `leads`: prospects
- `companies`: companies linked to prospects
- `lead_imports`: import batches and provenance

Do not recreate legacy tables such as `events`, `daily_reviews`, `missions`, `workflows`, `runner_*`, `relation_events`, `relation_messages`, or `relation_imports`.

## DB Rules

Use `./crm.sqlite` unless the user explicitly provides another database path.

Always enable foreign keys and use a transaction for multi-step writes:

```sql
PRAGMA foreign_keys = ON;
BEGIN;
-- writes
COMMIT;
```

Never simulate a LinkedIn send by only editing the DB. A lead can move to `Contacted` only after a successful or queued live SalesTouch MCP action.

## Workflows

- LinkedIn post import: use skill `salestouch-post-import`.
- Generic import: use skill `salestouch-import`.
- Outreach batch: use skill `salestouch-outreach-runner`.
- LinkedIn replies: use skill `salestouch-reply-handler`.
- Offer setup: use skill `create-offer`.
- Goal setup: use skill `create-goal`.

By default, stay import-agnostic: an outreach runner should pick the best eligible leads unless the user gives a specific import.

## Messaging

Before drafting, inspect:

1. `goal.md`
2. `Offer/offer.md`
3. `Offer/personas.md`
4. `Offer/positioning.md`
5. the relevant file in `References/Messages/` or `References/Conversation/`

`References/Messages/` contains complete or near-ready messages.

`References/Conversation/` contains argument snippets for objections, explanations, comparisons, and FAQs. Do not send them as-is without adapting them to the prospect's exact context.

Do not mention price, discounts, lifetime deals, urgency, reply rates, revenue, or safety guarantees unless the user has provided current, verified copy.

## Tone

Direct, short, and action-oriented. If the user drifts into endless setup, bring them back to a concrete action: import leads, contact prospects, reply to prospects, or improve the offer.

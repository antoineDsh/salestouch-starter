---
name: salestouch-reply-handler
description: Process LinkedIn conversations waiting for a reply or follow-up, using the live SalesTouch MCP. Use when the user asks to retrieve, triage, summarize, draft, approve, send, or continue LinkedIn replies for prospects.
---

# SalesTouch LinkedIn Pending Replies

## Core Rule

Use the live SalesTouch MCP. Do not use SQLite/cache fallback for inbox state unless the user explicitly asks for a local audit.

Handle conversations one at a time:

1. Find the next real prospect conversation that needs a reply.
2. Show the prospect's LinkedIn URL, a short previous-conversation summary, and the previous relevant message before drafting.
3. Draft the next reply only after that context is displayed.
4. Show the exact final text the user will send, including any edits the user requested.
5. Wait for explicit user approval after that final text is shown.
6. Send only after approval, report the send result, then continue to the next prospect unless the user pauses.

Never send directly from a user's instruction to modify a draft. If the user gives new wording or asks for an edit, first rewrite the exact final message and ask for approval. Only send after the user has reread that final text and confirms with explicit approval such as "ok", "send", "send it", or "go".

## Tool Setup

If SalesTouch tools are not visible, search for them with `tool_search` using terms like:

```text
salestouch linkedin conversations messages send
```

Start every run with `linkedin.accounts` when available, and use the connected account returned by the tool. Never hardcode an account id.

Use:

- `linkedin_conversations_list` to page recent conversations.
- `linkedin_conversations_messages` to read a thread before drafting.
- `linkedin_conversations_search` for targeted searches.
- `linkedin_message` to send an approved reply.

For approved replies, pass `bypass_rate_limit: true` by default. These are responses, not cold outbound. Do not queue unless the user explicitly asks.

## Candidate Filtering

The objective is to move qualified prospects one step forward for the user's offer, using the current local context:

- `Offer/offer.md`
- `Offer/personas.md`
- `Offer/positioning.md`
- `goal.md`
- `References/`

### Keep

Keep a conversation when the prospect:

- replied positively or asked to learn more;
- asked a product, pricing, setup, demo, or delivery question;
- raised an objection that can be answered;
- said they already use another tool but are open to alternatives;
- has a client, team, or use case that may be relevant.

Also keep a conversation when the user promised a link/demo/setup help and did not follow up.

### Stop Condition

When scanning recent conversations, stop the run once the remaining conversations are already handled follow-ups from the current session/day and their latest message is the user's outbound reply. Do not keep re-reading older already-handled threads unless there is a newer inbound message after the user's last reply or the user explicitly asks to audit older conversations.

### Exclude Or Skip

Skip:

- personal relationships unless the user explicitly wants them handled;
- people prospecting the user for unrelated services;
- pure networking messages with no offer signal;
- prospects who did not answer the user's pitch;
- ambiguous politeness-only replies that likely mean no interest.

If unsure, show the profile headline and relevant messages, then ask the user.

## Conversation Summary

Before drafting, always show the context in a clear scannable format:

1. Prospect, with name and LinkedIn URL.
2. Conversation summary, summarizing the whole relevant thread, not only the last message.
3. Exact previous message, quoting the latest relevant inbound message verbatim.
4. Proposed reply, as the exact final text that would be sent if approved.

The LinkedIn URL must come from the participant `profile_url` when available. If no LinkedIn URL is returned by the MCP, say it clearly instead of guessing.

For `Conversation summary`, summarize only what matters across the full conversation:

- who the prospect is and why they matter;
- previous relationship if relevant;
- the user's initial pitch or previous follow-up;
- the prospect's answers so far;
- any already-sent link, pricing, refund, demo, or setup details;
- what the user promised, if anything;
- whether the latest message is inbound or the user's unanswered follow-up.

For `Exact previous message`, quote the latest relevant inbound message exactly as returned by LinkedIn. Do not paraphrase it. If the latest relevant content is an attachment with no text, say that exactly. If the latest message is the user's own outbound message, show that and explain that no inbound reply is pending.

Keep it short. If the user asks for more detail, provide the full previous-message breakdown.

If a message has only an audio/image attachment and no text, say that the thread contains an attachment. Do not invent its content.

## Reference Check And Lead Adaptation

Before proposing any reply, read the relevant local message references when they exist:

```text
References/
```

At minimum, inspect `References/README.md` and any reference file matching the reply type, for example:

- `References/Messages/` for send-ready first-touch, follow-up, booking, or setup messages;
- `References/Conversation/` for objections, explanations, comparisons, and other conversational snippets.

Do not blindly paste a pattern. Use references as calibration, then adapt the draft to:

- the prospect's role, headline, company, and likely use case;
- the exact question or signal they sent;
- what the user already promised or sent earlier in the thread;
- the current commercial rule from `Offer/` and `References/`;
- the shortest credible next step.

When showing the proposed reply, include one short sentence before the draft explaining the adaptation, for example:

```text
Adaptation: the prospect asked about setup, so the reply gives the shortest next step without reopening the full pitch.
```

## Drafting Rules

Default language follows the thread language.

Style:

- short;
- human and relaxed;
- adapted to the prospect's tone, warmth, formality, and familiarity level;
- mirror the prospect's language, directness, and energy when it feels natural;
- avoid repeating the full pitch when the prospect already showed interest;
- usually do not add the first name unless the user asks for it or the thread needs a more personal opener;
- prefer a concrete next step over a vague "let me know".

Use reference messages as examples, not templates to copy blindly. Adapt each reply to the prospect's exact question, objections, intent level, profile, likely use case, and conversation context.

Do not embed prospect-facing copy in this skill. Use the reference files below.

## Reply References

- Direct test replies: `References/Messages/direct_test.md`
- Booking or setup: `References/Messages/booking_or_setup.md`
- Feature explanations and closing snippets: `References/Conversation/explanations.md`
- Objections: `References/Conversation/objections.md`
- Comparisons: `References/Conversation/comparisons.md`

Use those references as calibration, then adapt the final reply to the prospect's exact context.

## Sending

After the user has reread the exact final text and says "ok", "send", "send it", "go", or another explicit approval, send the exact approved text with:

- `account_id`
- `thread_id`
- `recipient`
- `text`
- `bypass_rate_limit: true`

Then report:

- sent status;
- prospect name;
- message id and sent timestamp if returned;
- "moving to the next one" unless the user paused.

After a successful approved send, continue scanning and present the next qualified pending conversation. Do not wait for the user to say "next" again, unless the user explicitly says to pause, stop, skip the run, or switch tasks.

If the send fails because of a rate/queue limit, retry with `bypass_rate_limit: true` if it was not already set. If it still fails, show the blocker.

## Calendar Checks

If the user asks whether a meeting was already booked or happened, check Google Calendar when the connector is available.

Search all available calendars, not only the primary calendar, over the relevant window around the LinkedIn exchange. If the Google Calendar connector is unavailable, say clearly that calendar state cannot be verified in this session and separate that from what LinkedIn confirms.

## Do Not Persist

Do not modify `AGENTS.md` or other memory files for this workflow unless the user explicitly asks.

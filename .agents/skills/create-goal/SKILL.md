---
name: create-goal
description: Create or update a quantified prospecting or business goal from a target outcome. Use when the user asks to define an objective, sales target, daily outreach volume, funnel model, revenue goal, or measurable monthly/quarterly goal saved to goal.md.
---

# Create Goal

## Purpose

Turn a desired business result into an operational prospecting goal with numbers: target result, period, pricing or deal value, customers needed, funnel assumptions, daily outreach volume, qualification rules, and review metrics.

Work backwards from the result. Do not start from "how many messages can we send?" Start from the business outcome, then calculate the activity target.

## Required Context

Before writing a goal:

1. Read local instructions: `AGENTS.md` in the current folder and parent scopes when available.
2. Read existing local offer/goal files when present: `goal.md`, `Offer/offer.md`, `Offer/personas.md`, `Offer/positioning.md`.
3. Ask for missing hard inputs only when they are not already known:
   - target outcome;
   - deadline or period;
   - current pricing or average deal value;
   - prospecting days per week;
   - known funnel metrics.
4. If conversion data is missing, use conservative placeholder assumptions and label them as assumptions to review.

For formulas, templates, and file structure, read `references/goal-model.md`.

## Default Funnel Model

Use these defaults only when the user has no better data:

- LinkedIn invitation acceptance: **30%**.
- Reply rate after acceptance/message: **20%**.
- Qualified opportunity rate from replies: **25%**.
- Paid conversion from qualified opportunities: **20%**.

Readable funnel:

```text
100 qualified prospects contacted
-> 30 accepted invitations
-> 6 replies
-> 1.5 qualified opportunities
-> 0.3 paid customers
```

These are starter assumptions, not proof. Replace them with the user's actual numbers as soon as possible.

## Workflow

1. **Define the result**
   - State the result goal in one line: outcome, date, and offer.
   - Prefer concrete revenue, pipeline, booked calls, trials, or qualified opportunities over vague activity goals.

2. **Convert the result into customers or opportunities**
   - Use current pricing, average deal value, or target opportunity value.
   - If multiple plans exist, model a realistic mix instead of assuming the highest price.
   - Add scenario table when helpful: conservative, target, strong.

3. **Convert customers into prospects**
   - Use the user's known LinkedIn ratios when available.
   - Keep unknown lower-funnel ratios conservative.
   - Calculate strict mathematical minimum.
   - Round up into an operating target with a buffer, usually to the next 5 or 10.

4. **Define the daily operating goal**
   - Number of qualified prospects to contact per day.
   - Supporting actions: find sources, import leads, send invitations/messages, process replies.
   - Make the daily number visible and reviewable.

5. **Add qualification rules**
   - Pull target personas and exclusions from `Offer/personas.md` when present.
   - Include skip rules so the target does not become raw-volume spam.

6. **Add review cadence**
   - Weekly review by prospects contacted, accepted invitations, replies, qualified opportunities, booked calls/trials, and paid conversions.
   - If actual conversion is below the model, improve targeting/copy before increasing volume.

7. **Persist**
   - Save the operational goal to `goal.md` when the request is operational or the user asks to create/update the objective.
   - Keep frontmatter lightweight and compatible with Obsidian.

## Questions To Ask

Ask only what is missing. Start with these:

- What result do we want, by what date?
- What is the current offer/pricing or average deal value?
- How many days per week will you prospect?
- Do we know current conversion rates?

If the user gives partial rates, use them and keep defaults only for unknown steps.

## Quality Bar

- Be direct: give the number.
- Show the formula enough to make the goal credible.
- Keep the objective motivating, not crushing.
- Use realistic buffers.
- Distinguish strict minimum from operating target.
- Do not hide uncertainty. If a lower-funnel number is guessed, mark it as an assumption to review weekly.

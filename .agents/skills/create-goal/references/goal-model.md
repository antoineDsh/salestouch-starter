# Goal Model And Templates

Use this reference when creating or updating `goal.md`.

## Inputs

Collect or infer:

- `result_target`: target revenue, pipeline, booked calls, trials, or qualified opportunities.
- `period_start` and `period_end`.
- `prospecting_days_per_week`.
- `average_deal_value` or current pricing.
- `plan_mix` if multiple plans exist.
- funnel assumptions.

## Starter Funnel Defaults

Use these only when the user has no better data:

```text
acceptance_rate = 30%
reply_rate_after_acceptance = 20%
qualified_opportunity_rate_from_replies = 25%
paid_rate_from_qualified_opportunities = 20%
contact_to_paid = 0.30%
```

Replace these assumptions with real metrics as soon as the user has data.

## Result To Customer Formula

For a revenue target:

```text
customers_needed = ceil(revenue_target / average_deal_value)
```

For a target with multiple plans:

```text
average_revenue_per_customer =
  plan_a_share * plan_a_price
  + plan_b_share * plan_b_price
  + plan_c_share * plan_c_price

customers_needed = ceil(revenue_target / average_revenue_per_customer)
```

For a call, trial, or qualified opportunity goal, use the target directly and work backward from the relevant funnel stage.

## Prospecting Formula

For a full LinkedIn outbound funnel:

```text
contact_to_paid =
  acceptance_rate
  * reply_rate_after_acceptance
  * qualified_opportunity_rate_from_replies
  * paid_rate_from_qualified_opportunities
```

Prospects needed:

```text
qualified_prospects_needed = ceil(customers_needed / contact_to_paid)
```

Daily strict minimum:

```text
strict_daily = ceil(qualified_prospects_needed / prospecting_days)
```

Operating daily target:

```text
operating_daily = round up strict_daily to the next 5 or 10
```

## Scenario Table

Include this when assumptions matter.

```markdown
| Scenario | Key Assumption | Customers / Opportunities Needed | Prospects Needed |
|---|---:|---:|---:|
| Conservative | [assumption] | [N] | [N] |
| Target | [assumption] | [N] | [N] |
| Strong | [assumption] | [N] | [N] |
```

Compute each scenario so the output is not misleading.

## goal.md Template

```markdown
---
type: prospecting-goal
status: active
area: "[[SalesTouch]]"
updated: "[[YYYY-MM-DD]]"
period: "YYYY-MM"
---

# Prospecting Goal - [Period]

## Result Goal

Generate **[result_target]** for **[offer/product]** by **[date/period]**.

## Business Target

Primary planning target:

- **[N] customers/opportunities/calls/trials** total.
- Expected business impact: **[amount or outcome]**.

## Prospecting Target

From [[YYYY-MM-DD]] to [[YYYY-MM-DD]], there are **[N] prospecting days**.

Daily target:

- **[N] qualified prospects contacted per day**.

Period target:

- **[N] qualified prospects contacted**.

## Funnel Assumptions

- Invitation acceptance: **[X]%**.
- Reply rate after acceptance/message: **[X]%**.
- Qualified opportunity rate from replies: **[X]%**.
- Paid conversion from qualified opportunities: **[X]%**.
- Total paid conversion from contacted prospect: about **[X]%**.

Model:

```text
[N] qualified prospects contacted
-> [N] accepted invitations
-> [N] replies
-> [N] qualified opportunities
-> [N] paid customers or target outcomes
```

## Daily Operating Goal

Every prospecting day:

- Find enough relevant LinkedIn sources.
- Import or refresh qualified prospects.
- Contact **[N] qualified prospects**.
- Process accepted invitations and replies.

## Qualification Rules

Prioritize:

1. [ICP]

Skip:

- [Exclusion]

## Review Cadence

Every 7 days, review:

- Prospects contacted.
- Accepted invitations.
- Replies.
- Qualified opportunities.
- Booked calls/trials.
- Paid conversions.
- Actual conversion rate vs model.
```

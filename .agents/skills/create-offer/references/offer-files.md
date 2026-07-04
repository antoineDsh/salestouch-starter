# Offer File Structure

Use these files when creating or refining an offer in the SalesTouch Prospection folder.

## Files To Read First

- `AGENTS.md`: local operating rules and product constraints.
- `goal.md`: operational goal when present.
- `Offer/offer.md`: product, promise, core offer, included/not promised, CTA, pricing source.
- `Offer/personas.md`: ICP, priority order, bad fits, qualification and skip rules.
- `Offer/positioning.md`: category, differentiation, words to use/avoid, proof posture.
- `References/Messages/`: send-ready outreach, follow-up, setup, and test messages.
- `References/Conversation/`: snippets for explanations, objections, comparisons, and FAQs.

## Files To Update

Prefer these files instead of `AGENTS.md` for offer work:

- Update `Offer/offer.md` for what is sold, onboarding workflow, current offer status, CTA, and promise boundaries.
- Update `Offer/personas.md` for target segments, priority order, qualification signals, bad fits, and skip rules.
- Update `Offer/positioning.md` for category, differentiation, competitor framing, proof posture, and words to use/avoid.
- Update `References/Messages/` only when a send-ready message changes.
- Update `References/Conversation/` only when a reusable objection/comparison/explanation changes.

Use `AGENTS.md` only for durable agent behavior that must guide future sessions, not for ordinary offer notes.

## Offer Template

Use this structure inside `Offer/offer.md`:

```markdown
---
type: offer
status: draft
area: "[[SalesTouch]]"
updated: "[[YYYY-MM-DD]]"
---

# Offer

## Product

[What the product is, in one or two concrete sentences.]

## Promise

[The believable transformation or operational result.]

## Core Offer

[Delivery model, primary buyer, and what they get.]

## Included

- [Concrete capability]
- [Concrete workflow]

## Onboarding Workflow

1. [First action]
2. [Second action]
3. [Third action]

## Not Promised

- [Avoided claim]
- [Boundary]

## Main CTA

[Current next step.]

## Pricing Source

Verify the current source before mentioning any price.

## Offer Status

[Current commercial constraints and outdated claims to avoid.]
```

## Personas Template

Use this structure inside `Offer/personas.md`:

```markdown
---
type: personas
status: draft
area: "[[SalesTouch]]"
updated: "[[YYYY-MM-DD]]"
---

# Personas

## Priority Personas

### [Persona]

- Signal: [How to identify them]
- Pain: [Why they care]
- Angle: [How to pitch]
- Offer fit: [Why this is a good or bad segment]

## Secondary Good Fits

- [Segment]

## Priority Order

1. [Best ICP]
2. [Second ICP]

## Bad Fits

- [Excluded segment]

## Qualification Skip Rules

Skip a prospect when:

- [Concrete visible rule]

## Competitor Exclusion

[Rule for excluding competitors.]
```

## Positioning Template

Use this structure inside `Offer/positioning.md`:

```markdown
---
type: positioning
status: draft
area: "[[SalesTouch]]"
updated: "[[YYYY-MM-DD]]"
---

# Positioning

## Category

[Category and what it is not.]

## Primary Positioning

[One-line market-facing positioning.]

## Differentiation

### Vs [Competitor Category]

- [Concrete difference]

## Core Belief

[The belief behind the product.]

## Proof Posture

[What can and cannot be claimed today.]

## Words To Use

- [Term]

## Words To Avoid

- [Term]
```

## Research Checklist

When researching an offer, collect:

- Current product headline, subheadline, CTA, and pricing from the site.
- Current offer model: free trial, subscription, one-time, services, demo, self-serve.
- Top use cases and onboarding path.
- Direct competitors and their positioning.
- Adjacent competitors and substitutes.
- Target customers shown in copy, testimonials, logos, case studies, or docs.
- Claims that require proof: ROI, reply rates, meetings, safety, speed, revenue.
- Risk claims to avoid or phrase carefully.
- Buying triggers and disqualification signals.

## Output Shape

Default response after research:

```markdown
**Offer v0**
[One-line positioning.]

**Best ICP**
[Priority buyer and why.]

**First Workflow**
1. ...

**Differentiation**
- ...

**Do Not Target**
- ...

**Competitors**
- Direct: ...
- Adjacent: ...
- Substitutes: ...

**Proof Posture**
[What is true today and what to collect next.]

**Questions**
1. [Only the most important remaining question]
```

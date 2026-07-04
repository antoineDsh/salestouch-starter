# SalesTouch Starter

A public starter workspace for running LinkedIn prospecting workflows with SalesTouch and an AI agent.

## What's Included

- `crm.sqlite`: empty starter CRM database with the SalesTouch lead schema.
- `AGENTS.md`: workspace instructions for AI agents.
- `.agents/skills/`: reusable workflows for imports, outreach, replies, offer setup, and goal setup.
- `Offer/`: empty files for the user's offer, personas, and positioning.
- `References/`: empty message and conversation reference files.
- `Automatisations/`: distributable automation instructions, including the LinkedIn outreach runner.

## First Setup

1. Install and authenticate the SalesTouch MCP.
2. Fill `Offer/offer.md`, `Offer/personas.md`, and `Offer/positioning.md`.
3. Fill `goal.md`.
4. Add approved outreach copy under `References/Messages/`.
5. Import leads into `crm.sqlite`.
6. Run the relevant skill or automation instructions with your AI agent.

Live LinkedIn actions must go through the SalesTouch MCP. Do not mark leads as contacted from local database edits alone.

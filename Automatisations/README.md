# Automatisations

This folder contains distributable automation instructions for a SalesTouch starter workspace.

## Included

- `linkedin_outreach_runner.md`: the recurring LinkedIn outreach runner protocol.

## Recommended Use

Run the outreach runner only after:

1. SalesTouch MCP is installed and authenticated.
2. LinkedIn is connected.
3. `Offer/`, `goal.md`, and `References/` contain the user's current offer, personas, and message copy.
4. `crm.sqlite` contains imported leads with LinkedIn identifiers.

The runner must use live SalesTouch MCP actions before updating the local CRM. A local DB update alone is never a successful outreach outcome.

# Session — ERP-136 model endpoint authentication

Date: 2026-12-08
Tickets Touched: ERP-136

## Decisions

- Modal proxy tokens, one for the live platform and one for CI; no application code change.

## Implementation Summary

- Both Modal apps redeployed with `requires_proxy_auth=True`; callers configured; verified live.
- Found that the hourly uptime probe, combined with the 900 s scale-down window, caused most of the
  GPU spend (about USD 3.50 a day). Details in the ticket.

## Blockers

- About USD 28 of the USD 30 monthly credit was already used on 2026-12-08.

## Next Steps

- Remove the `modal-ollama-health` check; add the token in Langfuse.
- Decide whether to shorten `scaledown_window`.
- Push `erp-136` and merge, so a redeploy from `main` cannot reopen the endpoint.

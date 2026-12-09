# Session — ERP-137 idle window

Date: 2026-12-09
Tickets Touched: ERP-137

## Decisions

- Idle window 900 s to 300 s; always-warm stays rejected. Spend limit stays USD 0 so credit exhaustion
  stops the apps instead of charging the card (owner's decision to change).

## Implementation Summary

- `deploy/modal_ollama.py` and a test for the window; production app redeployed from this branch.
- Langfuse evaluator confirmed working with its token (200 from the evaluator's address at 15:24 IST).

## Next Steps

- Check the Modal billing page again in a few days.

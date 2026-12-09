# Session — ERP-138 passage context

Date: 2026-12-09
Tickets Touched: ERP-137, ERP-138

## Decisions

- Label every passage with its document name and section path when embedding, reranking and prompting;
  stored text unchanged. The old trailing source line is replaced, not duplicated.
- Model server idle window cut to 300 s (ERP-137, PR #98).

## Implementation Summary

- New `app/ingestion/context.py` (bounded, single-line label) and test-first changes in three callers.

## Next Steps

- After merge: deploy to the VM, re-upload the fund documents, re-run the 15 questions on both
  settings, record scores in `evals/fund_test/RESULTS.md` (agentic-ai repository).

## Result

- Deployed to the VM; baseline re-run: default 6 to 12 of 15, tuned 9 to 11 of 15 (one run, graded by
  Claude). Gate sits on the threshold, so a harder question set comes next.

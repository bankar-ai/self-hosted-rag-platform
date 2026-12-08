# Session — ERP-117 upload filename fix

Date: 2026-12-08
Tickets Touched: ERP-117

## Decisions

- Deployed without pushing to GitHub, as `main` plus one commit copied to the VM as a git bundle.

## Implementation Summary

- Added `app/ingestion/filenames.py`; the temporary upload path no longer uses the client's name.
- 638 tests pass. Verified live with a throwaway account, since deleted.

## Blockers

- None.

## Next Steps

- Push so that `main` on GitHub contains commit `503319e` before the next pull on the VM.

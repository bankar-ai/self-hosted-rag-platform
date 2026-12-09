# Session 2026-12-09: ERP-139 spike and fix

Spike against the live docling service confirmed the riskometer text is lost in docling's markdown (Gamma),
or kept only after an image marker (Alpha). Implemented option B: append native text-layer lines that docling
missed, skipping lines repeated across pages. Tests first (failing import), then green; mypy and ruff clean.
Not yet deployed or re-run end to end.

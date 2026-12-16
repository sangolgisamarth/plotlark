# Contributing

1. `pip install -e ".[test]"` and run `pytest`. For the dashboard JavaScript tests also run `npm install jsdom`
   in the project folder (they are skipped without it).
   Every bug fix needs a regression test in `tests/test_regressions.py` that fails before the fix.
2. A chart is **not advertised** until its backend, validation, docs and tests are complete:
   register it in `src/plotlark/visualization/` with `add(...)`, give it an `example=`, and the generic
   suite in `tests/test_registry.py` checks the ten requirements from the spec automatically.
3. Regenerate the catalog: `plotlark --catalog-md > docs/chart-catalog.md` (a test fails if it is stale).
4. Keep core dependencies minimal; anything else is an optional extra.
5. No network calls, telemetry, `eval`/`exec`, or AI-service integrations in the core package
   (a test scans for these).
6. Documentation must describe features in our own words. Do not compare with, or imply endorsement
   by, other products, and do not use other companies' product names as feature labels.

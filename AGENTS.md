# Agent rules

Read `README.md` first. Each rule below says what enforces it.

| Rule | What enforces it |
|---|---|
| Publish only live data. When a source fails or is stale, stop and write nothing. `offline.py` is for tests and previews only. | `build.py` returns 1 on `SourceError` before writing. Test: `test_a_failing_or_stale_source_writes_nothing`. |
| AI-written text (reviews) goes live only after the owner approves it in chat. Set `approved_on` only then. | `approved_review()` drops reviews without `approved_on`. Test: `test_only_approved_reviews_are_published`. |
| A field the page reads must be in `build.py`'s output and in `web/app.js` in the same commit. | `test_offline_build_writes_the_shape_the_page_reads`. |
| Affiliate links never change the ranking and always show as partner links with `rel="sponsored"`. | Judgment, and the disclosure text in `app.js`. |
| Merge, make the repo public, or deploy only after the owner says so in chat. | Judgment. |
| After a UI change, look at the page at 375, 820 and 1440 px wide. | Judgment. |

Before you push:

```bash
pytest -q tests
```

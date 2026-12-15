# APL Logistics Project History

This log records material project checkpoints. Newest entries first.

## 2026-12-15 — Reviewer validation checkpoint
- Inspected repository metadata, branches, draft PR #1, current app source, requirements and README.
- Confirmed `main` is unchanged; `reviewer-validation-fixes` is 11 commits ahead of main and not behind.
- Confirmed PR #1 is open, draft and mergeable; no merge or deployment has occurred.
- Reviewed the updated 1,516-line `app.py` and verified that the dashboard defines 8 sections.
- Confirmed reviewer financial basis: Gross Sales = `Sales`; Net Revenue = `Order Item Total`; profit = sum of `Order Profit Per Order` at item-line level.
- Confirmed recorded validation evidence on the original 180,519 × 40 source: 0 gross-sales formula mismatches, 0 net-sales formula mismatches within 0.011 tolerance, and 180,519/180,519 profit-ratio comparisons within 0.006 tolerance.
- Confirmed the source has no `Order Id`; unique-order deduplication must not be claimed.
- Identified remaining work: run against the exact privacy-safe gzip file, test all sections/filters/downloads, reconcile stale README financial KPIs, and verify the production runtime.
- Browser inspection of the Streamlit URL was not available through the current browser route.
- Added the continuity checkpoint files on the working branch only. No application code or production branch was changed.

## 2026-12-15 — Financial calculation reviewer fixes
- Rebased revenue and margin on net revenue (`Order Item Total`), retaining gross sales separately.
- Removed unsupported Order Id-based deduplication assumptions.
- Added independent profit-ratio and gross/net formula checks.
- Updated customer, product, category, market, region, discount-band and management profitability summaries.
- Clarified imported historical audit figures versus live checks.
- Fixed a syntax error in the historical formula-audit heading.
- See PR: https://github.com/rahulvarma137/rahul-supply-chain-dashboard/pull/1

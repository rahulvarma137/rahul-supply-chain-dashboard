# APL Logistics Project Status

Last verified: 2026-12-15 (Asia/Kolkata)

## Source of truth
- GitHub repository: https://github.com/rahulvarma137/rahul-supply-chain-dashboard
- Production branch: `main`
- Working branch: `reviewer-validation-fixes`
- Open pull request: https://github.com/rahulvarma137/rahul-supply-chain-dashboard/pull/1
- PR state: Open, draft, mergeable; not merged.
- PR head SHA: use the live head SHA shown on PR #1; do not rely on a copied SHA.
- Streamlit deployment: https://rahul-supply-chain-intelligence.streamlit.app/

## Current phase
Phase 1 — reviewer financial-calculation and data-quality validation.

## Verified findings from the PR record
- Source dataset: 180,519 rows × 40 columns.
- Gross Sales (`Sales`): 36,784,734.31.
- Net Revenue (`Order Item Total`): 33,054,402.04.
- Item-line source profit (`Order Profit Per Order`): 3,966,902.97.
- Net Profit Margin: 12.0011%.
- Gross-sales formula mismatches: 0.
- Net-sales formula mismatches within 0.011 tolerance: 0.
- Profit-ratio comparisons within 0.006 tolerance: 180,519 / 180,519.
- Group totals reconcile at customer, product, category, market and region levels.
- Source has no `Order Id`; do not claim unique-order deduplication or order-level totals.

## Current code state
- The working branch contains reviewer fixes in `app.py`.
- Dashboard has 8 sections.
- Profitability uses item-line profit and net revenue.
- CVI is documented as a relative profitability index, not CLV.
- Management Insights is explicitly full-dataset and independent of sidebar filters.
- Historical 15-step audit figures are identified as imported workbook evidence.
- Live financial and operational checks are included in the app.

## Not yet verified
- The exact deployed `APL_Logistics_Public_Safe.csv.gz` has not yet been run through the updated app in a real Streamlit runtime.
- All 8 sections, every filter combination and CSV downloads have not yet passed end-to-end tests.
- The public Streamlit URL could not be inspected through the current browser test route.
- No merge to `main` or production deployment has been performed.

## Safety rules
- Keep PR #1 in draft until runtime validation passes.
- Do not merge, push to `main`, or change production deployment without explicit user approval.
- Do not delete or replace source datasets until repository contents and privacy implications are checked.
- Keep GitHub as the single source of truth; update this file, `PROJECT_HISTORY.md`, and `NEXT_TASK.md` at meaningful checkpoints.

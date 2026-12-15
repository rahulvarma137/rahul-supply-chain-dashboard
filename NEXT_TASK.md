# APL Logistics — Next Task

Current phase: Phase 1 reviewer validation.

## Immediate next task
Run the updated Streamlit app against the exact repository privacy-safe file:
`APL_Logistics_Public_Safe.csv.gz`

Do not use the original raw CSV as a substitute for this test.

## Test sequence
1. Verify the gzip file exists on the PR head and is the intended privacy-safe dataset.
2. Load it with the same `load_data()` path and dependency versions used by Streamlit.
3. Confirm expected shape, required columns, numeric parsing, missing cells, exact duplicates and privacy-column exclusion.
4. Recalculate and compare:
   - Gross Sales = sum(`Sales`)
   - Net Revenue = sum(`Order Item Total`)
   - Profit = sum(`Order Profit Per Order`)
   - Net margin = profit / net revenue × 100
   - Sales = product price × quantity, tolerance 0.011
   - Order Item Total = Sales − Order Item Discount, tolerance 0.011
   - Profit / Order Item Total versus Order Item Profit Ratio, tolerance 0.006
5. Reconcile customer, product, category, market and region group totals to full-file totals.
6. Run all 8 dashboard sections with default filters and representative single/multiple filters.
7. Test each CSV download and confirm no private columns are included.
8. Check Streamlit logs for runtime exceptions and verify the deployed app only after approval to merge/deploy.

## Documentation correction
The current README still reports the old figures as revenue/margin:
- Revenue 36.78M
- Margin 10.78%

After exact gzip validation, update README to distinguish:
- Gross Sales: 36.78M
- Net Revenue: 33.05M
- Total Profit: 3.97M
- Net Profit Margin: 12.00%

## Release gate
Keep PR #1 as draft. Do not merge into `main` or trigger production deployment until exact-file and end-to-end checks pass and the user explicitly approves.

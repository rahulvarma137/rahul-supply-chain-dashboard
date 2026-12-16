# Rahul Supply Chain Intelligence Dashboard

**An End-to-End Data Analytics & Business Intelligence Project**

🔗 **Live Dashboard:** https://rahul-supply-chain-intelligence.streamlit.app/  
💻 **GitHub Repository:** https://github.com/rahulvarma137/rahul-supply-chain-dashboard

## Project Overview

This project analyzes supply chain business operations to identify revenue trends, profitability patterns, customer contributions, product performance, discount patterns, and regional business performance.

The project uses Python, Pandas, Plotly, and Streamlit to transform raw operational data into actionable business insights through an interactive dashboard.

## Dataset Information

- Total Records: 180,519
- Privacy-safe dataset columns: 30
- Bundled privacy-safe gzip dataset: approximately 6.6 MiB
- Customer identifiers: Anonymized
- Missing Values in Public Dataset: 0

## Key Analysis Modules

1. Data Cleaning and Quality Validation
2. Revenue and Profit Analysis
3. Product and Category Profitability
4. Customer Contribution Analysis
5. Discount Impact Analysis
6. Market and Regional Profitability
7. Interactive Business Intelligence Dashboard
8. Streamlit Application Development and Deployment

## Dashboard Features

- Gross Sales, Net Revenue, item-line profit and net profit margin KPI cards
- Product-wise and category-wise analysis
- Customer contribution and profitability analysis
- Discount performance analysis
- Market and regional comparisons
- Delivery status and shipping mode analysis
- Interactive filters for business exploration
- Colorful charts with smooth transitions and point/box/lasso selection; selected chart values appear in a summary table
- Management insights calculated from the complete dataset, independent of sidebar filters
- Live checks for financial reconciliation, discount validity, shipping durations, and delivery status
- Privacy-safe filtered CSV exports

## Key Business Metrics

| Metric | Result |
|---|---:|
| Gross Sales | Sum of `Sales` (before discounts), calculated live |
| Net Revenue | Sum of `Order Item Total` (after discounts), calculated live |
| Item-line Profit | Sum of `Order Profit Per Order`, calculated live |
| Net Profit Margin | Item-line Profit ÷ Net Revenue × 100, calculated live |
| Total Records | 180,519 |
| Unique Customers | 20,652 |
| Products | 118 |
| Categories | 50 |
| Markets | 5 |
| Regions | 23 |

## Data Interpretation and Review Notes

- The Customer Value Index is a relative profitability score for the selected records, not Customer Lifetime Value (CLV) or a forecast.
- Gross Sales is calculated from `Sales`; Net Revenue is calculated from `Order Item Total` after discounts. Reported profit is summed from `Order Profit Per Order` at item-line/source-row level. `Customer_Key` is a pseudonymized customer identifier, not an order ID; the source has no `Order Id`, so no unique-order deduplication or order-level profit total is claimed.
- Management insights, dataset profile and data-quality checks use the complete loaded dataset and are independent of sidebar filters.
- The dashboard validates gross-sales arithmetic, net-revenue arithmetic, item-line profit-ratio consistency, missing or invalid financial values, quantity, discount and delivery-risk values, shipping durations, and delivery statuses. Rounding tolerances are documented in the live checks. It does not silently correct source records.
- The customer identifier in `Supply_Chain_Cleaned.csv` is pseudonymized; direct customer names, addresses, and original IDs are not included.

## Validation

Run the automated checks with:

```bash
python -m unittest discover -s tests -v
```

The app smoke test loads the exact bundled privacy-safe gzip dataset, checks all eight dashboard tabs, and verifies that the four CSV download links are generated. Tests also verify the gzip schema and anonymization, financial formula checks, chart-selection behavior, data-quality checks and privacy-safe CSV serialization. GitHub Actions runs the compile and test suite for pushes and pull requests.

## Technology Stack

- Python
- Pandas
- NumPy
- Plotly
- Streamlit
- Google Colab
- GitHub
- Streamlit Community Cloud

## Run Locally

Clone the repository:

```bash
git clone https://github.com/rahulvarma137/rahul-supply-chain-dashboard.git
cd rahul-supply-chain-dashboard
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Run the application:

```bash
streamlit run app.py
```

## Business Value

The dashboard helps explore revenue concentration, product profitability, customer contribution, discount performance, and geographical business performance to support data-driven decision-making.

## Project Author

**Rahul Varma**

Data Analytics | Python | Business Intelligence | Dashboard Development

---

**Live Project:** https://rahul-supply-chain-intelligence.streamlit.app/

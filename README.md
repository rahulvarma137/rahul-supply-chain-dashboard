# Rahul Supply Chain Intelligence Dashboard

**An End-to-End Data Analytics & Business Intelligence Project**

🔗 **Live Dashboard:** https://rahul-supply-chain-intelligence.streamlit.app/  
💻 **GitHub Repository:** https://github.com/rahulvarma137/rahul-supply-chain-dashboard

## Project Overview

This project analyzes supply chain business operations to identify revenue trends, profitability patterns, customer contributions, product performance, discount patterns, and regional business performance.

The project uses Python, Pandas, Plotly, and Streamlit to transform raw operational data into actionable business insights through an interactive dashboard.

## Dataset Information

- Total Records: 180,519
- Analytical Columns: 13
- Dataset Size: Approximately 24.2 MiB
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

- Revenue, profit and profit margin KPI cards
- Product-wise and category-wise analysis
- Customer contribution and profitability analysis
- Discount performance analysis
- Market and regional comparisons
- Delivery status and shipping mode analysis
- Interactive filters for business exploration
- Management insights scoped to the current filter selection
- Live checks for financial reconciliation, discount validity, shipping durations, and delivery status
- Privacy-safe filtered CSV exports

## Key Business Metrics

| Metric | Result |
|---|---:|
| Total Revenue | 36.78 Million |
| Total Profit | 3.97 Million |
| Overall Profit Margin | 10.78% |
| Total Records | 180,519 |
| Unique Customers | 20,652 |
| Products | 118 |
| Categories | 50 |
| Markets | 5 |
| Regions | 23 |

## Data Interpretation Notes

- The Customer Value Index is a relative profitability score for the selected records, not Customer Lifetime Value (CLV) or a forecast.
- Revenue and reported profit are summed across source rows. The privacy-safe dashboard data has no unique order identifier, so order-level deduplication and repeated-profit verification are not possible.
- Live quality checks are calculated from the dashboard dataset. The 15-step audit figures are transcribed from an external workbook and are labeled separately; they may describe a different source snapshot.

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

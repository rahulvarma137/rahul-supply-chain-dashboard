# Rahul Supply Chain Intelligence Dashboard

**An End-to-End Data Analytics & Business Intelligence Project**

🔗 **Live Dashboard:** https://rahul-supply-chain-intelligence.streamlit.app/  
💻 **GitHub Repository:** https://github.com/rahulvarma137/rahul-supply-chain-dashboard

## Project Overview

This project analyzes supply chain business operations to identify revenue trends, profitability patterns, customer contributions, product performance, discount patterns, and regional business performance.

The project uses Python, Pandas, Plotly, and Streamlit to transform raw operational data into actionable business insights through an interactive dashboard.

## Dataset Information

- Total Records: 180,519
- Analytical Columns: 12
- Dataset Size: Approximately 23.24 MB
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

## Key Business Metrics

| Metric | Result |
|---|---:|
| Gross Sales | Calculated live from `Sales` |
| Net Revenue | Calculated live from `Order Item Total` (after discounts) |
| Total Profit | Calculated live from `Order Profit Per Order` (item-line basis) |
| Net Profit Margin | Total item-line profit ÷ Net Revenue × 100 |
| Total Records | 180,519 |
| Unique Customers | 20,652 |
| Products | 118 |
| Categories | 50 |
| Markets | 5 |
| Regions | 23 |

> Financial figures are calculated from the selected dataset at runtime. Earlier headline revenue and margin figures used a different sales basis and should not be compared directly with the current net-revenue KPIs.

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

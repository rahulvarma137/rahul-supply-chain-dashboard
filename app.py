
import streamlit as st
import pandas as pd
import plotly.express as px
import os

st.set_page_config(
    page_title="Rahul Supply Chain Intelligence",
    page_icon="📊",
    layout="wide"
)

DATA_PATH = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "Supply_Chain_Cleaned.csv"
)

@st.cache_data
def load_data():
    return pd.read_csv(DATA_PATH, encoding="utf-8")

df = load_data()

# -------------------------------
# HEADER
# -------------------------------

st.title("📊 Rahul Supply Chain Intelligence Dashboard")
st.caption("Customer | Product | Profitability | Market | Operations")

st.divider()

# -------------------------------
# SIDEBAR FILTERS
# -------------------------------

st.sidebar.header("Dashboard Filters")

def filter_options(column):
    return ["All"] + sorted(df[column].dropna().unique().tolist())

market = st.sidebar.selectbox("Market", filter_options("Market"))
segment = st.sidebar.selectbox("Customer Segment", filter_options("Customer Segment"))
category = st.sidebar.selectbox("Category", filter_options("Category Name"))
delivery = st.sidebar.selectbox("Delivery Status", filter_options("Delivery Status"))
shipping = st.sidebar.selectbox("Shipping Mode", filter_options("Shipping Mode"))

filtered = df.copy()

if market != "All":
    filtered = filtered[filtered["Market"] == market]

if segment != "All":
    filtered = filtered[filtered["Customer Segment"] == segment]

if category != "All":
    filtered = filtered[filtered["Category Name"] == category]

if delivery != "All":
    filtered = filtered[filtered["Delivery Status"] == delivery]

if shipping != "All":
    filtered = filtered[filtered["Shipping Mode"] == shipping]

# -------------------------------
# KPI CARDS
# -------------------------------

revenue = filtered["Sales"].sum()
profit = filtered["Order Profit Per Order"].sum()
records = len(filtered)
margin = profit / revenue * 100 if revenue else 0
customers = filtered["Customer_Key"].nunique()
products = filtered["Product Name"].nunique()

st.subheader("Business Performance KPIs")

c1, c2, c3 = st.columns(3)
c1.metric("Total Revenue", f"{revenue:,.2f}")
c2.metric("Total Profit", f"{profit:,.2f}")
c3.metric("Profit Margin", f"{margin:.2f}%")

c4, c5, c6 = st.columns(3)
c4.metric("Total Records", f"{records:,}")
c5.metric("Total Customers", f"{customers:,}")
c6.metric("Total Products", f"{products:,}")

st.divider()

# -------------------------------
# MARKET PERFORMANCE
# -------------------------------

st.subheader("Market Performance")

market_data = (
    filtered.groupby("Market", as_index=False)
    .agg(
        Revenue=("Sales", "sum"),
        Profit=("Order Profit Per Order", "sum")
    )
)

left, right = st.columns(2)

with left:
    fig = px.bar(
        market_data,
        x="Market",
        y="Revenue",
        title="Market-wise Revenue",
        color="Market"
    )
    st.plotly_chart(fig, use_container_width=True)

with right:
    fig = px.bar(
        market_data,
        x="Market",
        y="Profit",
        title="Market-wise Profit",
        color="Market"
    )
    st.plotly_chart(fig, use_container_width=True)

# -------------------------------
# PRODUCT PERFORMANCE
# -------------------------------

st.subheader("Product Performance")

product_data = (
    filtered.groupby("Product Name", as_index=False)
    .agg(
        Revenue=("Sales", "sum"),
        Profit=("Order Profit Per Order", "sum"),
        Quantity=("Order Item Quantity", "sum")
    )
)

top_products = product_data.nlargest(10, "Revenue")

fig = px.bar(
    top_products.sort_values("Revenue"),
    x="Revenue",
    y="Product Name",
    orientation="h",
    title="Top 10 Products by Revenue"
)
st.plotly_chart(fig, use_container_width=True)

# -------------------------------
# CATEGORY PERFORMANCE
# -------------------------------

st.subheader("Category Performance")

category_data = (
    filtered.groupby("Category Name", as_index=False)
    .agg(
        Revenue=("Sales", "sum"),
        Profit=("Order Profit Per Order", "sum")
    )
)

fig = px.bar(
    category_data.nlargest(10, "Revenue"),
    x="Category Name",
    y=["Revenue", "Profit"],
    barmode="group",
    title="Top 10 Categories: Revenue vs Profit"
)
st.plotly_chart(fig, use_container_width=True)

# -------------------------------
# CUSTOMER SEGMENT
# -------------------------------

st.subheader("Customer Segment Analysis")

segment_data = (
    filtered.groupby("Customer Segment", as_index=False)
    .agg(
        Revenue=("Sales", "sum"),
        Profit=("Order Profit Per Order", "sum")
    )
)

fig = px.bar(
    segment_data,
    x="Customer Segment",
    y=["Revenue", "Profit"],
    barmode="group",
    title="Customer Segment Performance"
)
st.plotly_chart(fig, use_container_width=True)

# -------------------------------
# DISCOUNT ANALYSIS
# -------------------------------

st.subheader("Discount Performance")

discount_data = filtered.copy()
discount_data["Discount Band"] = pd.cut(
    discount_data["Order Item Discount Rate"] * 100,
    bins=[-0.01, 0, 5, 10, 15, 20, 25],
    labels=["No Discount", "0-5%", "5-10%", "10-15%", "15-20%", "20-25%"]
)

discount_summary = (
    discount_data.groupby("Discount Band", observed=False)
    .agg(
        Revenue=("Sales", "sum"),
        Profit=("Order Profit Per Order", "sum")
    )
    .reset_index()
)

fig = px.bar(
    discount_summary,
    x="Discount Band",
    y=["Revenue", "Profit"],
    barmode="group",
    title="Discount Band Performance"
)
st.plotly_chart(fig, use_container_width=True)

# -------------------------------
# SHIPPING ANALYSIS
# -------------------------------

st.subheader("Shipping Mode Analysis")

shipping_data = (
    filtered.groupby("Shipping Mode", as_index=False)
    .agg(
        Revenue=("Sales", "sum"),
        Profit=("Order Profit Per Order", "sum"),
        Records=("Sales", "count")
    )
)

fig = px.bar(
    shipping_data,
    x="Shipping Mode",
    y="Profit",
    color="Shipping Mode",
    title="Shipping Mode-wise Profit"
)
st.plotly_chart(fig, use_container_width=True)

# -------------------------------
# DATA TABLE
# -------------------------------

st.subheader("Filtered Dataset Preview")

st.dataframe(
    filtered.head(100),
    use_container_width=True
)

st.caption(
    f"Showing first 100 records out of {len(filtered):,} filtered records."
)

st.success("Dashboard application loaded successfully.")

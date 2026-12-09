import os
import streamlit as st
import pandas as pd
import plotly.express as px
st.set_page_config(page_title='APL Logistics | Supply Chain Intelligence', page_icon='📊', layout='wide')
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_CANDIDATES = [os.path.join(BASE_DIR, 'APL_Logistics_Public_Safe.csv.gz'), os.path.join(BASE_DIR, 'data', 'APL_Logistics_Public_Safe.csv.gz'), os.path.join(BASE_DIR, 'APL_Logistics(1).csv'), os.path.join(BASE_DIR, 'APL_Logistics.csv'), os.path.join(BASE_DIR, 'data', 'APL_Logistics(1).csv'), os.path.join(BASE_DIR, 'data', 'APL_Logistics.csv')]
PRIVATE_COLUMNS = ['Customer Fname', 'Customer Lname', 'Customer Street', 'Customer Zipcode', 'Customer City', 'Customer State', 'Customer Country', 'Customer Id', 'Order Customer Id', 'Latitude', 'Longitude']
REQUIRED_COLUMNS = ['Sales', 'Order Profit Per Order', 'Order Item Quantity', 'Product Name', 'Category Name', 'Market', 'Customer Segment', 'Delivery Status', 'Shipping Mode', 'Order Item Discount Rate', 'Order Region', 'Order Country', 'Order Status', 'Days for shipping (real)', 'Days for shipment (scheduled)']

@st.cache_data(show_spinner='Loading APL Logistics source data...')
def load_data(path):
    last_error = None
    for encoding in ('utf-8-sig', 'cp1252', 'latin1', 'utf-8'):
        try:
            data = pd.read_csv(path, encoding=encoding, low_memory=False)
            break
        except UnicodeDecodeError as exc:
            last_error = exc
    else:
        raise last_error
    missing = [c for c in REQUIRED_COLUMNS if c not in data.columns]
    if missing:
        raise ValueError(f'Required source columns missing: {missing}')
    source_column_count = len(data.columns)
    numeric_cols = ['Sales', 'Order Profit Per Order', 'Order Item Quantity', 'Order Item Discount Rate', 'Order Item Discount', 'Days for shipping (real)', 'Days for shipment (scheduled)', 'Order Item Profit Ratio', 'Order Item Product Price', 'Order Item Total', 'Product Price', 'Benefit per order', 'Sales per customer']
    for col in numeric_cols:
        if col in data.columns:
            data[col] = pd.to_numeric(data[col], errors='coerce')
    if 'Customer_Key' not in data.columns:
        if 'Customer Id' not in data.columns:
            raise ValueError('Dataset must contain Customer_Key or Customer Id.')
        data['Customer_Key'] = pd.factorize(data['Customer Id'], sort=True)[0] + 1
    data['Shipping Delay (Days)'] = data['Days for shipping (real)'] - data['Days for shipment (scheduled)']
    data['Discount (%)'] = data['Order Item Discount Rate'] * 100
    data = data.drop(columns=[c for c in PRIVATE_COLUMNS if c in data.columns], errors='ignore')
    data.attrs['source_column_count'] = source_column_count
    return data
data_path = next((p for p in DATA_CANDIDATES if os.path.exists(p)), None)
st.title('📊 APL Logistics | Supply Chain Intelligence')
st.caption('Customer Profitability • Product Performance • Discount Diagnostics • Market & Operations')
if data_path is None:
    st.error('APL_Logistics_Public_Safe.csv.gz not found. Put the privacy-safe CSV beside app.py, or inside the data/ folder.')
    st.stop()
try:
    df = load_data(data_path)
except Exception as exc:
    st.error(f'Dataset could not be loaded: {exc}')
    st.stop()
duplicate_count = int(df.duplicated().sum())
missing_count = int(df.isna().sum().sum())
source_column_count = int(df.attrs.get('source_column_count', len(df.columns) - 2))
st.sidebar.header('Client Analysis Filters')

def options_for(col):
    vals = df[col].dropna().unique().tolist()
    return sorted(vals, key=lambda x: str(x))
markets = st.sidebar.multiselect('Market', options_for('Market'))
segments = st.sidebar.multiselect('Customer Segment', options_for('Customer Segment'))
categories = st.sidebar.multiselect('Category', options_for('Category Name'))
products = st.sidebar.multiselect('Product', options_for('Product Name'))
regions = st.sidebar.multiselect('Order Region', options_for('Order Region'))
countries = st.sidebar.multiselect('Order Country', options_for('Order Country'))
delivery_status = st.sidebar.multiselect('Delivery Status', options_for('Delivery Status'))
order_status = st.sidebar.multiselect('Order Status', options_for('Order Status'))
shipping_modes = st.sidebar.multiselect('Shipping Mode', options_for('Shipping Mode'))
discount_range = st.sidebar.slider('Discount rate (%)', 0.0, 25.0, (0.0, 25.0), 0.5)
filtered = df
filter_map = {'Market': markets, 'Customer Segment': segments, 'Category Name': categories, 'Product Name': products, 'Order Region': regions, 'Order Country': countries, 'Delivery Status': delivery_status, 'Order Status': order_status, 'Shipping Mode': shipping_modes}
for col, selected in filter_map.items():
    if selected:
        filtered = filtered[filtered[col].isin(selected)]
filtered = filtered[filtered['Discount (%)'].fillna(0).between(discount_range[0], discount_range[1])].copy()
revenue = filtered['Sales'].sum()
profit = filtered['Order Profit Per Order'].sum()
margin = profit / revenue * 100 if revenue else 0
records = len(filtered)
customers = filtered['Customer_Key'].nunique()
product_count = filtered['Product Name'].nunique()
quantity = filtered['Order Item Quantity'].sum()
st.caption(f'Showing {records:,} of {len(df):,} source records after filters.')
kpis = st.columns(6)
for col, label, value in [(kpis[0], 'Revenue', f'{revenue:,.2f}'), (kpis[1], 'Profit', f'{profit:,.2f}'), (kpis[2], 'Profit Margin', f'{margin:.2f}%'), (kpis[3], 'Records', f'{records:,}'), (kpis[4], 'Customers', f'{customers:,}'), (kpis[5], 'Products', f'{product_count:,}')]:
    col.metric(label, value)
tabs = st.tabs(['Executive Overview', 'Customer Intelligence', 'Product & Category', 'Discount Analyzer', 'Market & Geography', 'Delivery & Shipping', 'Business Insights', 'Data Quality & Explorer'])

def grouped_metrics(frame, group_col):
    result = frame.groupby(group_col, dropna=False, as_index=False).agg(Revenue=('Sales', 'sum'), Profit=('Order Profit Per Order', 'sum'), Records=('Sales', 'size'), Quantity=('Order Item Quantity', 'sum'))
    result['Profit Margin (%)'] = (result['Profit'] / result['Revenue'].replace(0, pd.NA) * 100).fillna(0)
    return result
with tabs[0]:
    st.subheader('Executive Performance Overview')
    a, b = st.columns(2)
    with a:
        segment_data = grouped_metrics(filtered, 'Customer Segment')
        melted = segment_data.melt(id_vars='Customer Segment', value_vars=['Revenue', 'Profit'], var_name='Metric', value_name='Amount')

import os
import streamlit as st
import pandas as pd
import plotly.express as px

# Consistent colour system across all dashboard sections
px.defaults.template = 'plotly_dark'
px.defaults.color_discrete_sequence = ['#31D7FF', '#35E0B0', '#A56BFF', '#FFB84D', '#FF4FA3', '#4D8DFF', '#F16B73', '#22C5C9']
px.defaults.labels = {}
st.set_page_config(page_title='APL Logistics | Supply Chain Intelligence', page_icon='📊', layout='wide')

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800;900&display=swap');
:root{--bg:#070B18;--panel:rgba(18,27,54,.78);--panel2:rgba(22,34,67,.88);--line:rgba(111,153,255,.27);--text:#F4F7FF;--muted:#A7B5D4;--cyan:#31D7FF;--blue:#367CFF;--violet:#A56BFF;--pink:#FF4FA3;--green:#35E0B0;--amber:#FFB84D}
html,body,[class*="css"]{font-family:'Inter',sans-serif}
.stApp{background:radial-gradient(ellipse at 12% 0%,rgba(29,91,210,.24),transparent 34%),radial-gradient(ellipse at 90% 12%,rgba(132,53,222,.20),transparent 30%),linear-gradient(135deg,#070B18 0%,#0B1228 48%,#080D1D 100%);color:var(--text)}
[data-testid="stHeader"]{background:rgba(7,11,24,.72)}
.block-container{max-width:1800px;padding-top:1.1rem;padding-bottom:2.2rem}
[data-testid="stSidebar"]{background:linear-gradient(180deg,#080F27 0%,#111B3C 55%,#090F24 100%);border-right:1px solid rgba(83,143,255,.28)}
[data-testid="stSidebar"] *{color:#EAF1FF!important}
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p{color:#AFC1E4!important}
[data-testid="stSidebar"] label{font-weight:650!important}
[data-testid="stSidebar"] [data-baseweb="select"]>div,[data-testid="stSidebar"] [data-testid="stMultiSelect"]>div{background:#111D3B;border:1px solid #334A7C;border-radius:11px}
[data-testid="stMarkdownContainer"] p,[data-testid="stMarkdownContainer"] li{color:#DCE6FA}
h1,h2,h3,h4{color:#F7F9FF!important;font-weight:800!important;letter-spacing:-.035em}
[data-testid="stCaptionContainer"],.apl-section-note{color:#9EAFD0!important}
[data-testid="stMetric"]{background:linear-gradient(145deg,rgba(26,42,82,.88),rgba(13,22,47,.92));border:1px solid rgba(103,151,255,.32);border-radius:17px;padding:16px 18px;box-shadow:0 8px 26px rgba(0,0,0,.24),inset 0 1px 0 rgba(255,255,255,.06);}
[data-testid="stMetricLabel"]{color:#AFC2E8!important;font-weight:700!important}
[data-testid="stMetricValue"]{color:#FFFFFF!important;font-weight:850!important}
[data-testid="stMetricDelta"]{font-weight:700!important}
.stTabs [data-baseweb="tab-list"]{gap:7px;background:rgba(16,27,57,.88);padding:8px;border-radius:15px;border:1px solid rgba(104,148,255,.25);flex-wrap:wrap}
.stTabs [data-baseweb="tab"]{height:42px;border-radius:10px;padding:0 13px;color:#AFC1E4;font-weight:700;background:transparent}
.stTabs [aria-selected="true"]{background:linear-gradient(110deg,#176BDE,#713DE0)!important;color:#FFFFFF!important;box-shadow:0 0 18px rgba(65,112,255,.32)}
[data-testid="stPlotlyChart"],[data-testid="stDataFrame"],[data-testid="stTable"]{background:linear-gradient(145deg,rgba(20,31,64,.84),rgba(10,18,41,.92));border:1px solid rgba(93,143,255,.25);border-radius:16px;padding:8px;box-shadow:0 8px 26px rgba(0,0,0,.20)}
[data-testid="stDataFrame"]{overflow:hidden}
[data-testid="stDataFrame"] [role="columnheader"]{background:#172A52!important;color:#EAF2FF!important;font-weight:800!important}
[data-testid="stDataFrame"] [role="gridcell"]{background:#0E1935!important;color:#DCE7FF!important}
[data-testid="stExpander"]{border:1px solid rgba(105,151,255,.28);border-radius:13px;background:rgba(17,28,58,.72)}
[data-testid="stExpander"] summary{font-weight:750;color:#EAF2FF}
[data-testid="stAlert"]{border-radius:13px;background:rgba(22,39,78,.8);border:1px solid rgba(100,150,255,.25)}
.stButton>button,.stDownloadButton>button{border-radius:11px;font-weight:800;border:1px solid #398AFF;background:linear-gradient(105deg,#176BDE,#783FE0);color:white;min-height:42px;box-shadow:0 0 16px rgba(54,124,255,.20)}
.stButton>button:hover,.stDownloadButton>button:hover{border-color:#42D9FF;background:linear-gradient(105deg,#2387F5,#9557F5);color:#fff;box-shadow:0 0 22px rgba(67,155,255,.38)}
hr{border-color:rgba(111,153,255,.22)}
.apl-hero{background:radial-gradient(circle at 85% 20%,rgba(150,76,255,.42),transparent 28%),linear-gradient(112deg,#081A43 0%,#123D83 48%,#351B70 100%);border:1px solid rgba(99,171,255,.42);border-radius:22px;padding:25px 29px;color:white;margin:0 0 18px;box-shadow:0 12px 38px rgba(15,75,190,.25),inset 0 1px 0 rgba(255,255,255,.12);position:relative;overflow:hidden}
.apl-hero:after{content:"";position:absolute;width:300px;height:300px;right:-75px;top:-160px;border:1px solid rgba(255,255,255,.25);border-radius:50%;box-shadow:0 0 0 28px rgba(255,255,255,.045),0 0 0 62px rgba(255,255,255,.035),0 0 55px rgba(65,177,255,.25)}
.apl-hero .eyebrow{font-size:11px;font-weight:900;letter-spacing:.18em;color:#73E8FF;text-transform:uppercase}
.apl-hero .headline{font-size:30px;line-height:1.2;font-weight:900;margin:5px 0 6px;color:#fff}
.apl-hero .subline{font-size:13px;color:#D9E7FF}
.apl-section-banner{padding:13px 17px;margin:5px 0 16px;border-radius:13px;background:linear-gradient(100deg,rgba(22,94,194,.28),rgba(111,55,190,.25),rgba(12,157,167,.18));border:1px solid rgba(104,164,255,.34);border-left:4px solid #36D7FF;color:#EAF3FF;font-size:13px;font-weight:850;letter-spacing:.045em;box-shadow:0 5px 20px rgba(0,0,0,.13)}
.geo-heading{display:flex;align-items:center;justify-content:space-between;gap:12px;padding:13px 16px;margin:8px 0 14px;border-radius:12px;background:linear-gradient(100deg,rgba(32,102,190,.22),rgba(121,64,197,.18));border:1px solid var(--line);border-left:4px solid var(--cyan);color:#F2F7FF;font-weight:850;letter-spacing:.045em;font-size:13px}
.geo-heading small{color:#AFC2E8;font-size:11px;font-weight:650}
.apl-kpi{min-height:126px;padding:19px 20px;border-radius:18px;color:#fff!important;box-shadow:0 10px 28px rgba(0,0,0,.25),inset 0 1px 0 rgba(255,255,255,.22);position:relative;overflow:hidden;border:1px solid rgba(255,255,255,.25);transition:transform .2s ease,box-shadow .2s ease}
.apl-kpi:hover{transform:translateY(-4px);box-shadow:0 14px 34px rgba(30,100,240,.24),0 0 22px rgba(75,145,255,.18)}
.apl-kpi:after{content:"";position:absolute;width:145px;height:145px;right:-42px;top:-68px;border:1px solid rgba(255,255,255,.28);border-radius:50%;box-shadow:0 0 0 18px rgba(255,255,255,.07),0 0 35px rgba(255,255,255,.10)}
.apl-kpi-label{color:rgba(255,255,255,.91)!important;font-size:11px;font-weight:850;letter-spacing:.09em;text-transform:uppercase}
.apl-kpi-value{color:#fff!important;font-size:clamp(22px,2.1vw,31px);line-height:1.25;font-weight:900;letter-spacing:-.04em;margin-top:13px;overflow-wrap:anywhere;text-shadow:0 2px 12px rgba(0,0,0,.16)}
.apl-kpi-revenue{background:linear-gradient(125deg,#0757C9,#168DEB 58%,#21C9E8)}
.apl-kpi-profit{background:linear-gradient(125deg,#087D67,#0DBE91 58%,#43E6B4)}
.apl-kpi-margin{background:linear-gradient(125deg,#5725B9,#8549E8 58%,#BD68FF)}
.apl-kpi-records{background:linear-gradient(125deg,#263C91,#4269D9 58%,#638CFF)}
.apl-kpi-customers{background:linear-gradient(125deg,#087D9B,#10AFC4 58%,#38D7E8)}
.apl-kpi-products{background:linear-gradient(125deg,#A83278,#E0449B 58%,#FF79B7)}
[data-baseweb="select"]>div,[data-baseweb="input"]>div,[data-baseweb="textarea"]>div{background:#111D3B!important;border-color:#344B7C!important;color:#F3F7FF!important}
input,textarea{color:#F3F7FF!important}
@media(max-width:900px){.block-container{padding-left:1rem;padding-right:1rem}.apl-hero .headline{font-size:22px}.stTabs [data-baseweb="tab"]{padding:0 9px;font-size:12px}}
</style>
""", unsafe_allow_html=True)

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
st.markdown('''
<div class="apl-hero">
  <div class="eyebrow">APL LOGISTICS · KWE GROUP</div>
  <div class="headline">Supply Chain Intelligence</div>
  <div class="subline">Customer Profitability&nbsp;&nbsp;·&nbsp;&nbsp;Product Performance&nbsp;&nbsp;·&nbsp;&nbsp;Discount Diagnostics&nbsp;&nbsp;·&nbsp;&nbsp;Market &amp; Operations</div>
</div>
''', unsafe_allow_html=True)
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
st.sidebar.markdown('''
<div style="padding:8px 2px 17px 2px;">
  <div style="font-size:23px;font-weight:800;letter-spacing:-.04em;color:#FFFFFF;">APL <span style="color:#72D5C8;">LOGISTICS</span></div>
  <div style="font-size:10px;letter-spacing:.16em;color:#AFC4D8;font-weight:700;">SUPPLY CHAIN INTELLIGENCE</div>
  <div style="height:1px;background:rgba(255,255,255,.18);margin-top:15px;"></div>
</div>
''', unsafe_allow_html=True)
st.sidebar.header('Analysis Filters')
st.sidebar.caption('Refine the dashboard using the filters below.')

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
kpi_items = [
    ('Revenue', f'{revenue:,.2f}', 'revenue'),
    ('Profit', f'{profit:,.2f}', 'profit'),
    ('Profit Margin', f'{margin:.2f}%', 'margin'),
    ('Records', f'{records:,}', 'records'),
    ('Customers', f'{customers:,}', 'customers'),
    ('Products', f'{product_count:,}', 'products'),
]
for row_start in (0, 3):
    kpi_cols = st.columns(3, gap='medium')
    for col, (label, value, color_class) in zip(kpi_cols, kpi_items[row_start:row_start + 3]):
        with col:
            st.markdown(
                f'<div class="apl-kpi apl-kpi-{color_class}">'
                f'<div class="apl-kpi-label">{label}</div>'
                f'<div class="apl-kpi-value">{value}</div>'
                '</div>',
                unsafe_allow_html=True
            )
tabs = st.tabs(['Executive Overview', 'Customer Intelligence', 'Product & Category', 'Discount Analyzer', 'Market & Geography', 'Delivery & Shipping', 'Business Insights', 'Data Quality & Explorer'])

def grouped_metrics(frame, group_col):
    result = frame.groupby(group_col, dropna=False, as_index=False).agg(Revenue=('Sales', 'sum'), Profit=('Order Profit Per Order', 'sum'), Records=('Sales', 'size'), Quantity=('Order Item Quantity', 'sum'))
    result['Profit Margin (%)'] = (result['Profit'] / result['Revenue'].replace(0, pd.NA) * 100).fillna(0)
    return result
with tabs[0]:
   with tabs[0]:
    st.subheader('Executive Command Center')
    st.markdown(
        '<div class="apl-section-banner">01 · EXECUTIVE SCORECARD &amp; BUSINESS PERFORMANCE</div>',
        unsafe_allow_html=True
    )

    # 01 — Executive KPI Intelligence
    st.markdown("### 01. Executive KPI Intelligence")
    e1, e2, e3, e4 = st.columns(4)
    e1.metric("Total Revenue", f"{revenue:,.0f}")
    e2.metric("Total Profit", f"{profit:,.0f}")
    e3.metric("Profit Margin", f"{margin:.2f}%")
    e4.metric("Total Quantity", f"{quantity:,.0f}")

    st.divider()

    # 02 — Segment Performance
    st.markdown("### 02. Revenue & Profit by Customer Segment")
    segment_data = grouped_metrics(filtered, 'Customer Segment')
    melted = segment_data.melt(
        id_vars='Customer Segment',
        value_vars=['Revenue', 'Profit'],
        var_name='Metric',
        value_name='Amount'
    )
    fig = px.bar(
        melted, x='Customer Segment', y='Amount',
        color='Metric', barmode='group',
        text_auto='.3s',
        title='Segment Revenue vs Profit'
    )
    fig.update_layout(height=420)
    st.plotly_chart(fig, use_container_width=True, key='exec_segment')

    st.divider()

    # 03 — Profit Health
    st.markdown("### 03. Profitability Health")
    profit_status = pd.DataFrame({
        'Profit Status': ['Positive Profit', 'Negative Profit', 'Zero Profit'],
        'Records': [
            int((filtered['Order Profit Per Order'] > 0).sum()),
            int((filtered['Order Profit Per Order'] < 0).sum()),
            int((filtered['Order Profit Per Order'] == 0).sum())
        ]
    })

    p1, p2 = st.columns(2)
    with p1:
        fig = px.pie(
            profit_status,
            names='Profit Status',
            values='Records',
            hole=0.65,
            title='Profit Distribution',
            color='Profit Status',
            color_discrete_map={
                'Positive Profit': '#35E0B0',
                'Negative Profit': '#FF4FA3',
                'Zero Profit': '#FFB84D'
            }
        )
        fig.update_traces(textinfo='label+percent')
        fig.update_layout(height=390)
        st.plotly_chart(fig, use_container_width=True, key='exec_profit_health')

    with p2:
        fig = px.bar(
            profit_status,
            x='Profit Status',
            y='Records',
            color='Profit Status',
            text_auto=',',
            title='Profit Record Comparison'
        )
        fig.update_layout(height=390)
        st.plotly_chart(fig, use_container_width=True, key='exec_profit_records')

    st.divider()

    # 04 — Market and Region Treemap
    st.markdown("### 04. Global Market & Region Treemap")

    geo_tree = filtered.groupby(
        ['Market', 'Order Region'], as_index=False
    ).agg(
        Revenue=('Sales', 'sum'),
        Profit=('Order Profit Per Order', 'sum')
    )

    geo_tree['Profit Margin (%)'] = (
        geo_tree['Profit'] /
        geo_tree['Revenue'].replace(0, pd.NA) * 100
    ).fillna(0)

    if not geo_tree.empty:
        fig = px.treemap(
            geo_tree,
            path=['Market', 'Order Region'],
            values='Revenue',
            color='Profit Margin (%)',
            color_continuous_scale='Tealgrn',
            hover_data=['Profit', 'Profit Margin (%)'],
            title='Revenue Contribution by Market and Region'
        )
        fig.update_layout(height=520)
        st.plotly_chart(fig, use_container_width=True, key='exec_geo_treemap')
    else:
        st.info("No geographic records available for this selection.")

    st.divider()

    # 05 — Regional Revenue Ranking
    st.markdown("### 05. Regional Revenue Performance")
    region_data = grouped_metrics(filtered, 'Order Region')
    region_top = region_data.nlargest(15, 'Revenue').sort_values('Revenue')

    fig = px.bar(
        region_top,
        x='Revenue',
        y='Order Region',
        orientation='h',
        color='Profit Margin (%)',
        color_continuous_scale='Turbo',
        text='Revenue',
        hover_data=['Profit', 'Records', 'Profit Margin (%)'],
        title='Top 15 Regions by Revenue'
    )
    fig.update_traces(
        texttemplate='%{x:,.3s}',
        textposition='outside'
    )
    fig.update_layout(height=550)
    st.plotly_chart(fig, use_container_width=True, key='exec_region_bar')

    st.divider()

    # 06 — Regional Profitability Bubble Analysis
    st.markdown("### 06. Regional Profitability Bubble Analysis")

    if not region_data.empty:
        fig = px.scatter(
            region_data,
            x='Revenue',
            y='Profit',
            size='Records',
            color='Profit Margin (%)',
            hover_name='Order Region',
            hover_data=['Quantity'],
            color_continuous_scale='Turbo',
            size_max=55,
            title='Region Revenue vs Profit — Bubble Size = Records'
        )
        fig.add_hline(
            y=0,
            line_dash='dash',
            line_color='#FF4FA3'
        )
        fig.update_layout(height=470)
        st.plotly_chart(fig, use_container_width=True, key='exec_region_bubble')

    st.divider()

    # 07 — Regional Ranked Line Chart
    st.markdown("### 07. Regional Revenue Ranking Line")
    st.caption(
        "यह regions की revenue ranking है, time-series या monthly growth trend नहीं।"
    )

    region_line = region_data.sort_values(
        'Revenue', ascending=False
    ).head(15)

    if not region_line.empty:
        fig = px.line(
            region_line,
            x='Order Region',
            y='Revenue',
            markers=True,
            color_discrete_sequence=['#31D7FF'],
            hover_data=['Profit', 'Profit Margin (%)'],
            title='Revenue Across Top 15 Regions'
        )
        fig.update_traces(line_width=4, marker_size=10)
        fig.update_layout(height=420)
        st.plotly_chart(fig, use_container_width=True, key='exec_region_line')

    st.divider()

    # 08 — Delivery Performance
    st.markdown("### 08. Delivery & Operational Performance")
    delivery_data = grouped_metrics(filtered, 'Delivery Status')

    d1, d2 = st.columns(2)

    with d1:
        fig = px.bar(
            delivery_data,
            x='Delivery Status',
            y='Records',
            color='Delivery Status',
            text_auto=',',
            title='Delivery Status Distribution'
        )
        fig.update_layout(height=400)
        st.plotly_chart(fig, use_container_width=True, key='exec_delivery')

    with d2:
        fig = px.bar(
            delivery_data,
            x='Delivery Status',
            y='Revenue',
            color='Profit',
            color_continuous_scale='RdYlGn',
            title='Revenue by Delivery Status',
            hover_data=['Profit', 'Records']
        )
        fig.update_layout(height=400)
        st.plotly_chart(fig, use_container_width=True, key='exec_delivery_revenue')

    st.divider()

    # 09 — Product and Category Treemap
    st.markdown("### 09. Product & Category Contribution")

    product_tree = filtered.groupby(
        ['Category Name', 'Product Name'], as_index=False
    ).agg(
        Revenue=('Sales', 'sum'),
        Profit=('Order Profit Per Order', 'sum'),
        Quantity=('Order Item Quantity', 'sum')
    )

    if not product_tree.empty:
        fig = px.treemap(
            product_tree,
            path=['Category Name', 'Product Name'],
            values='Revenue',
            color='Profit',
            color_continuous_scale='RdYlGn',
            hover_data=['Quantity'],
            title='Product Revenue and Profit Contribution'
        )
        fig.update_layout(height=550)
        st.plotly_chart(fig, use_container_width=True, key='exec_product_treemap')

    st.divider()

    # 10 — Executive Risk and Intelligence
    st.markdown("### 10. Executive Risk & Intelligence")

    box_data = filtered[
        ['Market', 'Order Profit Per Order']
    ].dropna()

    if len(box_data) > 5000:
        box_data = box_data.sample(5000, random_state=42)

    r1, r2 = st.columns([1.5, 1])

    with r1:
        if not box_data.empty:
            fig = px.box(
                box_data,
                x='Market',
                y='Order Profit Per Order',
                color='Market',
                points=False,
                title='Profit Distribution by Market'
            )
            fig.update_layout(height=430)
            st.plotly_chart(fig, use_container_width=True, key='exec_profit_box')

    with r2:
        loss_records = int(
            (filtered['Order Profit Per Order'] < 0).sum()
        )

        loss_customers = int(
            (
                filtered.groupby('Customer_Key')['Order Profit Per Order'].sum() < 0
            ).sum()
        )

        loss_products = int(
            (
                filtered.groupby('Product Name')['Order Profit Per Order'].sum() < 0
            ).sum()
        )

        st.metric("Loss-making Records", f"{loss_records:,}")
        st.metric("Loss-making Customers", f"{loss_customers:,}")
        st.metric("Loss-making Products", f"{loss_products:,}")

        st.markdown("**Executive Alerts**")

        if loss_records > 0:
            st.warning(f"{loss_records:,} records show negative profit.")
        else:
            st.success("No negative-profit records in this selection.")

        if loss_customers > 0:
            st.warning(
                f"{loss_customers:,} customers have negative aggregate profit."
            )

        if loss_products > 0:
            st.warning(
                f"{loss_products:,} products have negative aggregate profit."
            )

    st.caption(
        "All charts respond to the sidebar filters. "
        "Box plot shows record-level profit distribution; it is not a candlestick chart. "
        "No date-based trend or OHLC values are available in the supplied dataset."
    )
with tabs[1]:
    st.subheader('Customer Profitability Intelligence')
    st.markdown('<div class="apl-section-banner">02 · CUSTOMER VALUE, PROFITABILITY &amp; ACCOUNT RISK</div>', unsafe_allow_html=True)
    customer = filtered.groupby('Customer_Key', as_index=False).agg(Revenue=('Sales', 'sum'), Profit=('Order Profit Per Order', 'sum'), Records=('Sales', 'size'), Quantity=('Order Item Quantity', 'sum'))
    customer['Profit Margin (%)'] = (customer['Profit'] / customer['Revenue'].replace(0, pd.NA) * 100).fillna(0)
    max_positive_customer_profit = customer.loc[customer['Profit'] > 0, 'Profit'].max()
    if pd.notna(max_positive_customer_profit) and max_positive_customer_profit > 0:
        customer['Customer Value Index (CVI)'] = (customer['Profit'].clip(lower=0) / max_positive_customer_profit * 100).round(2)
        avg_cvi = customer['Customer Value Index (CVI)'].mean()
    else:
        customer['Customer Value Index (CVI)'] = 0.0
        avg_cvi = 0.0
    customer['Profit Status'] = customer['Profit'].map(lambda x: 'Profitable' if x > 0 else 'Loss-making' if x < 0 else 'Zero profit')
    cv1, cv2, cv3 = st.columns(3)
    cv1.metric('Average Customer Value Index', f'{avg_cvi:.2f}/100')
    cv2.metric('Highest Customer CVI', f'{customer["Customer Value Index (CVI)"].max():.2f}/100' if len(customer) else 'N/A')
    cv3.metric('Loss-making Customers', f'{int((customer["Profit"] < 0).sum()):,}')
    st.caption('CVI = customer aggregate profit ÷ highest positive customer aggregate profit × 100. Negative-profit and zero-profit customers receive 0. CVI is a relative profitability score, not lifetime value.')
    a, b = st.columns(2)
    with a:
        st.plotly_chart(px.bar(customer.nlargest(10, 'Profit').sort_values('Profit'), x='Profit', y='Customer_Key', orientation='h', title='Top 10 Customers by Profit (Anonymized Key)'), use_container_width=True, key='plotly_chart_5')
    with b:
        st.plotly_chart(px.bar(customer.nsmallest(10, 'Profit').sort_values('Profit'), x='Profit', y='Customer_Key', orientation='h', title='Bottom 10 Customers by Profit (Anonymized Key)'), use_container_width=True, key='plotly_chart_6')
    status_counts = customer['Profit Status'].value_counts().rename_axis('Status').reset_index(name='Customers')
    st.plotly_chart(px.bar(status_counts, x='Status', y='Customers', title='Customer Profitability Groups'), use_container_width=True, key='plotly_chart_7')
    st.dataframe(customer.sort_values('Profit', ascending=False), use_container_width=True)
    st.caption('Customer_Key is generated for analysis. Names, original IDs and contact/location details are not shown.')
with tabs[2]:
    st.subheader('Product and Category Performance')
    st.markdown('<div class="apl-section-banner">03 · PRODUCT CONTRIBUTION &amp; CATEGORY MARGIN</div>', unsafe_allow_html=True)
    product = grouped_metrics(filtered, 'Product Name')
    category = grouped_metrics(filtered, 'Category Name')
    eligible_categories = category[category['Revenue'] > 0]
    if not eligible_categories.empty:
        best_category_row = eligible_categories.loc[eligible_categories['Profit Margin (%)'].idxmax()]
        best_category_name = str(best_category_row['Category Name'])
        best_category_margin = float(best_category_row['Profit Margin (%)'])
    else:
        best_category_name, best_category_margin = 'N/A', 0.0
    cat1, cat2, cat3 = st.columns(3)
    cat1.metric('Highest Category Margin', f'{best_category_margin:.2f}%')
    cat2.metric('Category', best_category_name)
    cat3.metric('Categories Analyzed', f'{len(category):,}')
    st.caption('Category Margin = category aggregate profit ÷ category aggregate revenue × 100. The highest-margin category is shown for the current filter selection.')
    a, b = st.columns(2)
    with a:
        st.plotly_chart(px.bar(product.nlargest(10, 'Revenue').sort_values('Revenue'), x='Revenue', y='Product Name', orientation='h', title='Top 10 Products by Revenue'), use_container_width=True, key='plotly_chart_8')
    with b:
        st.plotly_chart(px.bar(product.nsmallest(10, 'Profit').sort_values('Profit'), x='Profit', y='Product Name', orientation='h', title='10 Lowest-Profit Products'), use_container_width=True, key='plotly_chart_9')
    st.plotly_chart(px.bar(category.sort_values('Profit'), x='Profit', y='Category Name', orientation='h', color='Profit Margin (%)', title='Category Profit and Margin'), use_container_width=True, key='plotly_chart_10')
    st.subheader('Detailed Product Table')
    st.dataframe(product.sort_values('Profit', ascending=False), use_container_width=True)
    st.subheader('Detailed Category Table')
    st.dataframe(category.sort_values('Profit', ascending=False), use_container_width=True)
with tabs[3]:
    st.subheader('Discount Impact Diagnostics')
    st.markdown('<div class="apl-section-banner">04 · DISCOUNT BANDS &amp; OBSERVED MARGIN DIFFERENCES</div>', unsafe_allow_html=True)
    discount = filtered.copy()
    bins = [-0.001, 0, 5, 10, 15, 20, 25.001]
    labels = ['No Discount', '0–5%', '5–10%', '10–15%', '15–20%', '20–25%']
    discount['Discount Band'] = pd.cut(discount['Discount (%)'], bins=bins, labels=labels)
    summary = discount.groupby('Discount Band', observed=False).agg(Records=('Sales', 'size'), Revenue=('Sales', 'sum'), Profit=('Order Profit Per Order', 'sum')).reset_index()
    summary['Profit Margin (%)'] = (summary['Profit'] / summary['Revenue'].replace(0, pd.NA) * 100).fillna(0)
    no_discount = discount[discount['Discount (%)'].fillna(0) == 0]
    with_discount = discount[discount['Discount (%)'].fillna(0) > 0]
    no_discount_revenue = no_discount['Sales'].sum()
    discounted_revenue = with_discount['Sales'].sum()
    no_discount_margin = (no_discount['Order Profit Per Order'].sum() / no_discount_revenue * 100) if no_discount_revenue else None
    discounted_margin = (with_discount['Order Profit Per Order'].sum() / discounted_revenue * 100) if discounted_revenue else None
    if no_discount_margin is not None and discounted_margin is not None and no_discount_margin != 0:
        discount_impact_ratio = ((no_discount_margin - discounted_margin) / abs(no_discount_margin)) * 100
        impact_display = f'{discount_impact_ratio:.2f}%'
        margin_gap = no_discount_margin - discounted_margin
        gap_display = f'{margin_gap:.2f} pp'
    else:
        impact_display, gap_display = 'N/A', 'N/A'
    di1, di2, di3 = st.columns(3)
    di1.metric('Discount Impact Ratio', impact_display)
    di2.metric('No-Discount Margin', f'{no_discount_margin:.2f}%' if no_discount_margin is not None else 'N/A')
    di3.metric('Discounted Margin', f'{discounted_margin:.2f}%' if discounted_margin is not None else 'N/A')
    st.caption(f'Discount Impact Ratio = (no-discount margin − discounted margin) ÷ |no-discount margin| × 100. Margin gap: {gap_display}. Positive values indicate lower observed margin in discounted records; this is association, not proof of causation.')
    st.plotly_chart(px.bar(summary, x='Discount Band', y='Profit Margin (%)', title='Profit Margin by Discount Band', text_auto='.2f'), use_container_width=True, key='plotly_chart_11')
    st.dataframe(summary, use_container_width=True)
    st.warning('Discount-band results show observed association only. They do not prove that discounts caused a change in profit. A what-if profit simulation is not included because a validated profit recalculation formula is not established in this project.')
with tabs[4]:
    st.subheader('Market, Region & Country Intelligence')
    st.markdown('<div class="apl-section-banner">05 · GEOGRAPHIC REVENUE, PROFIT &amp; MARGIN</div>', unsafe_allow_html=True)
    st.caption('Explore geographic performance through revenue scale, profit contribution and weighted profitability. All figures respond to the sidebar filters.')

    # Consistent visual treatment for the geographic charts.
    def geo_chart_style(fig, height=390):
        fig.update_layout(
            template='plotly_white',
            height=height,
            margin=dict(l=12, r=18, t=62, b=18),
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font=dict(family='DM Sans, sans-serif', color='#20364F', size=12),
            title=dict(x=0.02, xanchor='left', font=dict(size=16, color='#10243A')),
            legend=dict(orientation='h', yanchor='bottom', y=1.02, x=1, xanchor='right'),
            xaxis=dict(showgrid=True, gridcolor='#EAF0F6', zerolinecolor='#D8E2EC', title=None),
            yaxis=dict(showgrid=False, title=None),
            hoverlabel=dict(bgcolor='#10243A', font=dict(color='white', family='DM Sans'))
        )
        return fig

    def show_geo_level(column, label, chart_key, top_n):
        section = grouped_metrics(filtered, column)
        section = section.sort_values('Revenue', ascending=False).reset_index(drop=True)
        total_revenue = section['Revenue'].sum()
        total_profit = section['Profit'].sum()
        weighted_margin = total_profit / total_revenue * 100 if total_revenue else 0
        leader = section.loc[section['Revenue'].idxmax(), column] if len(section) else 'N/A'
        profit_leader = section.loc[section['Profit'].idxmax(), column] if len(section) else 'N/A'

        st.markdown(f'<div class="geo-heading"><span>{label.upper()} PERFORMANCE</span><small>{len(section):,} geographic entities</small></div>', unsafe_allow_html=True)
        m1, m2, m3, m4 = st.columns(4)
        m1.metric(f'{label} Revenue', f'{total_revenue:,.0f}')
        m2.metric(f'{label} Profit', f'{total_profit:,.0f}')
        m3.metric('Weighted Profit Margin', f'{weighted_margin:.2f}%')
        m4.metric('Revenue Leader', str(leader)[:22])
        rev_top = section.nlargest(top_n, 'Revenue').sort_values('Revenue', ascending=True)
        profit_top = section.nlargest(top_n, 'Profit').sort_values('Profit', ascending=True)
        margin_pool = section[section['Revenue'] > 0].nlargest(top_n, 'Revenue').nlargest(min(top_n, len(section)), 'Profit Margin (%)').sort_values('Profit Margin (%)', ascending=True)

        c1, c2 = st.columns(2, gap='large')
        with c1:
            fig_rev = px.bar(
                rev_top, x='Revenue', y=column, orientation='h',
                title=f'Top {min(top_n, len(section))} by Revenue',
                text='Revenue', color_discrete_sequence=['#2878B5',
                ], hover_data={'Profit':':,.0f', 'Profit Margin (%)':':.2f', 'Records':':,'}
            )
            fig_rev.update_traces(texttemplate='%{x:,.3s}', textposition='outside', cliponaxis=False, marker_line_width=0)
            geo_chart_style(fig_rev, max(330, 30 * len(rev_top) + 100))
            st.plotly_chart(fig_rev, use_container_width=True, key=f'geo_revenue_{chart_key}')
        with c2:
            fig_profit = px.bar(
                profit_top, x='Profit', y=column, orientation='h',
                title=f'Top {min(top_n, len(section))} by Profit',
                text='Profit', color='Profit',
                color_continuous_scale=['#D65B63', '#E8B34D', '#159B83'],
                hover_data={'Revenue':':,.0f', 'Profit Margin (%)':':.2f', 'Records':':,'}
            )
            fig_profit.update_traces(texttemplate='%{x:,.3s}', textposition='outside', cliponaxis=False, marker_line_width=0)
            geo_chart_style(fig_profit, max(330, 30 * len(profit_top) + 100))
            st.plotly_chart(fig_profit, use_container_width=True, key=f'geo_profit_{chart_key}')

        fig_margin = px.bar(
            margin_pool, x='Profit Margin (%)', y=column, orientation='h',
            title=f'Profit Margin — Selected Revenue Leaders',
            text='Profit Margin (%)', color_discrete_sequence=['#0F9D91'],
            hover_data={'Revenue':':,.0f', 'Profit':':,.0f', 'Records':':,'}
        )
        fig_margin.update_traces(texttemplate='%{x:.2f}%', textposition='outside', cliponaxis=False, marker_line_width=0)
        geo_chart_style(fig_margin, max(300, 27 * len(margin_pool) + 100))
        st.plotly_chart(fig_margin, use_container_width=True, key=f'geo_margin_{chart_key}')

        with st.expander(f'View complete {label.lower()} performance table', expanded=False):
            display = section.sort_values('Profit', ascending=False)
            st.dataframe(
                display,
                use_container_width=True,
                hide_index=True,
                column_config={
                    'Revenue': st.column_config.NumberColumn('Revenue', format='%.2f'),
                    'Profit': st.column_config.NumberColumn('Profit', format='%.2f'),
                    'Profit Margin (%)': st.column_config.NumberColumn('Profit Margin', format='%.2f%%'),
                    'Records': st.column_config.NumberColumn('Records', format='%d'),
                    'Quantity': st.column_config.NumberColumn('Quantity', format='%d')
                }
            )
            st.download_button(
                f'Download {label} performance CSV',
                data=display.to_csv(index=False).encode('utf-8-sig'),
                file_name=f'apl_{chart_key.lower()}_performance.csv',
                mime='text/csv',
                key=f'geo_download_{chart_key}'
            )
        st.caption(f'Highest revenue: {leader} · Highest profit: {profit_leader}. Margin is calculated as total profit ÷ total revenue, not an average of entity margins.')

    show_geo_level('Market', 'Market', 'market', 5)
    st.divider()
    show_geo_level('Order Region', 'Region', 'region', 10)
    st.divider()
    show_geo_level('Order Country', 'Country', 'country', 12)
with tabs[5]:
    st.subheader('Delivery and Shipping Performance')
    st.markdown('<div class="apl-section-banner">06 · DELIVERY RELIABILITY &amp; SHIPPING DURATION</div>', unsafe_allow_html=True)
    delivery = grouped_metrics(filtered, 'Delivery Status')
    shipping = grouped_metrics(filtered, 'Shipping Mode')
    a, b = st.columns(2)
    with a:
        st.plotly_chart(px.bar(delivery, x='Delivery Status', y='Records', color='Delivery Status', title='Records by Delivery Status'), use_container_width=True, key='plotly_chart_14')
    with b:
        st.plotly_chart(px.bar(shipping, x='Shipping Mode', y='Profit', color='Shipping Mode', title='Profit by Shipping Mode'), use_container_width=True, key='plotly_chart_15')
    st.markdown('**Actual vs Scheduled Shipping Duration**')
    duration = filtered.groupby('Shipping Mode', as_index=False).agg(Actual_Days=('Days for shipping (real)', 'mean'), Scheduled_Days=('Days for shipment (scheduled)', 'mean'), Average_Delay=('Shipping Delay (Days)', 'mean'))
    st.dataframe(duration, use_container_width=True)
    delivery_mode = filtered.pivot_table(index='Shipping Mode', columns='Delivery Status', values='Sales', aggfunc='size', fill_value=0).reset_index()
    for status in ['Late delivery', 'Advance shipping', 'Shipping on time', 'Shipping canceled']:
        if status not in delivery_mode.columns:
            delivery_mode[status] = 0
    delivery_mode['Non-canceled Records'] = delivery_mode['Late delivery'] + delivery_mode['Advance shipping'] + delivery_mode['Shipping on time']
    delivery_mode['Late Delivery (%)'] = (delivery_mode['Late delivery'] / delivery_mode['Non-canceled Records'].replace(0, pd.NA) * 100).fillna(0)
    delivery_mode['Cancellation (%)'] = (delivery_mode['Shipping canceled'] / (delivery_mode['Non-canceled Records'] + delivery_mode['Shipping canceled']).replace(0, pd.NA) * 100).fillna(0)
    st.markdown('**Late Delivery and Cancellation Rate by Shipping Mode**')
    st.dataframe(delivery_mode[['Shipping Mode', 'Non-canceled Records', 'Late delivery', 'Shipping canceled', 'Late Delivery (%)', 'Cancellation (%)']], use_container_width=True)
    st.plotly_chart(px.bar(delivery_mode, x='Shipping Mode', y='Late Delivery (%)', title='Late Delivery Rate by Shipping Mode (Canceled Excluded)', text_auto='.2f'), use_container_width=True, key='plotly_chart_16')
    st.plotly_chart(px.bar(duration.melt(id_vars='Shipping Mode', value_vars=['Actual_Days', 'Scheduled_Days'], var_name='Duration Type', value_name='Average Days'), x='Shipping Mode', y='Average Days', color='Duration Type', barmode='group', title='Average Actual vs Scheduled Shipping Days'), use_container_width=True, key='plotly_chart_17')
    st.caption('No separate shipping-cost field is available in the source. This section analyzes delivery status and shipping duration, not shipping cost.')
with tabs[6]:
    st.subheader('Business Insights and Management Review')
    st.markdown('<div class="apl-section-banner">07 · MANAGEMENT FINDINGS &amp; ACTION AREAS</div>', unsafe_allow_html=True)
    full_customer = df.groupby('Customer_Key')['Order Profit Per Order'].sum()
    full_product = df.groupby('Product Name')['Order Profit Per Order'].sum()
    full_market = grouped_metrics(df, 'Market').sort_values('Profit', ascending=False)
    full_discount = df.copy()
    full_discount['Discount Band'] = pd.cut(full_discount['Discount (%)'], bins=[-0.001, 0, 5, 10, 15, 20, 25.001], labels=['No Discount', '0–5%', '5–10%', '10–15%', '15–20%', '20–25%'])
    disc_margin = full_discount.groupby('Discount Band', observed=False).agg(Revenue=('Sales', 'sum'), Profit=('Order Profit Per Order', 'sum'))
    disc_margin['Margin (%)'] = disc_margin['Profit'] / disc_margin['Revenue'] * 100
    loss_customers = int((full_customer < 0).sum())
    loss_products = int((full_product < 0).sum())
    st.markdown(f"\n        - Overall revenue: **{df['Sales'].sum():,.2f}**\n        - Overall profit: **{df['Order Profit Per Order'].sum():,.2f}**\n        - Overall profit margin: **{df['Order Profit Per Order'].sum() / df['Sales'].sum() * 100:.2f}%**\n        - Customers with negative aggregate profit: **{loss_customers:,}**\n        - Products with negative aggregate profit: **{loss_products:,}**\n        - Highest-profit market in the full dataset: **{full_market.iloc[0]['Market']}**\n        - Discount-band margins should be reviewed as observational patterns, not causal effects.\n        ")
    st.subheader('Discount Margin Reference')
    st.dataframe(disc_margin.reset_index(), use_container_width=True)
    st.subheader('Management Action Areas')
    st.markdown('\n        1. Review customer accounts with sustained negative aggregate profit.\n        2. Review products with negative aggregate profit before assortment decisions.\n        3. Compare market and regional profitability, not revenue alone.\n        4. Review discount bands alongside margin and commercial context.\n        5. Monitor actual versus scheduled shipping duration and delivery status.\n        ')
    st.caption('These are diagnostic recommendations based on the supplied dataset. No causal claims or shipping-cost conclusions are made.')
with tabs[7]:
    st.subheader('Source Data Quality')
    st.markdown('<div class="apl-section-banner">08 · DATA QUALITY, VALIDATION &amp; AUDIT EVIDENCE</div>', unsafe_allow_html=True)
    q1, q2, q3, q4 = st.columns(4)
    q1.metric('Dashboard Rows', f'{len(df):,}')
    q2.metric('Privacy-safe Columns', f'{source_column_count:,}')
    q3.metric('Missing Cells in Dashboard File', f'{missing_count:,}')
    q4.metric('Exact Duplicate Rows', f'{duplicate_count:,}')

    st.info(
        'The 15-step audit below is taken from the supplied Complete_15_Step_Data_Analytics_Report.xlsx. '
        'That audit documents the original 40-column dataset. The dashboard uses the privacy-safe '
        'version, where direct customer identifiers and location details are removed; therefore its '
        'column count can differ from the 40-column audit workbook.'
    )

    st.subheader('Complete 15-Step Data Quality Audit')
    audit_steps = pd.DataFrame([
        [1, 'Dataset Loading', 'Loaded original CSV dataset', '180,519 rows and 40 columns', 'Dataset loaded'],
        [2, 'Dataset Structure', 'Reviewed rows, columns and data types', '40 columns identified', 'Structure documented'],
        [3, 'Missing Values', 'Checked missing data', '11 missing cells: 8 last names and 3 zipcodes', 'Preserved missing values'],
        [4, 'Duplicate Analysis', 'Checked exact duplicate records', '0 exact duplicate rows', 'No rows deleted'],
        [5, 'Unique Records', 'Reviewed repeated customer and product records', '20,652 customers and 118 products', 'Repeated records retained'],
        [6, 'Column Analysis', 'Reviewed identical or potentially redundant columns', '4 identical column pairs identified', 'No columns deleted'],
        [7, 'Numeric Validation', 'Reviewed numeric ranges and values', 'Numeric values checked', 'No unsupported corrections'],
        [8, 'Business Logic', 'Checked delivery, status and profit relationships', 'Delivery risk matches delivery status', 'Relationship documented'],
        [9, 'Inconsistent Values', 'Reviewed text and suspicious location values', '3 location records flagged for review', 'No guessed corrections'],
        [10, 'Outlier Detection', 'Used IQR method', 'Outliers identified in sales, profit and discount', 'Outliers retained'],
        [11, 'Standardization', 'Removed extra spaces and standardized text', '5 text columns standardized', 'Formatting cleaned'],
        [12, 'Data Correction', 'Reviewed suspicious and missing records', 'No unsupported data corrections', 'Original evidence preserved'],
        [13, 'Data Formatting', 'Validated numeric and identifier formats', 'Zipcode converted to text', 'Data types standardized'],
        [14, 'Validation', 'Applied business rules and integrity checks', '8 business rules checked', 'Validation results recorded'],
        [15, 'Final Quality', 'Reviewed final dataset quality', '180,519 rows and 40 columns', 'Final quality report prepared'],
    ], columns=['Step', 'Step Name', 'Work Performed', 'Actual Findings', 'Decision'])
    st.dataframe(audit_steps, use_container_width=True, hide_index=True)

    with st.expander('Detailed Audit Evidence', expanded=False):
        st.markdown('**Missing-value audit (original dataset)**')
        st.dataframe(pd.DataFrame([
            ['Customer Lname', 8],
            ['Customer Zipcode', 3],
        ], columns=['Column', 'Missing Records']), use_container_width=True, hide_index=True)

        st.markdown('**Identical column pairs (all 180,519 rows matched)**')
        st.dataframe(pd.DataFrame([
            ['Benefit per order', 'Order Profit Per Order', 180519],
            ['Sales per customer', 'Order Item Total', 180519],
            ['Order Item Product Price', 'Product Price', 180519],
            ['Customer Id', 'Order Customer Id', 180519],
        ], columns=['Column 1', 'Column 2', 'Matching Records']), use_container_width=True, hide_index=True)
        st.caption('The audit identified these pairs; no columns were deleted.')

        st.markdown('**IQR outlier summary (original dataset)**')
        outlier_summary = pd.DataFrame([
            ['Sales', 488, 0.270],
            ['Benefit per order', 18942, 10.493],
            ['Order Item Discount', 7537, 4.175],
            ['Order Item Discount Rate', 0, 0.000],
            ['Order Item Profit Ratio', 17354, 9.613],
            ['Order Item Quantity', 0, 0.000],
            ['Days for shipping (real)', 0, 0.000],
            ['Days for shipment (scheduled)', 0, 0.000],
        ], columns=['Column', 'Outlier Records', 'Outlier Percentage'])
        st.dataframe(outlier_summary, use_container_width=True, hide_index=True)
        st.caption('Outliers were retained; they were not automatically removed.')

        st.markdown('**Business-rule validation**')
        business_validation = pd.DataFrame([
            ['Sales >= 0', 0, 'PASS'],
            ['Quantity between 1 and 5', 0, 'PASS'],
            ['Discount Rate between 0 and 1', 0, 'PASS'],
            ['Late Delivery Risk is 0 or 1', 0, 'PASS'],
            ['Actual Shipping Days >= 0', 0, 'PASS'],
            ['Scheduled Shipping Days >= 0', 0, 'PASS'],
            ['Latitude between -90 and 90', 0, 'PASS'],
            ['Longitude between -180 and 180', 0, 'PASS'],
        ], columns=['Business Rule', 'Invalid Records', 'Status'])
        st.dataframe(business_validation, use_container_width=True, hide_index=True)

        st.markdown('**Formula audit (source formula reconciliation)**')
        formula_audit = pd.DataFrame([
            ['Profit formula matches (within 0.01)', 7677],
            ['Profit formula mismatches', 172842],
            ['Ratio formula matches (within 0.01)', 52593],
            ['Ratio formula mismatches', 127926],
            ['Maximum absolute profit difference', 750],
            ['Maximum absolute ratio difference', 0.6874968748],
        ], columns=['Metric', 'Value'])
        st.dataframe(formula_audit, use_container_width=True, hide_index=True)
        st.warning(
            'The supplied audit reports substantial formula mismatches. The dashboard does not '
            'recalculate or overwrite source profit values; confirm the official business formula '
            'with the data owner before using a formula-based what-if simulation.'
        )

        st.markdown('**Final quality checks from the audit workbook**')
        final_quality = pd.DataFrame([
            ['Total Records', '180,519'],
            ['Total Columns in original audit', '40'],
            ['Total Missing Cells', '11'],
            ['Duplicate Rows', '0'],
            ['Numeric Columns', '20'],
            ['Text Columns', '20'],
            ['Original Shape Match', 'True'],
            ['Column Names Match', 'True'],
            ['Missing Values Preserved', 'True'],
        ], columns=['Quality Metric', 'Result'])
        st.dataframe(final_quality, use_container_width=True, hide_index=True)

    st.subheader('Current Dashboard File: Missing Values')
    missing_by_col = df.isna().sum()
    missing_by_col = missing_by_col[missing_by_col > 0].rename('Missing Values').reset_index(name='Missing Values')
    missing_by_col = missing_by_col.rename(columns={'index': 'Column'})
    if missing_by_col.empty:
        st.success('No missing values found in the current privacy-safe dashboard file.')
    else:
        st.dataframe(missing_by_col, use_container_width=True, hide_index=True)

    st.subheader('Privacy-safe Filtered Data Explorer')
    safe_view = filtered.drop(columns=[c for c in PRIVATE_COLUMNS if c in filtered.columns], errors='ignore')
    st.write(f'Filtered rows available: {len(safe_view):,}')
    st.dataframe(safe_view.head(1000), use_container_width=True)
    st.download_button('Download privacy-safe filtered CSV', data=safe_view.to_csv(index=False).encode('utf-8-sig'), file_name='APL_Logistics_Filtered_Privacy_Safe.csv', mime='text/csv')
    st.caption('Explorer preview is limited to 1,000 rows for performance. The download contains all filtered rows, excluding direct customer identifiers and location details.')
st.divider()
st.markdown('''
<div style="text-align:center;padding:15px 0 4px;color:#718198;font-size:11px;">
  <b style="color:#294966;">APL LOGISTICS · SUPPLY CHAIN INTELLIGENCE</b><br>
  Decision Support &amp; Profitability Analytics
</div>
''', unsafe_allow_html=True)

import math
import os
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from dashboard_checks import (
    anonymized_customer_keys,
    build_data_quality_report,
    build_dataset_profile,
    csv_download_bytes,
    privacy_safe_view,
    safe_margin,
)
from dashboard_charts import render_interactive_chart

# Premium emerald, champagne and sea-glass palette across dashboard charts.
px.defaults.color_discrete_sequence = ['#58E0BB', '#E9C681', '#72B7FF', '#FF8A78', '#B5A0FF', '#8ED9E5', '#F1A7C5', '#B8D38B']
px.defaults.labels = {'Revenue': 'Net Revenue', 'Profit Margin (%)': 'Net Profit Margin (%)'}
px.defaults.template = go.layout.Template(
    layout=go.Layout(
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font=dict(family='Inter, sans-serif', color='#DDEBE6', size=12),
        title=dict(
            x=0.02,
            xanchor='left',
            font=dict(color='#F5F5E9', size=17),
        ),
        margin=dict(l=22, r=22, t=62, b=24),
        colorway=px.defaults.color_discrete_sequence,
        xaxis=dict(
            showgrid=True,
            gridcolor='rgba(143,190,173,.12)',
            zerolinecolor='rgba(143,190,173,.22)',
            automargin=True,
            title_standoff=10,
        ),
        yaxis=dict(
            showgrid=False,
            zerolinecolor='rgba(143,190,173,.22)',
            automargin=True,
            title_standoff=10,
        ),
        legend=dict(bgcolor='rgba(0,0,0,0)', borderwidth=0),
        hoverlabel=dict(
            bgcolor='#10231E',
            font=dict(family='Inter, sans-serif', color='#F5F5E9'),
            bordercolor='rgba(91,204,165,.45)',
        ),
        transition=dict(duration=420, easing='cubic-in-out'),
    )
)
st.set_page_config(page_title='APL Logistics | Supply Chain Intelligence', page_icon='📊', layout='wide')

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800;900&display=swap');
:root{--bg:#07130F;--panel:rgba(14,32,26,.88);--panel2:rgba(19,43,35,.94);--line:rgba(108,170,143,.25);--text:#F5F5E9;--muted:#A8BCB1;--cyan:#69DDBA;--blue:#72B7FF;--violet:#B5A0FF;--pink:#FF8A78;--green:#58E0BB;--amber:#E9C681}
html,body,[class*="css"]{font-family:'Inter',sans-serif}
[data-testid="stAppViewContainer"]{background:radial-gradient(ellipse at 8% 0%,rgba(27,128,91,.2),transparent 34%),radial-gradient(ellipse at 92% 10%,rgba(195,153,78,.12),transparent 27%),linear-gradient(135deg,#07130F 0%,#0B1C16 50%,#08130F 100%);color:var(--text)}
[data-testid="stHeader"]{background:rgba(7,19,15,.88)}
.block-container{max-width:1680px;padding-top:1.65rem;padding-bottom:2.8rem}
[data-testid="stSidebar"]{background:linear-gradient(180deg,#0A1B15 0%,#10271F 55%,#091710 100%);border-right:1px solid rgba(108,170,143,.24);box-shadow:8px 0 34px rgba(0,0,0,.16)}
[data-testid="stSidebar"] *{color:#EAF1FF!important}
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p{color:#A8BCB1!important}
[data-testid="stSidebar"] label{font-weight:650!important}
[data-testid="stSidebar"] [data-baseweb="select"]>div,[data-testid="stSidebar"] [data-testid="stMultiSelect"]>div{background:rgba(8,24,18,.88);border:1px solid rgba(108,170,143,.3);border-radius:12px}
[data-testid="stMarkdownContainer"] p,[data-testid="stMarkdownContainer"] li{color:#DDEBE6}
h1,h2,h3,h4{color:#F5F5E9!important;font-weight:800!important;letter-spacing:-.035em}
[data-testid="stCaptionContainer"],.apl-section-note{color:#A8BCB1!important}
[data-testid="stMetric"]{background:linear-gradient(145deg,rgba(25,55,43,.96),rgba(12,31,24,.98));border:1px solid rgba(108,170,143,.3);border-radius:20px;padding:18px 20px;box-shadow:0 12px 30px rgba(0,0,0,.24),inset 0 1px 0 rgba(255,255,255,.055);}
[data-testid="stMetricLabel"]{color:#B8CEC1!important;font-weight:700!important}
[data-testid="stMetricValue"]{color:#FFFFFF!important;font-weight:850!important}
[data-testid="stMetricDelta"]{font-weight:700!important}
.stTabs [data-baseweb="tab-list"]{gap:8px;background:rgba(10,27,20,.94);padding:9px;border-radius:17px;border:1px solid rgba(108,170,143,.23);flex-wrap:wrap;box-shadow:0 8px 25px rgba(0,0,0,.18)}
.stTabs [data-baseweb="tab"]{height:44px;border-radius:11px;padding:0 15px;color:#A8BCB1;font-weight:700;background:transparent}
.stTabs [aria-selected="true"]{background:linear-gradient(115deg,#236D55,#B58C48)!important;color:#FFFDF5!important;box-shadow:0 5px 18px rgba(70,154,112,.24)}
[data-testid="stPlotlyChart"],[data-testid="stDataFrame"],[data-testid="stTable"]{background:linear-gradient(145deg,rgba(17,39,30,.94),rgba(9,25,18,.97));border:1px solid rgba(108,170,143,.22);border-radius:19px;padding:10px;box-shadow:0 12px 32px rgba(0,0,0,.22)}
[data-testid="stDataFrame"]{overflow:hidden}
[data-testid="stDataFrame"] [role="columnheader"]{background:#18392D!important;color:#F5F5E9!important;font-weight:800!important}
[data-testid="stDataFrame"] [role="gridcell"]{background:#0E231A!important;color:#DDEBE6!important}
[data-testid="stExpander"]{border:1px solid rgba(108,170,143,.25);border-radius:15px;background:rgba(14,32,25,.78)}
[data-testid="stExpander"] summary{font-weight:750;color:#F5F5E9}
[data-testid="stAlert"]{border-radius:15px;background:rgba(18,44,33,.88);border:1px solid rgba(108,170,143,.24)}
.stButton>button,.stDownloadButton>button{border-radius:12px;font-weight:800;border:1px solid #5BBF98;background:linear-gradient(110deg,#236D55,#8B713D);color:#FFFDF5;min-height:44px;box-shadow:0 6px 18px rgba(35,109,85,.2)}
.stButton>button:hover,.stDownloadButton>button:hover{border-color:#E9C681;background:linear-gradient(110deg,#2B8667,#B58C48);color:#fff;box-shadow:0 8px 24px rgba(91,191,152,.26)}
hr{border-color:rgba(108,170,143,.2)}
.apl-hero{background:radial-gradient(circle at 85% 18%,rgba(233,198,129,.2),transparent 28%),linear-gradient(112deg,#10291F 0%,#1D5945 54%,#163B30 100%);border:1px solid rgba(184,210,157,.32);border-radius:25px;padding:32px 36px;color:white;margin:0 0 22px;box-shadow:0 18px 48px rgba(0,0,0,.28),inset 0 1px 0 rgba(255,255,255,.12);position:relative;overflow:hidden}
.apl-hero:after{content:"";position:absolute;width:320px;height:320px;right:-72px;top:-176px;border:1px solid rgba(233,198,129,.45);border-radius:50%;box-shadow:0 0 0 30px rgba(233,198,129,.07),0 0 0 68px rgba(233,198,129,.045),0 0 65px rgba(88,224,187,.2)}
.apl-hero .eyebrow{font-size:11px;font-weight:900;letter-spacing:.2em;color:#E9C681;text-transform:uppercase}
.apl-hero .headline{font-size:30px;line-height:1.2;font-weight:900;margin:5px 0 6px;color:#fff}
.apl-hero .subline{font-size:13px;color:#DDEBE6}
.apl-section-banner{padding:15px 19px;margin:7px 0 18px;border-radius:14px;background:linear-gradient(105deg,rgba(35,109,85,.3),rgba(181,140,72,.17),rgba(41,125,98,.18));border:1px solid rgba(108,170,143,.27);border-left:4px solid #E9C681;color:#F5F5E9;font-size:13px;font-weight:850;letter-spacing:.055em;box-shadow:0 7px 22px rgba(0,0,0,.16)}
.geo-heading{display:flex;align-items:center;justify-content:space-between;gap:12px;padding:14px 17px;margin:9px 0 15px;border-radius:13px;background:linear-gradient(100deg,rgba(35,109,85,.26),rgba(181,140,72,.13));border:1px solid var(--line);border-left:4px solid var(--amber);color:#F5F5E9;font-weight:850;letter-spacing:.05em;font-size:13px}
.geo-heading small{color:#B8CEC1;font-size:11px;font-weight:650}
.apl-kpi{min-height:126px;padding:19px 20px;border-radius:18px;color:#fff!important;box-shadow:0 10px 28px rgba(0,0,0,.25),inset 0 1px 0 rgba(255,255,255,.22);position:relative;overflow:hidden;border:1px solid rgba(255,255,255,.25);transition:transform .2s ease,box-shadow .2s ease}
.apl-kpi:hover{transform:translateY(-4px);box-shadow:0 14px 34px rgba(30,100,240,.24),0 0 22px rgba(75,145,255,.18)}
.apl-kpi:after{content:"";position:absolute;width:145px;height:145px;right:-42px;top:-68px;border:1px solid rgba(255,255,255,.28);border-radius:50%;box-shadow:0 0 0 18px rgba(255,255,255,.07),0 0 35px rgba(255,255,255,.10)}
.apl-kpi-label{color:rgba(255,255,255,.91)!important;font-size:11px;font-weight:850;letter-spacing:.09em;text-transform:uppercase}
.apl-kpi-value{color:#fff!important;font-size:clamp(22px,2.1vw,31px);line-height:1.25;font-weight:900;letter-spacing:-.04em;margin-top:13px;overflow-wrap:anywhere;text-shadow:0 2px 12px rgba(0,0,0,.16)}
[data-testid="stMetricDelta"]{color:#E9C681!important}
.apl-kpi-revenue{background:linear-gradient(135deg,#175B49 0%,#238C6D 58%,#55CFA5 100%)}
.apl-kpi-profit{background:linear-gradient(135deg,#805D2D 0%,#B58C48 58%,#E9C681 100%)}
.apl-kpi-margin{background:linear-gradient(135deg,#345B67 0%,#397F83 58%,#61B8AE 100%)}
.apl-kpi-records{background:linear-gradient(135deg,#294A3B 0%,#41735B 58%,#78A77E 100%)}
.apl-kpi-customers{background:linear-gradient(135deg,#1F5E5A 0%,#268F82 58%,#62C5AD 100%)}
.apl-kpi-products{background:linear-gradient(135deg,#70513C 0%,#A67350 58%,#D3A071 100%)}
[data-baseweb="select"]>div,[data-baseweb="input"]>div,[data-baseweb="textarea"]>div{background:#0E231A!important;border-color:rgba(108,170,143,.3)!important;color:#F5F5E9!important}
input,textarea{color:#F3F7FF!important}
.apl-hero:after{animation:apl-orbit 12s ease-in-out infinite}
.apl-kpi{animation:apl-rise .65s cubic-bezier(.2,.75,.25,1) both}
[data-testid="stMetric"]{transition:transform .22s ease,border-color .22s ease,box-shadow .22s ease;animation:apl-rise .55s cubic-bezier(.2,.75,.25,1) both}
[data-testid="stMetric"]:hover{transform:translateY(-3px);border-color:rgba(83,198,255,.65);box-shadow:0 12px 30px rgba(22,110,220,.2),inset 0 1px 0 rgba(255,255,255,.08)}
[data-testid="stPlotlyChart"]{transition:transform .24s ease,border-color .24s ease,box-shadow .24s ease;animation:apl-rise .68s cubic-bezier(.2,.75,.25,1) both}
[data-testid="stPlotlyChart"]:hover{transform:translateY(-2px);border-color:rgba(83,198,255,.5);box-shadow:0 12px 30px rgba(22,110,220,.16)}
[data-testid="stDataFrame"]{animation:apl-select-in .38s cubic-bezier(.2,.75,.25,1) both}
.apl-selection-label{display:inline-flex;align-items:center;margin:8px 0 6px;padding:8px 12px;border:1px solid rgba(233,198,129,.42);border-left:3px solid #E9C681;border-radius:9px;background:linear-gradient(100deg,rgba(35,109,85,.3),rgba(181,140,72,.16));color:#FFF0B3;font-size:10px;font-weight:850;letter-spacing:.1em;animation:apl-select-in .32s ease-out both}
[data-testid="stDataFrame"],[data-testid="stTable"]{transition:border-color .22s ease,box-shadow .22s ease}
.stTabs [data-baseweb="tab"]{transition:background .2s ease,color .2s ease,transform .2s ease}
.stTabs [data-baseweb="tab"]:hover{transform:translateY(-1px);color:#fff}
.apl-section-banner{backdrop-filter:blur(12px)}
@keyframes apl-rise{from{opacity:0;transform:translateY(12px)}to{opacity:1;transform:translateY(0)}}
@keyframes apl-select-in{from{opacity:0;transform:translateY(9px) scale(.99)}to{opacity:1;transform:translateY(0) scale(1)}}
@keyframes apl-orbit{0%,100%{transform:translate3d(0,0,0) scale(1)}50%{transform:translate3d(-12px,10px,0) scale(1.04)}}
@media(max-width:900px){.block-container{padding-left:1rem;padding-right:1rem}.apl-hero .headline{font-size:22px}.stTabs [data-baseweb="tab"]{padding:0 9px;font-size:12px}}
@media(prefers-reduced-motion:reduce){*,*::before,*::after{animation-duration:.01ms!important;animation-iteration-count:1!important;scroll-behavior:auto!important;transition-duration:.01ms!important}}
</style>
""", unsafe_allow_html=True)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_CANDIDATES = [os.path.join(BASE_DIR, 'APL_Logistics_Public_Safe.csv.gz'), os.path.join(BASE_DIR, 'data', 'APL_Logistics_Public_Safe.csv.gz')]
PRIVATE_COLUMNS = ['Customer Fname', 'Customer Lname', 'Customer Street', 'Customer Zipcode', 'Customer City', 'Customer State', 'Customer Country', 'Customer Id', 'Order Customer Id', 'Latitude', 'Longitude']
REQUIRED_COLUMNS = ['Sales', 'Order Item Total', 'Order Item Profit Ratio', 'Order Item Discount', 'Order Item Product Price', 'Order Profit Per Order', 'Order Item Quantity', 'Product Name', 'Category Name', 'Market', 'Customer Segment', 'Delivery Status', 'Shipping Mode', 'Order Item Discount Rate', 'Order Region', 'Order Country', 'Order Status', 'Days for shipping (real)', 'Days for shipment (scheduled)']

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
    data['Customer_Key'] = anonymized_customer_keys(data)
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
valid_discount_rates = df['Discount (%)'].between(0, 100)
valid_discount_values = df.loc[valid_discount_rates, 'Discount (%)']
discount_max = max(
    25.0,
    min(100.0, float(math.ceil(valid_discount_values.max())))
    if not valid_discount_values.empty else 25.0,
)
discount_range = st.sidebar.slider(
    'Discount rate (%)',
    0.0,
    discount_max,
    (0.0, discount_max),
    0.5,
)
st.sidebar.caption('Missing or out-of-range discount values are excluded from analysis and listed in Data Quality.')
filtered = df
filter_map = {'Market': markets, 'Customer Segment': segments, 'Category Name': categories, 'Product Name': products, 'Order Region': regions, 'Order Country': countries, 'Delivery Status': delivery_status, 'Order Status': order_status, 'Shipping Mode': shipping_modes}
for col, selected in filter_map.items():
    if selected:
        filtered = filtered[filtered[col].isin(selected)]
filtered = filtered[
    filtered['Discount (%)'].between(discount_range[0], discount_range[1])
    & filtered['Discount (%)'].between(0, 100)
].copy()
revenue = filtered['Order Item Total'].sum()
gross_sales = filtered['Sales'].sum()
discount_amount = filtered['Order Item Discount'].sum()
profit = filtered['Order Profit Per Order'].sum()
margin = safe_margin(profit, revenue)
margin_display = f'{margin:.2f}%' if margin is not None else 'N/A'
records = len(filtered)
customers = filtered['Customer_Key'].nunique()
product_count = filtered['Product Name'].nunique()
quantity = filtered['Order Item Quantity'].sum()
st.caption(
    f'Showing {records:,} of {len(df):,} source records after filters. '
    f'Net Revenue = Order Item Total ({revenue:,.2f}); Gross Sales = Sales ({gross_sales:,.2f}); '
    f'recorded discounts = {discount_amount:,.2f}. Profit is summed at item-line/source-row level; '
    'the dataset has no Order Id, so no unique-order roll-up is claimed.'
)
kpi_items = [
    ('Net Revenue', f'{revenue:,.2f}', 'revenue'),
    ('Gross Sales', f'{gross_sales:,.2f}', 'profit'),
    ('Item-line Profit', f'{profit:,.2f}', 'margin'),
    ('Net Profit Margin', margin_display, 'records'),
    ('Records', f'{records:,}', 'customers'),
    ('Customers', f'{customers:,}', 'products'),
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
st.caption(
    'Charts are interactive: click a point or use box/lasso selection to see '
    'the selected chart values in a table.'
)
tabs = st.tabs(['Executive Overview', 'Customer Intelligence', 'Product & Category', 'Discount Analyzer', 'Market & Geography', 'Delivery & Shipping', 'Business Insights', 'Data Quality & Explorer'])

def grouped_metrics(frame, group_col):
    result = frame.groupby(group_col, dropna=False, as_index=False).agg(Revenue=('Order Item Total', 'sum'), Gross_Sales=('Sales', 'sum'), Discount=('Order Item Discount', 'sum'), Profit=('Order Profit Per Order', 'sum'), Records=('Sales', 'size'), Quantity=('Order Item Quantity', 'sum'))
    result = result.rename(columns={'Gross_Sales': 'Gross Sales'})
    result['Profit Margin (%)'] = safe_margin(result['Profit'], result['Revenue'])
    return result
with tabs[0]:
    st.subheader('Executive Command Center')
    st.markdown(
        '<div class="apl-section-banner">01 · EXECUTIVE SCORECARD &amp; BUSINESS PERFORMANCE</div>',
        unsafe_allow_html=True
    )

    # 01 — Executive KPI Intelligence
    st.markdown("### 01. Executive KPI Intelligence")
    e1, e2, e3, e4 = st.columns(4)
    e1.metric("Net Revenue", f"{revenue:,.0f}")
    e2.metric("Gross Sales", f"{gross_sales:,.0f}")
    e3.metric("Item-line Profit", f"{profit:,.0f}")
    e4.metric("Net Profit Margin", margin_display)
    st.caption(f"Recorded discounts: {discount_amount:,.2f} | Net margin = item-line profit ÷ Order Item Total.")

    st.divider()

    # 02 —     # 02 — Premium Segment Intelligence
    st.markdown("### 02. Net Revenue & Profit by Customer Segment")
    st.caption("Segment-level net revenue scale, item-line profit contribution and net margin intelligence.")

    segment_data = grouped_metrics(filtered, 'Customer Segment')
    segment_data = segment_data.sort_values('Revenue', ascending=False)

    segment_colors = {
        'Consumer': '#39E6B2',
        'Corporate': '#FFD166',
        'Home Office': '#5DA9FF'
    }

    if not segment_data.empty:
        total_segment_revenue = segment_data['Revenue'].sum()

        seg_cols = st.columns(min(3, len(segment_data)))

        for col, (_, row) in zip(seg_cols, segment_data.iterrows()):
            share = (
                row['Revenue'] / total_segment_revenue * 100
                if total_segment_revenue > 0 else float('nan')
            )
            color = segment_colors.get(
                str(row['Customer Segment']), '#4D8DFF'
            )

            with col:
                st.markdown(f"""
                <div style="
                    background:linear-gradient(135deg,rgba(20,49,91,.98),rgba(36,25,83,.96));
                    border:1px solid {color}88;
                    border-left:4px solid {color};
                    border-radius:17px;
                    padding:19px;
                    min-height:155px;
                    box-shadow:0 9px 28px rgba(0,0,0,.25);
                    margin-bottom:12px;">
                    <div style="font-size:11px;color:#B9C9E8;font-weight:800;
                                letter-spacing:1.2px;text-transform:uppercase;">
                        {row['Customer Segment']}
                    </div>
                    <div style="font-size:25px;font-weight:900;color:{color};
                                margin-top:12px;">
                        {row['Revenue']:,.0f}
                    </div>
                    <div style="font-size:12px;color:#D8E5FF;margin-top:5px;">
                        Revenue
                    </div>
                    <div style="display:flex;justify-content:space-between;
                                margin-top:15px;font-size:12px;color:#D8E5FF;">
                        <span>Profit: {row['Profit']:,.0f}</span>
                        <span>Margin: {row['Profit Margin (%)']:.2f}%</span>
                    </div>
                    <div style="height:6px;background:#263858;border-radius:8px;
                                margin-top:10px;overflow:hidden;">
                        <div style="height:6px;width:{min(max(share, 0), 100):.2f}%;
                                    background:{color};border-radius:8px;"></div>
                    </div>
                    <div style="font-size:10px;color:#AFC1E4;margin-top:5px;">
                        Revenue contribution: {share:.1f}%
                    </div>
                </div>
                """, unsafe_allow_html=True)

        st.markdown("#### Segment Performance Analytics")
        s1, s2 = st.columns(2, gap="large")

        with s1:
            fig = px.scatter(
                segment_data,
                x='Revenue',
                y='Profit',
                size='Records',
                color='Customer Segment',
                text='Customer Segment',
                hover_data=['Quantity', 'Profit Margin (%)'],
                color_discrete_map=segment_colors,
                size_max=65,
                title='Revenue vs Profit — Segment Bubble Analysis'
            )
            fig.update_traces(
                textposition='top center',
                marker=dict(line=dict(color='white', width=1.2), opacity=.9)
            )
            fig.update_layout(
                height=440,
                margin=dict(l=15, r=15, t=65, b=15)
            )
            render_interactive_chart(
                fig, use_container_width=True, key='exec_segment_bubble'
            )

        with s2:
            fig = px.bar(
                segment_data.sort_values('Profit Margin (%)'),
                x='Profit Margin (%)',
                y='Customer Segment',
                orientation='h',
                color='Profit Margin (%)',
                color_continuous_scale=[
                    '#FF6B8A', '#A78BFA', '#5DA9FF', '#39E6B2'
                ],
                text='Profit Margin (%)',
                hover_data=['Revenue', 'Profit', 'Records'],
                title='Segment Profit Margin Comparison'
            )
            fig.update_traces(
                texttemplate='%{x:.2f}%',
                textposition='outside',
                cliponaxis=False
            )
            fig.update_layout(
                height=440,
                margin=dict(l=15, r=45, t=65, b=15)
            )
            render_interactive_chart(
                fig, use_container_width=True, key='exec_segment_margin'
            )
    else:
        st.info("No segment data available for the current filters.")    # 03 — Profit Health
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
        render_interactive_chart(fig, use_container_width=True, key='exec_profit_health')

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
        render_interactive_chart(fig, use_container_width=True, key='exec_profit_records')

    st.divider()

    # 
    # 04 — Market Share by Region | World Map

    st.markdown("### 04. Market Share by Region")
    st.caption("World Map | Regional Gross Sales Distribution Across Countries")

    # Required columns validation
    required_cols = ["Sales", "Order Country", "Order Region"]
    missing_cols = [col for col in required_cols if col not in filtered.columns]

    if missing_cols:
        st.warning(f"Required columns missing: {', '.join(missing_cols)}")

    else:
        # Clean data
        map_data = filtered[
            ["Sales", "Order Country", "Order Region"]
        ].copy()

        map_data["Sales"] = pd.to_numeric(
            map_data["Sales"], errors="coerce"
        )

        map_data = map_data.dropna(
            subset=["Sales", "Order Country", "Order Region"]
        )

        # Region-wise market share
        region_sales = (
            map_data.groupby("Order Region")["Sales"]
            .sum()
            .reset_index(name="Region Revenue")
        )

        total_revenue = region_sales["Region Revenue"].sum()

        region_sales["Market Share (%)"] = (
            region_sales["Region Revenue"] / total_revenue * 100
            if total_revenue > 0 else float('nan')
        )

        # Country-wise sales
        country_sales = (
            map_data.groupby(
                ["Order Country", "Order Region"]
            )["Sales"]
            .sum()
            .reset_index(name="Country Revenue")
        )

        # Country contribution to total revenue
        country_sales["Country Share (%)"] = (
            country_sales["Country Revenue"] / total_revenue * 100
            if total_revenue > 0 else float('nan')
        )

        # Add regional market share to each country
        country_sales = country_sales.merge(
            region_sales[
                ["Order Region", "Region Revenue", "Market Share (%)"]
            ],
            on="Order Region",
            how="left"
        )

        # World Map
        fig_region_map = px.choropleth(
            country_sales,
            locations="Order Country",
            locationmode="country names",
            color="Country Share (%)",
            hover_name="Order Country",
            hover_data={
                "Order Region": True,
                "Country Revenue": ":,.2f",
                "Country Share (%)": ":.2f",
                "Region Revenue": ":,.2f",
                "Market Share (%)": ":.2f"
            },
            color_continuous_scale=[
                "#14382E",
                "#167B61",
                "#39B98D",
                "#FFD166",
                "#FFF0B3"
            ],
            title="Global Gross Sales Distribution & Regional Market Share",
            labels={
                "Country Share (%)": "Country Share (%)",
                "Order Region": "Region"
            }
        )

        fig_region_map.update_geos(
            showcoastlines=True,
            coastlinecolor="#526477",
            showland=True,
            landcolor="#182638",
            showocean=True,
            oceancolor="#091522",
            showcountries=True,
            countrycolor="#526477",
            projection_type="natural earth"
        )

        fig_region_map.update_layout(
            template="plotly_dark",
            height=580,
            margin=dict(l=0, r=0, t=65, b=0),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            title_font=dict(size=20),
            coloraxis_colorbar=dict(
                title="Country Share (%)"
            )
        )

        render_interactive_chart(
            fig_region_map,
            use_container_width=True,
            key="exec_market_share_world_map"
        )

        # Regional Market Share Table
        st.markdown("#### Regional Market Share Breakdown")

        region_display = region_sales.sort_values(
            "Market Share (%)", ascending=False
        ).copy()

        region_display["Region Revenue"] = region_display[
            "Region Revenue"
        ].map(lambda x: f"${x:,.2f}")

        region_display["Market Share (%)"] = region_display[
            "Market Share (%)"
        ].map(lambda x: f"{x:.2f}%")

        st.dataframe(
            region_display,
            use_container_width=True,
            hide_index=True
        )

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
            color_continuous_scale=['#FF6B8A', '#FFD166', '#39E6B2', '#5DA9FF'],
            text='Revenue',
            hover_data=['Profit', 'Records', 'Profit Margin (%)'],
            title='Top 15 Regions by Revenue'
        )
        fig.update_traces(
            texttemplate='%{x:,.3s}',
            textposition='outside'
        )
        fig.update_layout(height=550)
        render_interactive_chart(fig, use_container_width=True, key='exec_region_bar')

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
                color_continuous_scale=['#FF6B8A', '#FFD166', '#39E6B2', '#5DA9FF'],
                size_max=55,
                title='Region Revenue vs Profit — Bubble Size = Records'
            )
            fig.add_hline(
                y=0,
                line_dash='dash',
                line_color='#FF4FA3'
            )
            fig.update_layout(height=470)
            render_interactive_chart(fig, use_container_width=True, key='exec_region_bubble')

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
                color_discrete_sequence=['#39E6B2'],
                hover_data=['Profit', 'Profit Margin (%)'],
                title='Revenue Across Top 15 Regions'
            )
            fig.update_traces(line_width=4, marker_size=10)
            fig.update_layout(height=420)
            render_interactive_chart(fig, use_container_width=True, key='exec_region_line')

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
            render_interactive_chart(fig, use_container_width=True, key='exec_delivery')

        with d2:
            fig = px.bar(
                delivery_data,
                x='Delivery Status',
                y='Revenue',
                color='Profit',
                color_continuous_scale=['#FF6B8A', '#FFD166', '#39E6B2'],
                title='Revenue by Delivery Status',
                hover_data=['Profit', 'Records']
            )
            fig.update_layout(height=400)
            render_interactive_chart(fig, use_container_width=True, key='exec_delivery_revenue')

        st.divider()


        # 09 — Premium Product & Category Intelligence
        st.markdown("### 09. PRODUCT PORTFOLIO & CATEGORY INTELLIGENCE")
        st.caption("Global product contribution | Revenue concentration | Profitability analysis")

        product_tree = filtered.groupby(
            ['Category Name', 'Product Name'], as_index=False
        ).agg(
            Revenue=('Order Item Total', 'sum'),
            Gross_Sales=('Sales', 'sum'),
            Profit=('Order Profit Per Order', 'sum'),
            Quantity=('Order Item Quantity', 'sum')
        )

        if not product_tree.empty:
            product_tree['Margin'] = safe_margin(
                product_tree['Profit'],
                product_tree['Revenue'],
            )

            # Portfolio KPIs
            total_product_revenue = product_tree['Revenue'].sum()
            total_product_profit = product_tree['Profit'].sum()
            total_products = product_tree['Product Name'].nunique()
            total_categories = product_tree['Category Name'].nunique()
            loss_products = product_tree.loc[
                product_tree['Profit'] < 0, 'Product Name'
            ].nunique()

            avg_product_margin = safe_margin(
                total_product_profit,
                total_product_revenue,
            )

            st.markdown("""
            <div style="font-size:12px;color:#8FA8C8;letter-spacing:2px;
            margin:12px 0 8px 0;">PRODUCT PORTFOLIO SCORECARD</div>
            """, unsafe_allow_html=True)

            k1, k2, k3, k4, k5 = st.columns(5)

            portfolio_cards = [
                ("PORTFOLIO REVENUE", f"${total_product_revenue:,.0f}", "#36C5F0"),
                ("REPORTED PROFIT", f"${total_product_profit:,.0f}", "#22D3A6"),
                ("PRODUCTS", f"{total_products:,}", "#A78BFA"),
                ("CATEGORIES", f"{total_categories:,}", "#F5B942"),
                ("LOSS PRODUCTS", f"{loss_products:,}", "#FB7185"),
            ]

            for col, (label, value, color) in zip(
                [k1, k2, k3, k4, k5], portfolio_cards
            ):
                with col:
                    st.markdown(f"""
                    <div style="background:linear-gradient(135deg,#111E35,#172B49);
                    border:1px solid {color}55;border-radius:14px;
                    padding:17px 13px;min-height:105px;">
                        <div style="font-size:10px;color:#A8B8D0;
                        letter-spacing:1px;">{label}</div>
                        <div style="font-size:23px;font-weight:800;
                        color:{color};margin-top:12px;">{value}</div>
                    </div>
                    """, unsafe_allow_html=True)

            st.markdown("")

            # Category-level contribution
            category_tree = product_tree.groupby(
                'Category Name', as_index=False
            ).agg(
                Revenue=('Revenue', 'sum'),
                Profit=('Profit', 'sum'),
                Quantity=('Quantity', 'sum'),
                Products=('Product Name', 'nunique')
            )

            category_tree['Margin'] = safe_margin(
                category_tree['Profit'],
                category_tree['Revenue'],
            )

            left, right = st.columns([1.65, 1])

            with left:
                st.markdown("#### 🌐 Category → Product Revenue Treemap")

                fig = px.treemap(
                    product_tree,
                    path=['Category Name', 'Product Name'],
                    values='Revenue',
                    color='Margin',
                    color_continuous_scale=[
                        [0.0, '#EF4444'],
                        [0.25, '#F97316'],
                        [0.5, '#FACC15'],
                        [0.75, '#22C55E'],
                        [1.0, '#06B6D4']
                    ],
                    hover_data={
                        'Revenue': ':,.2f',
                        'Profit': ':,.2f',
                        'Quantity': ':,.0f',
                        'Margin': ':.2f'
                    }
                )
                fig.update_traces(
                    textinfo='label+percent parent',
                    marker=dict(line=dict(width=1.5, color='#17243B')),
                    tiling=dict(packing='squarify', pad=3),
                    hovertemplate=(
                        '<b>%{label}</b><br>'
                        'Revenue: %{value:,.2f}<br>'
                        'Profit Margin: %{color:.2f}%<br>'
                        '<extra></extra>'
                    )
                )
                fig.update_layout(
                    height=570,
                    margin=dict(t=15, l=5, r=5, b=5),
                    coloraxis_colorbar=dict(title='Margin %'),
                    paper_bgcolor='rgba(0,0,0,0)',
                    plot_bgcolor='rgba(0,0,0,0)'
                )
                render_interactive_chart(
                    fig, use_container_width=True,
                    key='exec_product_treemap'
                )

            with right:
                st.markdown("#### 📊 Category Profitability")

                category_chart = category_tree.sort_values(
                    'Profit', ascending=True
                )

                fig = px.bar(
                    category_chart,
                    x='Profit',
                    y='Category Name',
                    orientation='h',
                    color='Margin',
                    color_continuous_scale='RdYlGn',
                    hover_data=['Revenue', 'Products', 'Quantity'],
                    title='Profit by Category'
                )
                fig.update_layout(
                    height=570,
                    margin=dict(t=45, l=5, r=5, b=5),
                    yaxis_title='',
                    xaxis_title='Profit',
                    coloraxis_colorbar=dict(title='Margin %')
                )
                render_interactive_chart(
                    fig, use_container_width=True,
                    key='exec_category_profitability'
                )

            # Product leaderboard
            st.markdown("#### 🏆 Product Performance Intelligence")

            top_col, loss_col = st.columns(2)

            with top_col:
                st.markdown("**Top 10 Revenue Generating Products**")
                top_products = product_tree.nlargest(10, 'Revenue')[
                    ['Product Name', 'Revenue', 'Profit', 'Margin']
                ].copy()
                top_products['Margin'] = top_products['Margin'].round(2)
                st.dataframe(
                    top_products,
                    use_container_width=True,
                    hide_index=True,
                    height=350
                )

            with loss_col:
                st.markdown("**10 Highest Loss-Making Products**")
                loss_products_table = product_tree.nsmallest(10, 'Profit')[
                    ['Product Name', 'Revenue', 'Profit', 'Margin']
                ].copy()
                loss_products_table['Margin'] = (
                    loss_products_table['Margin'].round(2)
                )
                st.dataframe(
                    loss_products_table,
                    use_container_width=True,
                    hide_index=True,
                    height=350
                )

            avg_product_margin_display = (
                f'{avg_product_margin:.2f}%'
                if avg_product_margin is not None else 'N/A'
            )
            st.caption(
                f"Portfolio average profit margin: {avg_product_margin_display} "
                "| Treemap area represents revenue; colour represents profit margin. "
                "Negative margins indicate loss-making products."
            )

        else:
            st.info("No product and category data available for the selected filters.")

        st.divider()


        # 10 — Executive Risk and Intelligence
            # 10 — Premium Executive Risk Intelligence
        st.markdown("### 10. Executive Risk & Intelligence")
        st.caption(
            "Loss exposure, customer risk, product risk and market-level profit distribution."
        )

        profit_col = 'Order Profit Per Order'

        loss_records = int((filtered[profit_col] < 0).sum())

        customer_profit = filtered.groupby('Customer_Key')[profit_col].sum()
        product_profit = filtered.groupby('Product Name')[profit_col].sum()

        loss_customers = int((customer_profit < 0).sum())
        loss_products = int((product_profit < 0).sum())

        loss_exposure = abs(
            filtered.loc[filtered[profit_col] < 0, profit_col].sum()
        )

        total_records = len(filtered)
        loss_record_rate = (
            loss_records / total_records * 100 if total_records else 0
        )

        risk_cards = [
            (
                "LOSS-MAKING RECORDS",
                f"{loss_records:,}",
                f"{loss_record_rate:.1f}% of filtered records",
                "#FF6B8A",
                "linear-gradient(130deg,#7C2941,#D84F70)"
            ),
            (
                "LOSS-MAKING CUSTOMERS",
                f"{loss_customers:,}",
                "Negative aggregate customer profit",
                "#FFD166",
                "linear-gradient(130deg,#76552D,#C89B46)"
            ),
            (
                "LOSS-MAKING PRODUCTS",
                f"{loss_products:,}",
                "Negative aggregate product profit",
                "#A78BFA",
                "linear-gradient(130deg,#473A7F,#8066D8)"
            ),
            (
                "LOSS EXPOSURE",
                f"{loss_exposure:,.0f}",
                "Sum of negative-profit records",
                "#5DA9FF",
                "linear-gradient(130deg,#234E78,#3D83C4)"
            )
        ]

        risk_cols = st.columns(4, gap="medium")

        for col, (label, value, note, color, gradient) in zip(
            risk_cols, risk_cards
        ):
            with col:
                st.markdown(f"""
                <div style="
                    min-height:145px;
                    padding:18px;
                    border-radius:17px;
                    background:{gradient};
                    border:1px solid rgba(255,255,255,.28);
                    box-shadow:0 10px 28px rgba(0,0,0,.27);
                    position:relative;
                    overflow:hidden;">
                    <div style="font-size:10px;font-weight:900;
                                letter-spacing:1px;color:#FFFFFFDD;">
                        {label}
                    </div>
                    <div style="font-size:27px;font-weight:900;
                                color:white;margin-top:13px;">
                        {value}
                    </div>
                    <div style="font-size:10px;color:#FFFFFFD9;margin-top:8px;">
                        {note}
                    </div>
                </div>
                """, unsafe_allow_html=True)

        st.markdown("#### Market Risk & Profit Distribution")

        box_data = filtered[
            ['Market', profit_col]
        ].dropna().copy()

        if len(box_data) > 5000:
            box_data = box_data.sample(5000, random_state=42)

        market_risk = filtered.groupby('Market', as_index=False).agg(
            Loss_Records=(
                profit_col,
                lambda x: int((x < 0).sum())
            ),
            Loss_Exposure=(
                profit_col,
                lambda x: abs(x[x < 0].sum())
            ),
            Total_Profit=(profit_col, 'sum')
        )

        r1, r2 = st.columns([1.35, 1], gap="large")

        with r1:
            if not box_data.empty:
                fig = px.box(
                    box_data,
                    x='Market',
                    y=profit_col,
                    color='Market',
                    points=False,
                    color_discrete_sequence=[
                        '#39E6B2', '#FFD166', '#5DA9FF',
                        '#FF6B8A', '#A78BFA'
                    ],
                    title='Profit Distribution Across Global Markets'
                )
                fig.add_hline(
                    y=0,
                    line_dash='dash',
                    line_color='#FF6B8A',
                    annotation_text='Zero Profit'
                )
                fig.update_layout(
                    height=470,
                    margin=dict(l=15, r=15, t=65, b=15)
                )
                render_interactive_chart(
                    fig,
                    use_container_width=True,
                    key='exec_risk_market_box'
                )

        with r2:
            if not market_risk.empty:
                fig = px.bar(
                    market_risk.sort_values('Loss_Exposure'),
                    x='Loss_Exposure',
                    y='Market',
                    orientation='h',
                    color='Loss_Exposure',
                    color_continuous_scale=['#FFD166', '#FF6B8A'],
                    text='Loss_Exposure',
                    hover_data=['Loss_Records', 'Total_Profit'],
                    title='Market-wise Loss Exposure'
                )
                fig.update_traces(
                    texttemplate='%{x:,.3s}',
                    textposition='outside',
                    cliponaxis=False
                )
                fig.update_layout(
                    height=470,
                    margin=dict(l=15, r=45, t=65, b=15)
                )
                render_interactive_chart(
                    fig,
                    use_container_width=True,
                    key='exec_risk_market_exposure'
                )

        st.markdown("#### Executive Risk Alerts")

        alert1, alert2 = st.columns(2)

        with alert1:
            if loss_records > 0:
                st.warning(
                    f"{loss_records:,} records show negative profit "
                    f"({loss_record_rate:.2f}% of filtered records)."
                )
            else:
                st.success("No negative-profit records in this selection.")

            if loss_customers > 0:
                st.warning(
                    f"{loss_customers:,} customers have negative aggregate profit."
                )
            else:
                st.success("No loss-making customers in this selection.")

        with alert2:
            if loss_products > 0:
                st.warning(
                    f"{loss_products:,} products have negative aggregate profit."
                )
            else:
                st.success("No loss-making products in this selection.")

            st.info(
                f"Total negative-record loss exposure: {loss_exposure:,.2f}"
            )

        st.caption(
            "Loss exposure is the absolute sum of negative-profit records. "
            "Customer and product risk counts use aggregate profit. "
            "Box plot shows record-level distribution; it is not a candlestick chart."
        )
with tabs[1]:
    st.subheader('Customer Profitability Intelligence')
    st.markdown('<div class="apl-section-banner">02 · CUSTOMER VALUE, PROFITABILITY &amp; ACCOUNT RISK</div>', unsafe_allow_html=True)
    customer = filtered.groupby('Customer_Key', as_index=False).agg(Revenue=('Order Item Total', 'sum'), Gross_Sales=('Sales', 'sum'), Profit=('Order Profit Per Order', 'sum'), Records=('Sales', 'size'), Quantity=('Order Item Quantity', 'sum'))
    customer['Profit Margin (%)'] = safe_margin(customer['Profit'], customer['Revenue'])
    cvi_column = 'Relative Profitability Index (CVI)'
    max_positive_customer_profit = customer.loc[customer['Profit'] > 0, 'Profit'].max()
    if pd.notna(max_positive_customer_profit) and max_positive_customer_profit > 0:
        customer[cvi_column] = (customer['Profit'].clip(lower=0) / max_positive_customer_profit * 100).round(2)
        avg_cvi = customer[cvi_column].mean()
    else:
        customer[cvi_column] = 0.0
        avg_cvi = 0.0
    customer['Profit Status'] = customer['Profit'].map(lambda x: 'Profitable' if x > 0 else 'Loss-making' if x < 0 else 'Zero profit')
    cv1, cv2, cv3 = st.columns(3)
    cv1.metric('Average Relative Profitability Index', f'{avg_cvi:.2f}/100')
    cv2.metric('Highest Relative Profitability Index', f'{customer[cvi_column].max():.2f}/100' if len(customer) else 'N/A')
    cv3.metric('Loss-making Customers', f'{int((customer["Profit"] < 0).sum()):,}')
    st.caption('CVI = customer aggregate reported profit ÷ highest positive customer profit in the current selection × 100; negative and zero-profit customers score 0. It is a relative profitability index, not Customer Lifetime Value (CLV), a forecast, or a measure of future value.')
    a, b = st.columns(2)
    with a:
        render_interactive_chart(px.bar(customer.nlargest(10, 'Profit').sort_values('Profit'), x='Profit', y='Customer_Key', orientation='h', title='Top 10 Customers by Profit (Anonymized Key)'), use_container_width=True, key='plotly_chart_5')
    with b:
        render_interactive_chart(px.bar(customer.nsmallest(10, 'Profit').sort_values('Profit'), x='Profit', y='Customer_Key', orientation='h', title='Bottom 10 Customers by Profit (Anonymized Key)'), use_container_width=True, key='plotly_chart_6')
    status_counts = customer['Profit Status'].value_counts().rename_axis('Status').reset_index(name='Customers')
    render_interactive_chart(px.bar(status_counts, x='Status', y='Customers', title='Customer Profitability Groups'), use_container_width=True, key='plotly_chart_7')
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
        render_interactive_chart(px.bar(product.nlargest(10, 'Revenue').sort_values('Revenue'), x='Revenue', y='Product Name', orientation='h', title='Top 10 Products by Revenue'), use_container_width=True, key='plotly_chart_8')
    with b:
        render_interactive_chart(px.bar(product.nsmallest(10, 'Profit').sort_values('Profit'), x='Profit', y='Product Name', orientation='h', title='10 Lowest-Profit Products'), use_container_width=True, key='plotly_chart_9')
    render_interactive_chart(px.bar(category.sort_values('Profit'), x='Profit', y='Category Name', orientation='h', color='Profit Margin (%)', title='Category Profit and Margin'), use_container_width=True, key='plotly_chart_10')
    st.subheader('Detailed Product Table')
    st.dataframe(product.sort_values('Profit', ascending=False), use_container_width=True)
    st.subheader('Detailed Category Table')
    st.dataframe(category.sort_values('Profit', ascending=False), use_container_width=True)
with tabs[3]:
    st.subheader('Discount Impact Diagnostics')
    st.markdown('<div class="apl-section-banner">04 · DISCOUNT BANDS &amp; OBSERVED MARGIN DIFFERENCES</div>', unsafe_allow_html=True)
    discount = filtered.copy()
    bins = [-0.001, 0, 5, 10, 15, 20, 100.001]
    labels = ['No Discount', '0–5%', '5–10%', '10–15%', '15–20%', '20–100%']
    discount['Discount Band'] = pd.cut(discount['Discount (%)'], bins=bins, labels=labels)
    summary = discount.groupby('Discount Band', observed=False).agg(Records=('Sales', 'size'), Revenue=('Order Item Total', 'sum'), Gross_Sales=('Sales', 'sum'), Profit=('Order Profit Per Order', 'sum')).reset_index()
    summary['Profit Margin (%)'] = safe_margin(summary['Profit'], summary['Revenue'])
    no_discount = discount[discount['Discount (%)'].fillna(0) == 0]
    with_discount = discount[discount['Discount (%)'].fillna(0) > 0]
    no_discount_revenue = no_discount['Order Item Total'].sum()
    discounted_revenue = with_discount['Order Item Total'].sum()
    no_discount_margin = safe_margin(no_discount['Order Profit Per Order'].sum(), no_discount_revenue)
    discounted_margin = safe_margin(with_discount['Order Profit Per Order'].sum(), discounted_revenue)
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
    render_interactive_chart(px.bar(summary, x='Discount Band', y='Profit Margin (%)', title='Profit Margin by Discount Band', text_auto='.2f'), use_container_width=True, key='plotly_chart_11')
    st.dataframe(summary, use_container_width=True)
    st.warning('Discount-band results show observed association only. They do not prove that discounts caused a change in profit. A what-if profit simulation is not included because a validated profit recalculation formula is not established in this project.')
with tabs[4]:
    st.subheader('Market, Region & Country Intelligence')
    st.markdown('<div class="apl-section-banner">05 · GEOGRAPHIC REVENUE, PROFIT &amp; MARGIN</div>', unsafe_allow_html=True)
    st.caption('Explore geographic performance through revenue scale, profit contribution and weighted profitability. All figures respond to the sidebar filters.')

    # Keep geographic charts aligned with the dashboard-wide dark palette.
    def geo_chart_style(fig, height=390):
        fig.update_layout(
            height=height,
            margin=dict(l=12, r=18, t=62, b=18),
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font=dict(family='Inter, sans-serif', color='#DDEBE6', size=12),
            title=dict(x=0.02, xanchor='left', font=dict(size=16, color='#F5F5E9')),
            legend=dict(orientation='h', yanchor='bottom', y=1.02, x=1, xanchor='right'),
            xaxis=dict(showgrid=True, gridcolor='rgba(143,190,173,.12)', zerolinecolor='rgba(143,190,173,.22)', title=None),
            yaxis=dict(showgrid=False, title=None),
            hoverlabel=dict(bgcolor='#10231E', font=dict(color='#F5F5E9', family='Inter'))
        )
        return fig

    def show_geo_level(column, label, chart_key, top_n):
        section = grouped_metrics(filtered, column)
        section = section.sort_values('Revenue', ascending=False).reset_index(drop=True)
        total_revenue = section['Revenue'].sum()
        total_profit = section['Profit'].sum()
        weighted_margin = safe_margin(total_profit, total_revenue)
        leader = section.loc[section['Revenue'].idxmax(), column] if len(section) else 'N/A'
        profit_leader = section.loc[section['Profit'].idxmax(), column] if len(section) else 'N/A'

        st.markdown(f'<div class="geo-heading"><span>{label.upper()} PERFORMANCE</span><small>{len(section):,} geographic entities</small></div>', unsafe_allow_html=True)
        m1, m2, m3, m4 = st.columns(4)
        m1.metric(f'{label} Revenue', f'{total_revenue:,.0f}')
        m2.metric(f'{label} Profit', f'{total_profit:,.0f}')
        m3.metric(
            'Weighted Profit Margin',
            f'{weighted_margin:.2f}%' if weighted_margin is not None else 'N/A',
        )
        m4.metric('Revenue Leader', str(leader)[:22])
        rev_top = section.nlargest(top_n, 'Revenue').sort_values('Revenue', ascending=True)
        profit_top = section.nlargest(top_n, 'Profit').sort_values('Profit', ascending=True)
        margin_pool = section[section['Revenue'] > 0].nlargest(top_n, 'Revenue').nlargest(min(top_n, len(section)), 'Profit Margin (%)').sort_values('Profit Margin (%)', ascending=True)

        c1, c2 = st.columns(2, gap='large')
        with c1:
            fig_rev = px.bar(
                rev_top, x='Revenue', y=column, orientation='h',
                title=f'Top {min(top_n, len(section))} by Revenue',
                text='Revenue', color_discrete_sequence=['#39B98D',
                ], hover_data={'Profit':':,.0f', 'Profit Margin (%)':':.2f', 'Records':':,'}
            )
            fig_rev.update_traces(texttemplate='%{x:,.3s}', textposition='outside', cliponaxis=False, marker_line_width=0)
            geo_chart_style(fig_rev, max(330, 30 * len(rev_top) + 100))
            render_interactive_chart(fig_rev, use_container_width=True, key=f'geo_revenue_{chart_key}')
        with c2:
            fig_profit = px.bar(
                profit_top, x='Profit', y=column, orientation='h',
                title=f'Top {min(top_n, len(section))} by Profit',
                text='Profit', color='Profit',
                color_continuous_scale=['#FF6B8A', '#FFD166', '#39E6B2'],
                hover_data={'Revenue':':,.0f', 'Profit Margin (%)':':.2f', 'Records':':,'}
            )
            fig_profit.update_traces(texttemplate='%{x:,.3s}', textposition='outside', cliponaxis=False, marker_line_width=0)
            geo_chart_style(fig_profit, max(330, 30 * len(profit_top) + 100))
            render_interactive_chart(fig_profit, use_container_width=True, key=f'geo_profit_{chart_key}')

        fig_margin = px.bar(
            margin_pool, x='Profit Margin (%)', y=column, orientation='h',
            title=f'Profit Margin — Selected Revenue Leaders',
            text='Profit Margin (%)', color_discrete_sequence=['#39B98D'],
            hover_data={'Revenue':':,.0f', 'Profit':':,.0f', 'Records':':,'}
        )
        fig_margin.update_traces(texttemplate='%{x:.2f}%', textposition='outside', cliponaxis=False, marker_line_width=0)
        geo_chart_style(fig_margin, max(300, 27 * len(margin_pool) + 100))
        render_interactive_chart(fig_margin, use_container_width=True, key=f'geo_margin_{chart_key}')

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
                data=csv_download_bytes(display),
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
        render_interactive_chart(px.bar(delivery, x='Delivery Status', y='Records', color='Delivery Status', title='Records by Delivery Status'), use_container_width=True, key='plotly_chart_14')
    with b:
        render_interactive_chart(px.bar(shipping, x='Shipping Mode', y='Profit', color='Shipping Mode', title='Profit by Shipping Mode'), use_container_width=True, key='plotly_chart_15')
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
    render_interactive_chart(px.bar(delivery_mode, x='Shipping Mode', y='Late Delivery (%)', title='Late Delivery Rate by Shipping Mode (Canceled Excluded)', text_auto='.2f'), use_container_width=True, key='plotly_chart_16')
    render_interactive_chart(px.bar(duration.melt(id_vars='Shipping Mode', value_vars=['Actual_Days', 'Scheduled_Days'], var_name='Duration Type', value_name='Average Days'), x='Shipping Mode', y='Average Days', color='Duration Type', barmode='group', title='Average Actual vs Scheduled Shipping Days'), use_container_width=True, key='plotly_chart_17')
    st.caption('No separate shipping-cost field is available in the source. This section analyzes delivery status and shipping duration, not shipping cost.')
with tabs[6]:
    st.subheader('Business Insights and Management Review')
    st.markdown('<div class="apl-section-banner">07 · MANAGEMENT FINDINGS &amp; ACTION AREAS</div>', unsafe_allow_html=True)
    management_customer = df.groupby('Customer_Key')['Order Profit Per Order'].sum()
    management_product = df.groupby('Product Name')['Order Profit Per Order'].sum()
    management_market = grouped_metrics(df, 'Market').sort_values('Profit', ascending=False)
    management_discount = df.copy()
    management_discount['Discount Band'] = pd.cut(
        management_discount['Discount (%)'],
        bins=[-0.001, 0, 5, 10, 15, 20, 100.001],
        labels=['No Discount', '0–5%', '5–10%', '10–15%', '15–20%', '20–100%'],
    )
    disc_margin = management_discount.groupby(
        'Discount Band', observed=False
    ).agg(Revenue=('Order Item Total', 'sum'), Gross_Sales=('Sales', 'sum'), Profit=('Order Profit Per Order', 'sum'))
    disc_margin['Margin (%)'] = safe_margin(disc_margin['Profit'], disc_margin['Revenue'])
    loss_customers = int((management_customer < 0).sum())
    loss_products = int((management_product < 0).sum())
    management_revenue = df['Order Item Total'].sum()
    management_gross_sales = df['Sales'].sum()
    management_profit = df['Order Profit Per Order'].sum()
    management_margin = safe_margin(management_profit, management_revenue)
    management_margin_display = (
        f'{management_margin:.2f}%'
        if management_margin is not None else 'N/A'
    )
    highest_profit_market = (
        management_market.iloc[0]['Market']
        if not management_market.empty else 'N/A'
    )
    st.caption('Management insights use the complete loaded dataset and are independent of sidebar filters.')
    st.markdown(
        f"""
        - Net revenue (full dataset): **{management_revenue:,.2f}**
        - Gross sales (full dataset): **{management_gross_sales:,.2f}**
        - Item-line reported profit: **{management_profit:,.2f}**
        - Net profit margin: **{management_margin_display}**
        - Customers with negative aggregate profit: **{loss_customers:,}**
        - Products with negative aggregate profit: **{loss_products:,}**
        - Highest-profit market in the complete dataset: **{highest_profit_market}**
        - Discount-band margins are observational patterns, not causal effects.
        """
    )
    st.info(
        'Reported profit is summed across the complete dataset. Order Customer Id is '
        'anonymized into Customer_Key and identifies a customer, not an order; it repeats '
        'across records and cannot be used for order-level deduplication.'
    )
    st.subheader('Discount Margin Reference')
    st.dataframe(disc_margin.reset_index(), use_container_width=True)
    st.subheader('Management Action Areas')
    st.markdown('\n        1. Review customer accounts with sustained negative aggregate profit.\n        2. Review products with negative aggregate profit before assortment decisions.\n        3. Compare market and regional profitability, not revenue alone.\n        4. Review discount bands alongside margin and commercial context.\n        5. Monitor actual versus scheduled shipping duration and delivery status.\n        ')
    st.caption('These diagnostic recommendations are based on the complete dataset and are independent of sidebar filters. No causal claims or shipping-cost conclusions are made.')
with tabs[7]:
    st.subheader('Source Data Quality')
    st.markdown('<div class="apl-section-banner">08 · DATA QUALITY, VALIDATION &amp; LIVE AUDIT</div>', unsafe_allow_html=True)
    q1, q2, q3, q4 = st.columns(4)
    q1.metric('Dashboard Rows', f'{len(df):,}')
    q2.metric('Privacy-safe Columns', f'{source_column_count:,}')
    q3.metric('Missing Cells in Dashboard File', f'{missing_count:,}')
    q4.metric('Exact Duplicate Rows', f'{duplicate_count:,}')

    st.subheader('Live Checks on the Complete Dashboard Dataset')
    st.caption(
        'These validation counts are calculated from the loaded privacy-safe dataset on every run '
        'and are independent of sidebar filters. They flag issues for review and do not alter source values.'
    )
    financial_summary = pd.DataFrame([
        ['Gross Sales', float(pd.to_numeric(df['Sales'], errors='coerce').sum()), 'Sum of Sales (before discounts)'],
        ['Net Revenue', float(pd.to_numeric(df['Order Item Total'], errors='coerce').sum()), 'Sum of Order Item Total (after discounts)'],
        ['Item-line Profit', float(pd.to_numeric(df['Order Profit Per Order'], errors='coerce').sum()), 'Sum of reported source item-line profit'],
        ['Net Profit Margin (%)', safe_margin(pd.to_numeric(df['Order Profit Per Order'], errors='coerce').sum(), pd.to_numeric(df['Order Item Total'], errors='coerce').sum()), 'Item-line profit ÷ Net Revenue × 100'],
        ['Recorded Discounts', float(pd.to_numeric(df['Order Item Discount'], errors='coerce').sum()), 'Sum of Order Item Discount'],
    ], columns=['Financial Metric', 'Value', 'Calculation Basis'])
    st.subheader('Financial KPI Reconciliation — Complete Dataset')
    st.dataframe(financial_summary, use_container_width=True, hide_index=True)
    st.caption('Gross Sales, Net Revenue and item-line profit are separate measures. No order-level deduplication is performed because the dataset has no Order Id.')

    quality_report = build_data_quality_report(df)
    st.dataframe(quality_report, use_container_width=True, hide_index=True)
    st.info(
        'Order Customer Id is used as the source for the anonymized Customer_Key when available '
        '(Customer Id is the fallback). This customer-level identifier repeats across records, '
        'so it cannot verify order-level profit duplication.'
    )
    st.subheader('Live Dataset Profile')
    st.caption('Profile values are calculated from the complete loaded dataset, not the current filters.')
    dataset_profile = build_dataset_profile(df, source_column_count)
    st.dataframe(dataset_profile, use_container_width=True, hide_index=True)

    st.subheader('Current Dashboard File: Missing Values')
    missing_by_col = df.isna().sum()
    missing_by_col = missing_by_col[missing_by_col > 0].rename('Missing Values').reset_index(name='Missing Values')
    missing_by_col = missing_by_col.rename(columns={'index': 'Column'})
    if missing_by_col.empty:
        st.success('No missing values found in the current privacy-safe dashboard file.')
    else:
        st.dataframe(missing_by_col, use_container_width=True, hide_index=True)

    st.subheader('Privacy-safe Filtered Data Explorer')
    safe_view = privacy_safe_view(filtered, PRIVATE_COLUMNS)
    st.write(f'Filtered rows available: {len(safe_view):,}')
    st.dataframe(safe_view.head(1000), use_container_width=True)
    st.download_button('Download privacy-safe filtered CSV', data=csv_download_bytes(safe_view), file_name='APL_Logistics_Filtered_Privacy_Safe.csv', mime='text/csv')
    st.caption('Explorer preview is limited to 1,000 rows for performance. The download contains all filtered rows, excluding direct customer identifiers and location details.')
st.divider()
st.markdown('''
<div style="text-align:center;padding:15px 0 4px;color:#718198;font-size:11px;">
  <b style="color:#294966;">APL LOGISTICS · SUPPLY CHAIN INTELLIGENCE</b><br>
  Decision Support &amp; Profitability Analytics
</div>
''', unsafe_allow_html=True)

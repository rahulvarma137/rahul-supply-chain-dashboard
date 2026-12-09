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
        st.plotly_chart(px.bar(melted, x='Customer Segment', y='Amount', color='Metric', barmode='group', title='Revenue vs Profit by Customer Segment'), use_container_width=True, key='plotly_chart_1')
    with b:
        profit_status = pd.DataFrame({'Profit Status': ['Positive Profit', 'Negative Profit', 'Zero Profit'], 'Records': [int((filtered['Order Profit Per Order'] > 0).sum()), int((filtered['Order Profit Per Order'] < 0).sum()), int((filtered['Order Profit Per Order'] == 0).sum())]})
        st.plotly_chart(px.pie(profit_status, names='Profit Status', values='Records', title='Record-level Profit Distribution'), use_container_width=True, key='plotly_chart_2')
    c, d = st.columns(2)
    with c:
        market_data = grouped_metrics(filtered, 'Market')
        st.plotly_chart(px.bar(market_data, x='Market', y='Revenue', color='Market', title='Revenue by Market'), use_container_width=True, key='plotly_chart_3')
    with d:
        delivery_data = grouped_metrics(filtered, 'Delivery Status')
        st.plotly_chart(px.bar(delivery_data, x='Delivery Status', y='Records', color='Delivery Status', title='Records by Delivery Status'), use_container_width=True, key='plotly_chart_4')
    st.info(f'Total quantity in current selection: {quantity:,.0f}. Revenue and profit are aggregated from the supplied source fields.')
with tabs[1]:
    st.subheader('Customer Profitability Intelligence')
    customer = filtered.groupby('Customer_Key', as_index=False).agg(Revenue=('Sales', 'sum'), Profit=('Order Profit Per Order', 'sum'), Records=('Sales', 'size'), Quantity=('Order Item Quantity', 'sum'))
    customer['Profit Margin (%)'] = (customer['Profit'] / customer['Revenue'].replace(0, pd.NA) * 100).fillna(0)
    customer['Profit Status'] = customer['Profit'].map(lambda x: 'Profitable' if x > 0 else 'Loss-making' if x < 0 else 'Zero profit')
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
    product = grouped_metrics(filtered, 'Product Name')
    category = grouped_metrics(filtered, 'Category Name')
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
    discount = filtered.copy()
    bins = [-0.001, 0, 5, 10, 15, 20, 25.001]
    labels = ['No Discount', '0–5%', '5–10%', '10–15%', '15–20%', '20–25%']
    discount['Discount Band'] = pd.cut(discount['Discount (%)'], bins=bins, labels=labels)
    summary = discount.groupby('Discount Band', observed=False).agg(Records=('Sales', 'size'), Revenue=('Sales', 'sum'), Profit=('Order Profit Per Order', 'sum')).reset_index()
    summary['Profit Margin (%)'] = (summary['Profit'] / summary['Revenue'].replace(0, pd.NA) * 100).fillna(0)
    st.plotly_chart(px.bar(summary, x='Discount Band', y='Profit Margin (%)', title='Profit Margin by Discount Band', text_auto='.2f'), use_container_width=True, key='plotly_chart_11')
    st.dataframe(summary, use_container_width=True)
    st.warning('Discount-band results show observed association only. They do not prove that discounts caused a change in profit. A what-if profit simulation is not included because a validated profit recalculation formula is not established in this project.')
with tabs[4]:
    st.subheader('Market, Region and Country Performance')
    for col_name, title in [('Market', 'Market'), ('Order Region', 'Region'), ('Order Country', 'Country')]:
        section = grouped_metrics(filtered, col_name)
        st.markdown(f'**{title}-wise Revenue and Profit**')
        left, right = st.columns(2)
        with left:
            st.plotly_chart(px.bar(section.nlargest(12, 'Revenue').sort_values('Revenue'), x='Revenue', y=col_name, orientation='h', title=f'Top {min(12, len(section))} {title}s by Revenue'), use_container_width=True, key=f'plotly_chart_12_{col_name}')
        with right:
            st.plotly_chart(px.bar(section.nlargest(12, 'Profit').sort_values('Profit'), x='Profit', y=col_name, orientation='h', title=f'Top {min(12, len(section))} {title}s by Profit'), use_container_width=True, key=f'plotly_chart_13_{col_name}')
        st.dataframe(section.sort_values('Profit', ascending=False), use_container_width=True)
with tabs[5]:
    st.subheader('Delivery and Shipping Performance')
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
st.caption('APL Logistics Supply Chain Intelligence | Python • Pandas • Streamlit • Plotly')

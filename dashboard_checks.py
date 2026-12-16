import random

import pandas as pd


DELIVERY_STATUSES = {
    'Late delivery',
    'Advance shipping',
    'Shipping on time',
    'Shipping canceled',
}


def safe_margin(profit, revenue):
    if isinstance(revenue, pd.Series):
        return profit.div(revenue.where(revenue > 0)).mul(100)
    if pd.isna(profit) or pd.isna(revenue) or revenue <= 0:
        return None
    return profit / revenue * 100


def _numeric_column(frame, name):
    if name not in frame.columns:
        return None
    return pd.to_numeric(frame[name], errors='coerce')


def _mismatch_count(frame, left_name, right_name, tolerance=0.01):
    left = _numeric_column(frame, left_name)
    right = _numeric_column(frame, right_name)
    if left is None or right is None:
        return None
    comparable = left.notna() & right.notna()
    return int(left[comparable].sub(right[comparable]).abs().gt(tolerance).sum())


def build_dataset_profile(frame, source_column_count=None):
    profile = [
        ('Records', len(frame)),
        (
            'Source file columns',
            source_column_count if source_column_count is not None else len(frame.columns),
        ),
        ('Analysis columns', len(frame.columns)),
        ('Missing cells', int(frame.isna().sum().sum())),
        ('Exact duplicate rows', int(frame.duplicated().sum())),
        ('Numeric columns', len(frame.select_dtypes(include='number').columns)),
        (
            'Text and categorical columns',
            len(frame.select_dtypes(include=['object', 'string', 'category']).columns),
        ),
    ]
    for column, label in (
        ('Customer_Key', 'Anonymized customers'),
        ('Product Name', 'Products'),
        ('Category Name', 'Categories'),
        ('Market', 'Markets'),
        ('Order Region', 'Regions'),
    ):
        profile.append(
            (label, int(frame[column].nunique()) if column in frame.columns else None)
        )
    return pd.DataFrame(profile, columns=['Metric', 'Value'])


def privacy_safe_view(frame, private_columns):
    return frame.drop(
        columns=[column for column in private_columns if column in frame.columns],
        errors='ignore',
    )


def csv_download_bytes(frame):
    return frame.to_csv(index=False).encode('utf-8-sig')


def anonymized_customer_keys(frame):
    if 'Customer_Key' in frame.columns:
        return frame['Customer_Key']
    source_column = next(
        (
            column
            for column in ('Order Customer Id', 'Customer Id')
            if column in frame.columns
        ),
        None,
    )
    if source_column is None:
        raise ValueError(
            'Dataset must contain Customer_Key, Order Customer Id, or Customer Id.'
        )
    codes, unique_values = pd.factorize(frame[source_column], sort=True)
    if (codes < 0).any():
        raise ValueError(f'{source_column} contains missing customer identifiers.')
    surrogate_ids = list(range(1, len(unique_values) + 1))
    random.SystemRandom().shuffle(surrogate_ids)
    return pd.Series(
        [surrogate_ids[code] for code in codes],
        index=frame.index,
        dtype='int64',
    )


def build_data_quality_report(frame):
    rows = []

    def add(
        check,
        count,
        details,
        unavailable='Required source columns are missing.',
        pass_status='PASS',
    ):
        if count is None:
            rows.append((check, None, 'N/A', unavailable))
        else:
            rows.append((check, count, pass_status if count == 0 else 'REVIEW', details))

    discount = _numeric_column(frame, 'Order Item Discount Rate')
    if discount is None:
        add('Discount rate outside 0-1', None, '')
        add('Missing discount rates', None, '')
    else:
        add(
            'Discount rate outside 0-1',
            int((discount.notna() & ~discount.between(0, 1)).sum()),
            'Rates are expected to be fractions between 0 and 1.',
        )
        add(
            'Missing or nonnumeric discount rates',
            int(discount.isna().sum()),
            'Missing and nonnumeric values are excluded from filtered analysis.',
        )

    sales = _numeric_column(frame, 'Sales')
    if sales is None:
        add('Missing or nonnumeric gross sales', None, '')
        add('Zero gross sales records', None, '')
        add('Negative gross sales records', None, '')
    else:
        add('Missing or nonnumeric gross sales', int(sales.isna().sum()), 'Based on Sales (gross, before discounts).')
        add('Zero gross sales records', int(sales.eq(0).sum()), 'Gross-sales-basis ratios are undefined when total gross sales is not positive.')
        add('Negative gross sales records', int(sales.lt(0).sum()), 'Review negative Sales values before interpreting gross-sales-basis ratios.')

    net_revenue = _numeric_column(frame, 'Order Item Total')
    if net_revenue is None:
        add('Missing or nonnumeric net revenue', None, '')
        add('Zero net revenue records', None, '')
        add('Negative net revenue records', None, '')
    else:
        add('Missing or nonnumeric net revenue', int(net_revenue.isna().sum()), 'Based on Order Item Total (after discounts).')
        add('Zero net revenue records', int(net_revenue.eq(0).sum()), 'Net margins are undefined when total net revenue is not positive.')
        add('Negative net revenue records', int(net_revenue.lt(0).sum()), 'Review negative Order Item Total values before interpreting net margins.')

    reported_profit = _numeric_column(frame, 'Order Profit Per Order')
    if reported_profit is None:
        add('Missing or nonnumeric reported profit', None, '')
    else:
        add(
            'Missing or nonnumeric reported profit',
            int(reported_profit.isna().sum()),
            'Based on Order Profit Per Order.',
        )

    quantity = _numeric_column(frame, 'Order Item Quantity')
    if quantity is None:
        add('Missing or nonnumeric order quantity', None, '')
        add('Nonpositive order quantity', None, '')
    else:
        add(
            'Missing or nonnumeric order quantity',
            int(quantity.isna().sum()),
            'Based on Order Item Quantity.',
        )
        add(
            'Nonpositive order quantity',
            int((quantity.notna() & quantity.le(0)).sum()),
            'Order item quantities should be greater than zero.',
        )

    durations = {}
    for column, label in (
        ('Days for shipping (real)', 'actual'),
        ('Days for shipment (scheduled)', 'scheduled'),
    ):
        values = _numeric_column(frame, column)
        durations[column] = values
        if values is None:
            add(f'Missing or nonnumeric {label} shipping days', None, '')
            add(f'Negative {label} shipping days', None, '')
        else:
            add(
                f'Missing or nonnumeric {label} shipping days',
                int(values.isna().sum()),
                f'Based on {column}.',
            )
            add(
                f'Negative {label} shipping days',
                int(values.lt(0).sum()),
                'Shipping durations should not be negative.',
            )

    status = frame['Delivery Status'].astype('string') if 'Delivery Status' in frame.columns else None
    if status is None:
        add('Missing or unknown delivery statuses', None, '')
    else:
        add(
            'Missing or unknown delivery statuses',
            int((status.isna() | ~status.isin(DELIVERY_STATUSES)).sum()),
            'Expected statuses are Late delivery, Advance shipping, Shipping on time, or Shipping canceled.',
        )

    actual = durations['Days for shipping (real)']
    scheduled = durations['Days for shipment (scheduled)']
    if status is None or actual is None or scheduled is None:
        add('Delivery status inconsistent with shipping duration', None, '')
    else:
        comparable = actual.notna() & scheduled.notna()
        inconsistent = (
            (status.eq('Late delivery') & actual.le(scheduled))
            | (status.eq('Advance shipping') & actual.ge(scheduled))
            | (status.eq('Shipping on time') & actual.ne(scheduled))
        ).fillna(False)
        add(
            'Delivery status inconsistent with shipping duration',
            int((comparable & inconsistent).sum()),
            'Canceled shipments and rows with missing durations are not compared.',
        )

    risk = _numeric_column(frame, 'Late_delivery_risk')
    if risk is None:
        add('Missing or invalid late-delivery risk', None, '')
    else:
        add(
            'Missing or invalid late-delivery risk',
            int(risk.isna().sum() + (risk.notna() & ~risk.isin([0, 1])).sum()),
            'Risk values must be numeric 0 or 1.',
        )

    if status is None or risk is None:
        add('Late-delivery risk inconsistent with status', None, '')
    else:
        comparable = risk.notna() & risk.isin([0, 1]) & status.notna()
        expected_risk = status.eq('Late delivery').fillna(False).astype(int)
        mismatched_status = risk.ne(expected_risk)
        add(
            'Late-delivery risk inconsistent with status',
            int((comparable & mismatched_status).sum()),
            'Risk is compared with whether Delivery Status is Late delivery.',
        )

    for left, right, check in (
        ('Benefit per order', 'Order Profit Per Order', 'Reported profit source columns differ'),
        ('Sales per customer', 'Order Item Total', 'Sales source columns differ'),
        ('Order Item Product Price', 'Product Price', 'Product price source columns differ'),
    ):
        add(
            check,
            _mismatch_count(frame, left, right),
            f'Compared {left} with {right} within 0.01.',
        )

    product_price = _numeric_column(frame, 'Order Item Product Price')
    quantity_for_formula = _numeric_column(frame, 'Order Item Quantity')
    if sales is None or product_price is None or quantity_for_formula is None:
        add('Gross sales formula mismatches', None, '')
    else:
        expected_gross_sales = product_price * quantity_for_formula
        comparable = sales.notna() & expected_gross_sales.notna()
        add(
            'Gross sales formula mismatches',
            int(sales[comparable].sub(expected_gross_sales[comparable]).abs().gt(0.011).sum()),
            'Checks Sales = Order Item Product Price × Order Item Quantity (0.011 rounding tolerance).',
        )

    discount_amount = _numeric_column(frame, 'Order Item Discount')
    if sales is None or net_revenue is None or discount_amount is None:
        add('Net revenue formula mismatches', None, '')
    else:
        expected_net_revenue = sales - discount_amount
        comparable = net_revenue.notna() & expected_net_revenue.notna()
        add(
            'Net revenue formula mismatches',
            int(net_revenue[comparable].sub(expected_net_revenue[comparable]).abs().gt(0.011).sum()),
            'Checks Order Item Total = Sales − Order Item Discount (0.011 rounding tolerance).',
        )

    ratio = _numeric_column(frame, 'Order Item Profit Ratio')
    if net_revenue is None or ratio is None or reported_profit is None:
        add('Profit ratio mismatches beyond 0.006 tolerance', None, '')
    else:
        comparable = net_revenue.notna() & net_revenue.ne(0) & ratio.notna() & reported_profit.notna()
        implied_ratio = reported_profit[comparable].div(net_revenue[comparable])
        ratio_difference = implied_ratio.sub(ratio[comparable]).abs()
        add(
            'Profit ratio mismatches beyond 0.006 tolerance',
            int(ratio_difference.gt(0.006).sum()),
            f'Compares Order Profit Per Order ÷ Order Item Total with Order Item Profit Ratio; {int(comparable.sum()):,} rows compared.',
        )

    return pd.DataFrame(rows, columns=['Check', 'Records', 'Result', 'Details'])

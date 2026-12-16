import unittest
from io import BytesIO

import pandas as pd

from dashboard_checks import (
    build_data_quality_report,
    build_dataset_profile,
    csv_download_bytes,
    anonymized_customer_keys,
    privacy_safe_view,
    safe_margin,
)


class DashboardChecksTests(unittest.TestCase):
    def test_safe_margin_requires_positive_revenue(self):
        self.assertEqual(safe_margin(20, 40), 50)
        self.assertIsNone(safe_margin(20, 0))
        self.assertIsNone(safe_margin(20, -40))

        margins = safe_margin(
            pd.Series([20, 5]),
            pd.Series([40, 0]),
        )
        self.assertEqual(margins.iloc[0], 50)
        self.assertTrue(pd.isna(margins.iloc[1]))

    def test_quality_report_flags_invalid_values_and_reconciles_source_fields(self):
        frame = pd.DataFrame({
            'Sales': [100, 0, -5, 20],
            'Order Profit Per Order': [20, 10, 3, 4],
            'Order Item Quantity': [1, 0, 2, 1],
            'Order Item Discount Rate': [0.1, 1.2, None, 0.05],
            'Days for shipping (real)': [5, 3, None, 2],
            'Days for shipment (scheduled)': [4, 4, 3, 4],
            'Delivery Status': ['Late delivery', 'Advance shipping', None, 'Late delivery'],
            'Late_delivery_risk': [1, 0, 0, 1],
            'Benefit per order': [20, 8, 3, 4],
            'Sales per customer': [100, 20, 4, 20],
            'Order Item Total': [100, 20, 3, 20],
            'Order Item Product Price': [10, 10, 10, 10],
            'Product Price': [10, 10, 10, 10],
            'Order Item Profit Ratio': [0.2, 0.5, 0.5, 0.2],
        })

        report = build_data_quality_report(frame).set_index('Check')

        self.assertEqual(report.loc['Discount rate outside 0-1', 'Records'], 1)
        self.assertEqual(report.loc['Missing or nonnumeric discount rates', 'Records'], 1)
        self.assertEqual(report.loc['Zero gross sales records', 'Records'], 1)
        self.assertEqual(report.loc['Negative gross sales records', 'Records'], 1)
        self.assertEqual(report.loc['Missing or nonnumeric reported profit', 'Records'], 0)
        self.assertEqual(report.loc['Missing or nonnumeric order quantity', 'Records'], 0)
        self.assertEqual(report.loc['Nonpositive order quantity', 'Records'], 1)
        self.assertEqual(report.loc['Missing or nonnumeric actual shipping days', 'Records'], 1)
        self.assertEqual(report.loc['Missing or unknown delivery statuses', 'Records'], 1)
        self.assertEqual(report.loc['Delivery status inconsistent with shipping duration', 'Records'], 1)
        self.assertEqual(report.loc['Missing or invalid late-delivery risk', 'Records'], 0)
        self.assertEqual(report.loc['Late-delivery risk inconsistent with status', 'Records'], 0)
        self.assertEqual(report.loc['Reported profit source columns differ', 'Records'], 1)
        self.assertEqual(report.loc['Sales source columns differ', 'Records'], 1)
        self.assertEqual(report.loc['Product price source columns differ', 'Records'], 0)
        self.assertEqual(report.loc['Profit ratio mismatches beyond 0.006 tolerance', 'Records'], 1)
        self.assertEqual(report.loc['Profit ratio mismatches beyond 0.006 tolerance', 'Result'], 'REVIEW')

    def test_quality_report_counts_missing_and_invalid_profit_quantity_and_risk(self):
        frame = pd.DataFrame({
            'Order Profit Per Order': [None, 'not-a-number'],
            'Order Item Quantity': [None, 0],
            'Late_delivery_risk': [None, 2],
            'Delivery Status': ['Late delivery', 'Shipping on time'],
        })

        report = build_data_quality_report(frame).set_index('Check')

        self.assertEqual(report.loc['Missing or nonnumeric reported profit', 'Records'], 2)
        self.assertEqual(report.loc['Missing or nonnumeric order quantity', 'Records'], 1)
        self.assertEqual(report.loc['Nonpositive order quantity', 'Records'], 1)
        self.assertEqual(report.loc['Missing or invalid late-delivery risk', 'Records'], 2)
        self.assertEqual(report.loc['Late-delivery risk inconsistent with status', 'Records'], 0)


    def test_financial_formulas_use_gross_sales_net_revenue_and_item_line_profit(self):
        frame = pd.DataFrame({
            'Sales': [20.0, 10.0, 15.0],
            'Order Item Total': [18.0, 9.0, 15.0],
            'Order Item Discount': [2.0, 1.0, 0.0],
            'Order Item Product Price': [10.0, 10.0, 10.0],
            'Order Item Quantity': [2, 1, 1],
            'Order Profit Per Order': [3.6, 4.5, -1.5],
            'Order Item Profit Ratio': [0.2, 0.5, 0.5],
        })

        report = build_data_quality_report(frame).set_index('Check')

        self.assertEqual(report.loc['Gross sales formula mismatches', 'Records'], 0)
        self.assertEqual(report.loc['Net revenue formula mismatches', 'Records'], 0)
        self.assertEqual(report.loc['Profit ratio mismatches beyond 0.006 tolerance', 'Records'], 1)
        self.assertEqual(report.loc['Profit ratio mismatches beyond 0.006 tolerance', 'Result'], 'REVIEW')

    def test_dataset_profile_and_privacy_safe_csv_are_generated_from_input(self):
        frame = pd.DataFrame({
            'Customer_Key': ['Customer_1', 'Customer_2'],
            'Product Name': ['Item A', 'Item B'],
            'Customer Id': [1001, 1002],
            'Sales': [20.0, 30.0],
        })

        profile = build_dataset_profile(frame, source_column_count=3).set_index('Metric')
        self.assertEqual(profile.loc['Records', 'Value'], 2)
        self.assertEqual(profile.loc['Source file columns', 'Value'], 3)
        self.assertEqual(profile.loc['Anonymized customers', 'Value'], 2)

        safe_frame = privacy_safe_view(frame, ['Customer Id'])
        exported = pd.read_csv(BytesIO(csv_download_bytes(safe_frame)))
        self.assertEqual(
            list(exported.columns),
            ['Customer_Key', 'Product Name', 'Sales'],
        )
        self.assertEqual(len(exported), 2)

    def test_order_customer_id_is_anonymized_as_customer_key(self):
        source = pd.DataFrame({
            'Order Customer Id': ['cust-b', 'cust-a', 'cust-b'],
            'Customer Id': ['fallback-a', 'fallback-b', 'fallback-c'],
        })

        keys = anonymized_customer_keys(source)

        self.assertEqual(keys.iloc[0], keys.iloc[2])
        self.assertNotEqual(keys.iloc[0], keys.iloc[1])


if __name__ == '__main__':
    unittest.main()

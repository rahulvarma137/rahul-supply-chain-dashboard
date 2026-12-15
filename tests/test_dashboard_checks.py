import unittest

import pandas as pd

from dashboard_checks import build_data_quality_report, safe_margin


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
            'Order Item Discount Rate': [0.1, 1.2, None, 0.05],
            'Days for shipping (real)': [5, 3, None, 2],
            'Days for shipment (scheduled)': [4, 4, 3, 4],
            'Delivery Status': ['Late delivery', 'Advance shipping', None, 'Late delivery'],
            'Late_delivery_risk': [1, 0, 0, 1],
            'Benefit per order': [20, 8, 3, 4],
            'Order Profit Per Order': [20, 10, 3, 4],
            'Sales per customer': [100, 20, 4, 20],
            'Order Item Total': [100, 20, 3, 20],
            'Order Item Product Price': [10, 10, 10, 10],
            'Product Price': [10, 10, 10, 10],
            'Order Item Profit Ratio': [0.2, 0.5, 0.5, 0.2],
        })

        report = build_data_quality_report(frame).set_index('Check')

        self.assertEqual(report.loc['Discount rate outside 0-1', 'Records'], 1)
        self.assertEqual(report.loc['Missing or nonnumeric discount rates', 'Records'], 1)
        self.assertEqual(report.loc['Zero revenue records', 'Records'], 1)
        self.assertEqual(report.loc['Negative revenue records', 'Records'], 1)
        self.assertEqual(report.loc['Missing or nonnumeric actual shipping days', 'Records'], 1)
        self.assertEqual(report.loc['Missing or unknown delivery statuses', 'Records'], 1)
        self.assertEqual(report.loc['Delivery status inconsistent with shipping duration', 'Records'], 1)
        self.assertEqual(report.loc['Late-delivery risk inconsistent with status', 'Records'], 0)
        self.assertEqual(report.loc['Reported profit source columns differ', 'Records'], 1)
        self.assertEqual(report.loc['Sales source columns differ', 'Records'], 1)
        self.assertEqual(report.loc['Product price source columns differ', 'Records'], 0)
        self.assertEqual(report.loc['Exploratory profit formula differs', 'Records'], 1)
        self.assertEqual(report.loc['Exploratory profit formula differs', 'Result'], 'REVIEW')


if __name__ == '__main__':
    unittest.main()

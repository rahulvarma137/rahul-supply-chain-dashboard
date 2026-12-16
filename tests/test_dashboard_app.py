import ast
import csv
import gzip
import unittest

import pandas as pd
from pathlib import Path

from streamlit.testing.v1 import AppTest


class DashboardAppSmokeTests(unittest.TestCase):
    def test_exact_privacy_safe_gzip_dataset_is_readable_and_anonymized(self):
        repo_root = Path(__file__).resolve().parents[1]
        dataset_path = repo_root / 'APL_Logistics_Public_Safe.csv.gz'
        self.assertTrue(dataset_path.is_file(), 'The deployed privacy-safe gzip dataset must be present.')

        with gzip.open(dataset_path, 'rt', encoding='utf-8-sig', newline='') as source:
            columns = next(csv.reader(source))

        # Validate the complete exact repository asset, not a substitute CSV.
        source_frame = pd.read_csv(dataset_path, compression='gzip', encoding='utf-8-sig', low_memory=False)
        self.assertEqual(source_frame.shape, (180519, 30))
        self.assertEqual(len(columns), 30)

        required = {
            'Sales', 'Order Item Total', 'Order Item Profit Ratio',
            'Order Item Discount', 'Order Item Product Price',
            'Order Profit Per Order', 'Order Item Quantity',
            'Product Name', 'Category Name', 'Market', 'Customer Segment',
            'Delivery Status', 'Shipping Mode', 'Order Item Discount Rate',
            'Order Region', 'Order Country', 'Order Status',
            'Days for shipping (real)', 'Days for shipment (scheduled)',
            'Customer_Key',
        }
        self.assertTrue(required.issubset(set(columns)), f'Missing required gzip columns: {sorted(required - set(columns))}')
        private_columns = {
            'Customer Fname', 'Customer Lname', 'Customer Street',
            'Customer Zipcode', 'Customer City', 'Customer State',
            'Customer Country', 'Customer Id', 'Order Customer Id', 'Latitude', 'Longitude',
        }
        self.assertTrue(private_columns.isdisjoint(set(columns)))

    def test_executive_analytics_are_nested_in_executive_tab(self):
        app_path = Path(__file__).resolve().parents[1] / 'app.py'
        tree = ast.parse(app_path.read_text(encoding='utf-8'))
        executive_tab = next(
            node
            for node in tree.body
            if isinstance(node, ast.With)
            and isinstance(node.items[0].context_expr, ast.Subscript)
            and isinstance(node.items[0].context_expr.value, ast.Name)
            and node.items[0].context_expr.value.id == 'tabs'
            and isinstance(node.items[0].context_expr.slice, ast.Constant)
            and node.items[0].context_expr.slice.value == 0
        )

        self.assertTrue(any(
            isinstance(node, ast.Call)
            and isinstance(node.func, ast.Attribute)
            and isinstance(node.func.value, ast.Name)
            and node.func.value.id == 'st'
            and node.func.attr == 'markdown'
            and any(
                isinstance(argument, ast.Constant)
                and isinstance(argument.value, str)
                and '04. Market Share by Region' in argument.value
                for argument in node.args
            )
            for node in ast.walk(executive_tab)
        ))

    def test_full_dataset_renders_all_sections_and_downloads(self):
        app_path = Path(__file__).resolve().parents[1] / 'app.py'
        app = AppTest.from_file(str(app_path), default_timeout=180).run()

        self.assertFalse([entry.message for entry in app.exception])
        # AppTest executes app.py, including its actual DATA_CANDIDATES/load_data() path.
        self.assertTrue(any(
            'Showing 180,519 of 180,519 source records' in caption.value
            for caption in app.caption
        ), 'The app must load the exact full privacy-safe gzip dataset through load_data().')
        self.assertEqual(
            [tab.label for tab in app.tabs],
            [
                'Executive Overview',
                'Customer Intelligence',
                'Product & Category',
                'Discount Analyzer',
                'Market & Geography',
                'Delivery & Shipping',
                'Business Insights',
                'Data Quality & Explorer',
            ],
        )
        subheaders = [header.value for header in app.subheader]
        self.assertIn('Live Checks on the Complete Dashboard Dataset', subheaders)
        self.assertIn('Live Dataset Profile', subheaders)
        self.assertNotIn('External 15-Step Data Quality Audit Reference', subheaders)
        downloads = app.get('download_button')
        self.assertEqual(
            [button.label for button in downloads],
            [
                'Download Market performance CSV',
                'Download Region performance CSV',
                'Download Country performance CSV',
                'Download privacy-safe filtered CSV',
            ],
        )
        self.assertTrue(all(button.proto.url for button in downloads))

        # Exercise every sidebar multi-select and the discount-range filter.
        for widget in app.multiselect:
            if widget.options:
                widget.set_value([widget.options[0]])
        discount_filter = next(
            widget for widget in app.slider
            if widget.label == 'Discount rate (%)'
        )
        discount_filter.set_value((0.0, 10.0))
        app.run()
        self.assertFalse([entry.message for entry in app.exception])


if __name__ == '__main__':
    unittest.main()

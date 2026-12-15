import ast
import unittest
from pathlib import Path

from streamlit.testing.v1 import AppTest


class DashboardAppSmokeTests(unittest.TestCase):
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


if __name__ == '__main__':
    unittest.main()

import unittest
from pathlib import Path

from streamlit.testing.v1 import AppTest


class DashboardAppSmokeTests(unittest.TestCase):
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

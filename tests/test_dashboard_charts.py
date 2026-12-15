import unittest
from types import SimpleNamespace

from dashboard_charts import chart_selection_rows


class DashboardChartsTests(unittest.TestCase):
    def test_selected_chart_points_include_series_and_summary_values(self):
        figure = SimpleNamespace(
            data=[SimpleNamespace(name='North Market')]
        )
        points = [
            {
                'curve_number': 0,
                'point_index': 2,
                'x': 'North',
                'y': 1250,
                'customdata': [18, 12.5],
            }
        ]

        rows = chart_selection_rows(figure, points)

        self.assertEqual(rows.loc[0, 'Series'], 'North Market')
        self.assertEqual(rows.loc[0, 'X'], 'North')
        self.assertEqual(rows.loc[0, 'Y'], '1250')
        self.assertEqual(rows.loc[0, 'Additional data'], '[18, 12.5]')


if __name__ == '__main__':
    unittest.main()

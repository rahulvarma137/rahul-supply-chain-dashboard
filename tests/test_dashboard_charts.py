import unittest
from types import SimpleNamespace

import plotly.graph_objects as go

from dashboard_charts import apply_chart_highlight, chart_selection_rows


class DashboardChartsTests(unittest.TestCase):
    def test_selection_highlights_and_dims_supported_chart_points(self):
        figure = go.Figure(
            data=[go.Bar(x=['A', 'B'], y=[10, 20])]
        )

        apply_chart_highlight(
            figure,
            [{'curve_number': 0, 'point_index': 1}],
        )

        self.assertEqual(list(figure.data[0].selectedpoints), [1])
        self.assertEqual(figure.data[0].unselected.marker.opacity, 0.2)
        self.assertEqual(
            figure.data[0].selected.marker.color,
            '#FFF0B3',
        )

    def test_selection_pulls_out_pie_slice_and_outlines_treemap_node(self):
        pie = go.Figure(data=[go.Pie(labels=['A', 'B'], values=[10, 20])])
        treemap = go.Figure(
            data=[go.Treemap(labels=['A', 'B'], values=[10, 20])]
        )

        apply_chart_highlight(
            pie,
            [{'curve_number': 0, 'point_index': 1}],
        )
        apply_chart_highlight(
            treemap,
            [{'curve_number': 0, 'point_index': 0}],
        )

        self.assertEqual(list(pie.data[0].pull), [0, 0.12])
        self.assertEqual(
            list(treemap.data[0].marker.line.color),
            ['#FFF0B3', '#34493D'],
        )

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

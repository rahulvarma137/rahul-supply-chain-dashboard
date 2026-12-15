import pandas as pd
import streamlit as st


def chart_selection_rows(figure, points):
    rows = []
    for point in points:
        curve_number = point.get('curve_number')
        trace = None
        if isinstance(curve_number, int) and 0 <= curve_number < len(figure.data):
            trace = figure.data[curve_number]

        row = {'Series': getattr(trace, 'name', None) or 'Selected data'}
        for key, label in (
            ('label', 'Label'),
            ('location', 'Location'),
            ('x', 'X'),
            ('y', 'Y'),
            ('z', 'Z'),
            ('value', 'Value'),
            ('text', 'Point text'),
            ('customdata', 'Additional data'),
        ):
            value = point.get(key)
            if value is not None:
                row[label] = str(value)
        rows.append(row)
    return pd.DataFrame(rows)


def render_interactive_chart(figure, use_container_width=True, key=None):
    figure.update_layout(
        transition={'duration': 520, 'easing': 'cubic-in-out'}
    )
    event = st.plotly_chart(
        figure,
        use_container_width=use_container_width,
        key=key,
        on_select='rerun',
        selection_mode=('points', 'box', 'lasso'),
        theme=None,
        config={
            'displaylogo': False,
            'responsive': True,
            'modeBarButtonsToAdd': ['select2d', 'lasso2d'],
        },
    )
    points = event.selection.get('points', [])
    if points:
        st.caption('Selected chart data')
        st.dataframe(
            chart_selection_rows(figure, points),
            use_container_width=True,
            hide_index=True,
        )
    return event

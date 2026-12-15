import pandas as pd
import streamlit as st


def apply_chart_highlight(figure, points):
    selected_by_trace = {}
    for point in points:
        curve_number = point.get('curve_number')
        point_index = point.get('point_index', point.get('point_number'))
        if (
            isinstance(curve_number, int)
            and isinstance(point_index, int)
            and 0 <= curve_number < len(figure.data)
        ):
            selected_by_trace.setdefault(curve_number, set()).add(point_index)

    for curve_number, trace in enumerate(figure.data):
        selected_indices = selected_by_trace.get(curve_number, set())
        if 'selectedpoints' in trace._valid_props:
            trace.selectedpoints = sorted(selected_indices) or None
            selected_marker = {'opacity': 1}
            if trace.type != 'choropleth':
                selected_marker['color'] = '#FFF0B3'
            if trace.type in ('scatter', 'box'):
                selected_marker['size'] = 14
            trace.selected = {'marker': selected_marker}
            trace.unselected = {'marker': {'opacity': 0.2}}
        elif trace.type == 'pie':
            values = trace.values
            if values is None:
                values = trace.labels
            trace.pull = [
                0.12 if index in selected_indices else 0
                for index in range(len(values) if values is not None else 0)
            ]
        elif trace.type == 'treemap' and selected_indices:
            labels = trace.labels
            trace.marker.line.color = [
                '#FFF0B3' if index in selected_indices else '#34493D'
                for index in range(len(labels) if labels is not None else 0)
            ]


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
    selection_key = f'{key}__highlight' if key is not None else None
    selected_points = (
        st.session_state.get(selection_key, [])
        if selection_key is not None else []
    )
    apply_chart_highlight(figure, selected_points)
    figure.update_layout(clickmode='event+select', hovermode='closest')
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
    if selection_key is not None and points != selected_points:
        st.session_state[selection_key] = points
        st.rerun()
    if points:
        st.markdown(
            '<div class="apl-selection-label">SELECTED DATA · '
            'CHART HIGHLIGHT ACTIVE</div>',
            unsafe_allow_html=True,
        )
        st.dataframe(
            chart_selection_rows(figure, points),
            use_container_width=True,
            hide_index=True,
        )
    return event

import streamlit.components.v1 as components
import os

_COMPONENT_DIR = os.path.dirname(os.path.abspath(__file__))
_component_func = components.declare_component("desk_editor", path=_COMPONENT_DIR)


def desk_editor(desks, canvas_height=500, key=None):
    """
    Custom Streamlit component for drag-and-drop desk arrangement.

    Args:
        desks: list of dicts with keys: id, x_pct, y_pct, label, color_type
               x_pct, y_pct are percentages (0-100) of the canvas
               color_type is one of: 'front_row', 'normal', 'empty'
        canvas_height: height of the canvas in pixels
        key: unique key for the component instance

    Returns:
        list of dicts with updated positions: {id, x_pct, y_pct}
        or None if no interaction has occurred yet
    """
    result = _component_func(
        desks=desks,
        canvas_height=canvas_height,
        key=key,
        default=None
    )
    return result

"""Css StyleSheets related functions"""
from typing import Tuple, Union

from qtpy.QtCore import Qt
from qtpy.QtGui import QColor

from smks_core.src.python.object_types import check_type
from supa.lib.py_tools.qt.colors.constants import LIGHT_SHIFT
from supa.lib.py_tools.qt.styles.enums import AlignType, CssProperties


def get_style(q_class: str='QWidget',
              bg_color: QColor=None,
              text_color: QColor=None,
              font=None,
              align: AlignType=None) -> str:
    """
    examples:
    QWidget {font: bold; color: dark grey; background_color: yellow}
    QLabel {qproperty-alignment: AlignRight; color: green}
    Args:
        q_class:
        bg_color:
        font:
        text_color:
        align:

    Returns:

    """
    style_string = ''
    if font:
        style_string += f'font: {font};'
    if text_color:
        style_string += f'color: {text_color.name()};'
    if align:
        style_string += f'qproperty-alignment: {align.value};'
    if bg_color:
        style_string += f'background-color: {bg_color.name()};'
    # Compute style string
    return f'{q_class} {{{style_string}}}'


def get_colored_style(q_class='QWidget', bg_color=None, font=None,
                      text_color=None, align: AlignType =None):
    return get_style(q_class=q_class, bg_color=bg_color, font=font,
                     text_color=text_color, align=align)


def get_css_value(value) -> str:
    if value is None:
        return ''
    if isinstance(value, int):
        value = f'{value}px'
    return value


def get_option(css_label: CssProperties, values: Tuple):
    check_type(values, tuple, 'values')
    valid_values = [get_css_value(_) for _ in values if _]
    if valid_values:
        values_str = ' '.join(valid_values)
        return f'{css_label.value}: {values_str};'
    return ''


def get_lighter_color(color: Union[QColor, str, int]) -> str:
    return QColor(color).lighter(LIGHT_SHIFT).name()


def get_darker_color(color: Union[QColor, str, int]) -> str:
    return QColor(color).darker(LIGHT_SHIFT).name()


def get_grey_shade_from_color(color):
    lightness = QColor(color).lightness()
    return QColor(lightness, lightness, lightness)


def get_hover_color(color: QColor) -> str:
    return get_lighter_color(color)


def get_pressed_color(color: QColor):
    return get_darker_color(color)


def get_disabled_bg_color(color: QColor):
    return get_grey_shade_from_color(color)


def get_disabled_tx_color(color: QColor):
    return QColor(Qt.darkGray)

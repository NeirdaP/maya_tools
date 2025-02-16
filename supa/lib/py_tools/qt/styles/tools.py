from qtpy.QtGui import QColor

from supa.lib.py_tools.qt.styles.enums import AlignType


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
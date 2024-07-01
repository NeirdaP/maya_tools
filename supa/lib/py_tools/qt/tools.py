from qtpy.QtWidgets import QFrame
from qtpy.QtGui import QColor, QPalette

from smks_core.logging import LOGGER, get_


#  __             ___ ___ ___  ___
# |__)  /\  |    |__   |   |  |__
# |    /~~\ |___ |___  |   |  |___
class CustomPalette(object):
    """
    Custom Palette object that returns QPalette instance through a get
    public method.
    """

    def __init__(self, color):
        """Constructor."""
        super().__init__()

        color_r, color_g, color_b = color
        qcolor = QColor(color_r, color_g, color_b)
        black = QColor(0, 0, 0)

        self.palette = QPalette(qcolor)
        self.palette.setColor(QPalette.Base, qcolor)
        self.palette.setColor(QPalette.Text, black)

    def get(self):
        """Get Q Palette."""
        return self.palette


def create_separator(shape=QFrame.HLine, shadow=QFrame.Sunken):
    sep = QFrame()
    sep.setFrameShape(shape)
    sep.setFrameShadow(shadow)
    return sep


def get_nice_name(callback):
    return ' '.join([n.capitalize() for n in callback.__name__.split('_')])


def get_tool_tip(callback):
    tool_tip = callback.__doc__
    if tool_tip:
        tool_tip = tool_tip.strip()
    return str(tool_tip)


def get_widget_attr(widget, attr, recursive=True):
    LOGGER.info(f'Looking for {widget}.{attr}...')
    if hasattr(widget, attr):
        widget_attr = getattr(widget, attr)
        LOGGER.info(f'{get_(1)}Returning widget_attr: {widget_attr}')
        return widget_attr

    if recursive:
        LOGGER.info(f'recursive: {recursive}')
        children = widget.children()
        LOGGER.info(f'children: {children}')
        # for child in children:
        #     LOGGER.info(f'{get_(1)}child: {child}')
        #     return get_widget_attr(child, attr, recursive=recursive)

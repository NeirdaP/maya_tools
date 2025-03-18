from typing import Union, Callable

from qtpy.QtCore import Signal
from qtpy.QtGui import QIcon
from qtpy.QtWidgets import QPushButton, QWidget

from smks_core.src.colors.enums import PrefColor
from smks_core.src.python.object_types import check_type
from supa.lib.py_tools.qt.styles.enums import CssColor
from supa.lib.py_tools.qt.styles.style_mixin import StyleMixin
from supa.lib.py_tools.qt.widgets.icons import SmartIcon


class SmartButton(StyleMixin, QPushButton):
    """Smart Button."""
    _widget_type = 'QPushButton'

    _icon_color = None

    # General
    _padding = 5
    _background_color = f'rgb({PrefColor.MAYA_BUTTON.value})'
    _outline_width = None
    _outline_style = None
    _outline_color = None
    _radius: int = None
    _text_color = CssColor.TEXT

    # Hover
    _hover_background_color = None

    # Checked
    _checked_background_color = None
    _checked_outline_width = None
    _checked_outline_style = None
    _checked_outline_color = None

    # Marked
    _marked_background_color = None
    _marked_outline_width: int = None
    _marked_outline_style: str = None
    _marked_outline_color = None
    _marked_text_color = None

    def __init__(self,
                 icon: Union[QIcon, str]=None,
                 icon_color=None,
                 text: str=None,
                 signal: Signal=None,
                 callback: Callable=None,
                 parent: QWidget=None):
        """
        Constructor
        Args:
            icon:
            text:
            parent:
        """
        super().__init__(text=text, parent=parent)
        if icon:
            if isinstance(icon, str):
                if icon_color is None:
                    icon_color = self._icon_color
                icon = SmartIcon(icon, color=icon_color)
            check_type(icon, QIcon, 'icon')
            self.setIcon(icon)

        if signal:
            self.clicked.connect(signal.emit)

        if callback:
            self.clicked.connect(callback)

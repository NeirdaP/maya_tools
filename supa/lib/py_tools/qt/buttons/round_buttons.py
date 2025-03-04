from typing import Union

from qtpy.QtWidgets import QWidget
from qtpy.QtCore import Qt, Signal
from qtpy.QtGui import QColor, QIcon

from smks_core.src.logging import LOGGER
from supa.lib.py_tools.qt.colors.enums import NiceQColor

from supa.lib.py_tools.qt.widgets.buttons.smart_button import SmartButton

LIGHT_SHIFT = 150


class RoundButton(SmartButton):
    DEFAULT_TX_COLOR = QColor(Qt.white)
    DEFAULT_BG_COLOR = QColor(Qt.darkGray).darker(130)
    LIGHT_SHIFT = 150

    @staticmethod
    def get_hover_color(color):
        return QColor(color.lighter(LIGHT_SHIFT))

    @staticmethod
    def get_pressed_color(color):
        return QColor(color.darker(LIGHT_SHIFT))

    @staticmethod
    def get_disabled_bg_color(color):
        lightness = color.lightness()
        return QColor(lightness, lightness, lightness)

    @staticmethod
    def get_disabled_tx_color(color):
        return QColor(Qt.darkGray)

    def __init__(self,
                 bg_color=None,
                 tx_color=None,
                 icon: Union[QIcon, str] = None,
                 text: str = None,
                 icon_color=None,
                 signal: Signal=None,
                 parent: QWidget=None):
        super().__init__(icon=icon, text=text, icon_color=icon_color,
                         signal=signal, parent=parent)
        self._bg_color = self.DEFAULT_BG_COLOR
        self._tx_color = self.DEFAULT_TX_COLOR
        self.bg_color = bg_color
        self.tx_color = tx_color

    @property
    def bg_color(self):
        return self._bg_color

    @bg_color.setter
    def bg_color(self, color):
        if color:
            LOGGER.info(f'color: {color}')
            self._bg_color = QColor(color)
        else:
            self._bg_color = self.DEFAULT_BG_COLOR
        self.set_style()

    @property
    def tx_color(self):
        return self._tx_color

    @tx_color.setter
    def tx_color(self, color):
        if color:
            self._tx_color = QColor(color)
        else:
            self._tx_color = self.DEFAULT_TX_COLOR
        self.set_style()

    def set_style(self):
        states = [None, 'hover', 'pressed', 'disabled']

        modifiers_dict = {
            'color'
            : {
                'hover'   : self.get_hover_color,
                'pressed' : self.get_pressed_color,
                'disabled': self.get_disabled_tx_color, },
            'background-color'
            : {
                'hover'  : self.get_hover_color,
                'pressed': self.get_pressed_color,
                'disabled': self.get_disabled_bg_color, }}

        params = (['color', self._tx_color],
                  ['background-color', self._bg_color])

        style_sheet = ''
        for state in states:
            widget = 'QPushButton'
            if state:
                widget = ':'.join([widget, state])
            content = ''
            for param, value in params:
                if state:
                    modifier = modifiers_dict.get(param).get(state, '')
                    if modifier:
                        value = modifier(value)
                content += '{}: rgb{};'.format(param, value.getRgb())
                if state is None:
                    # Add round corner parameters
                    content += 'border-radius: 10px; padding: 4px;'
            style_sheet += '%s {%s}' % (widget, content)

        LOGGER.debug('style_sheet: {}'.format(style_sheet))
        self.setStyleSheet(style_sheet)


class GreenButton(RoundButton):
    def __init__(self,
                 bg_color=NiceQColor.GREEN,
                 tx_color=QColor(Qt.green).lighter(LIGHT_SHIFT),
                 icon: Union[QIcon, str] = None,
                 text: str = None,
                 icon_color=QColor(Qt.green).lighter(LIGHT_SHIFT),
                 signal: Signal = None,
                 parent: QWidget = None):
        super().__init__(bg_color, tx_color=tx_color,
                         icon=icon,
                         icon_color=icon_color,
                         text=text,
                         signal=signal,
                         parent=parent)


class YellowButton(RoundButton):
    def __init__(self,
                 bg_color=NiceQColor.YELLOW,
                 tx_color=QColor(Qt.yellow).lighter(LIGHT_SHIFT),
                 icon: Union[QIcon, str] = None,
                 text: str = None,
                 icon_color=QColor(Qt.yellow).lighter(LIGHT_SHIFT),
                 signal: Signal = None,
                 parent: QWidget = None):
        super().__init__(bg_color, tx_color=tx_color,
                         icon=icon,
                         icon_color=icon_color,
                         text=text,
                         signal=signal,
                         parent=parent)


class RedButton(RoundButton):
    def __init__(self,
                 bg_color=NiceQColor.RED,
                 tx_color=QColor(Qt.red).lighter(LIGHT_SHIFT),
                 icon: Union[QIcon, str] = None,
                 text: str = None,
                 icon_color=QColor(Qt.red).lighter(LIGHT_SHIFT),
                 signal: Signal = None,
                 parent: QWidget = None):
        super().__init__(bg_color, tx_color=tx_color,
                         icon=icon,
                         icon_color=icon_color,
                         text=text,
                         signal=signal,
                         parent=parent)

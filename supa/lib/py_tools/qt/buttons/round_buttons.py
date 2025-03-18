from typing import Union, Callable

from qtpy.QtWidgets import QWidget
from qtpy.QtCore import Qt, Signal
from qtpy.QtGui import QIcon

from smks_core.src.logging import LOGGER
from supa.lib.py_tools.qt.colors.enums import NiceQColor
from supa.lib.py_tools.qt.styles.enums import CssCorner
from supa.lib.py_tools.qt.styles.utils import (get_hover_color,
                                               get_disabled_bg_color,
                                               get_disabled_tx_color,
                                               get_lighter_color)

from supa.lib.py_tools.qt.widgets.buttons.smart_button import SmartButton


class RoundButton(SmartButton):
    _padding = 5
    _radius: int = CssCorner.RADIUS

    def __init__(self,
                 icon: Union[QIcon, str] = None,
                 icon_color=None,
                 text: str = None,
                 signal: Signal=None,
                 callback: Callable=None,
                 parent: QWidget=None):
        super().__init__(icon=icon, text=text, icon_color=icon_color,
                         signal=signal, callback=callback, parent=parent)
        self._hover_text_color = get_hover_color(self._text_color)
        self._hover_background_color = get_hover_color(self._background_color)
        self._disabled_text_color = get_disabled_tx_color(self._text_color)
        self._disabled_bg_color = get_disabled_bg_color(self._background_color)

    # def set_style(self):
    #     states = [None, 'hover', 'pressed', 'disabled']
    #
    #     modifiers_dict = {
    #         'color'
    #         : {
    #             'hover'   : self.get_hover_color,
    #             'pressed' : self.get_pressed_color,
    #             'disabled': self.get_disabled_tx_color, },
    #         'background-color'
    #         : {
    #             'hover'  : self.get_hover_color,
    #             'pressed': self.get_pressed_color,
    #             'disabled': self.get_disabled_bg_color, }}
    #
    #     params = (['color', self._tx_color],
    #               ['background-color', self._bg_color])
    #
    #     style_sheet = ''
    #     for state in states:
    #         widget = 'QPushButton'
    #         if state:
    #             widget = ':'.join([widget, state])
    #         content = ''
    #         for param, value in params:
    #             if state:
    #                 modifier = modifiers_dict.get(param).get(state, '')
    #                 if modifier:
    #                     value = modifier(value)
    #             content += f'{param}: rgb{value.getRgb()};'
    #             if state is None:
    #                 # Add round corner parameters
    #                 content += 'border-radius: 10px; padding: 4px;'
    #         style_sheet += '%s {%s}' % (widget, content)
    #
    #     self.setStyleSheet(style_sheet)


class GreenButton(RoundButton):
    _background_color = f'{NiceQColor.GREEN.name()}'
    _text_color = f'{get_lighter_color(Qt.green)}'
    _icon_color = f'{get_lighter_color(Qt.green)}'
    def __init__(self,
                 icon: Union[QIcon, str] = None,
                 icon_color=None,
                 text: str = None,
                 signal: Signal=None,
                 callback: Callable=None,
                 parent: QWidget=None):
        super().__init__(icon=icon, text=text, icon_color=icon_color,
                         signal=signal, callback=callback, parent=parent)
        self.update_style()


class YellowButton(RoundButton):
    _background_color = f'{NiceQColor.YELLOW.name()}'
    _text_color = f'{get_lighter_color(Qt.yellow)}'
    _icon_color = f'{get_lighter_color(Qt.yellow)}'
    def __init__(self,
                 icon: Union[QIcon, str] = None,
                 icon_color=None,
                 text: str = None,
                 signal: Signal=None,
                 callback: Callable=None,
                 parent: QWidget=None):
        super().__init__(icon=icon, text=text, icon_color=icon_color,
                         signal=signal, callback=callback, parent=parent)
        # self.update_style()
        LOGGER.info('self.styleSheet:')
        LOGGER.info(self.styleSheet())


class RedButton(RoundButton):
    _background_color = f'{NiceQColor.RED.name()}'
    _text_color = f'{get_lighter_color(Qt.red)}'
    _icon_color = f'{get_lighter_color(Qt.red)}'
    def __init__(self,
                 icon: Union[QIcon, str] = None,
                 icon_color=None,
                 text: str = None,
                 signal: Signal=None,
                 callback: Callable=None,
                 parent: QWidget=None):
        super().__init__(icon=icon, text=text, icon_color=icon_color,
                         signal=signal, callback=callback, parent=parent)
        # self.update_style()
        LOGGER.info('self.styleSheet:')
        LOGGER.info(self.styleSheet())

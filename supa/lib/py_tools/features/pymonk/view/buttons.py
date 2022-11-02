from qtpy import QtCore, QtGui
from smks_core.logging import LOGGER
from supa.lib.py_tools.qt import smart_widgets as sw

LIGHT_SHIFT = 150


class RoundButton(sw.SmartButton):
    DEFAULT_TX_COLOR = QtGui.QColor(QtCore.Qt.white)
    DEFAULT_BG_COLOR = QtGui.QColor(QtCore.Qt.darkGray).darker(130)
    LIGHT_SHIFT = 150

    @staticmethod
    def get_hover_color(color):
        return QtGui.QColor(color.lighter(LIGHT_SHIFT))

    @staticmethod
    def get_pressed_color(color):
        return QtGui.QColor(color.darker(LIGHT_SHIFT))

    @staticmethod
    def get_disabled_bg_color(color):
        lightness = color.lightness()
        return QtGui.QColor(lightness, lightness, lightness)

    @staticmethod
    def get_disabled_tx_color(color):
        return QtGui.QColor(QtCore.Qt.darkGray)

    def __init__(
            self,
            callback=None,
            bg_color=None,
            tx_color=None,
            icon_color=None,
            *args,
            **kwargs):
        if 'icon' in kwargs:
            icon_name = kwargs.get('icon')
            kwargs['icon'] = sw.SmartIcon(
                icon_name=icon_name, color=icon_color)
        super(RoundButton, self).__init__(callback=callback, *args, **kwargs)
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
            self._bg_color = QtGui.QColor(color)
        else:
            self._bg_color = self.DEFAULT_BG_COLOR
        self.set_style()

    @property
    def tx_color(self):
        return self._tx_color

    @tx_color.setter
    def tx_color(self, color):
        if color:
            self._tx_color = QtGui.QColor(color)
        else:
            self._tx_color = self.DEFAULT_TX_COLOR
        self.set_style()

    def set_style(self):
        states = [None, 'hover', 'pressed', 'disabled']

        modifiers_dict = {
            'color': {
                'hover': self.get_hover_color,
                'pressed': self.get_pressed_color,
                'disabled': self.get_disabled_tx_color,
            },
            'background-color': {
                'hover': self.get_hover_color,
                'pressed': self.get_pressed_color,
                'disabled': self.get_disabled_bg_color,
            }
        }

        params = (
            ['color', self._tx_color],
            ['background-color', self._bg_color],
        )

        style_sheet = ''
        for state in states:
            # print 'state'.format(state)
            widget = 'QPushButton'
            if state:
                widget = ':'.join([widget, state])
            content = ''
            for param, value in params:
                if state:
                    modifier = modifiers_dict.get(param).get(state, '')
                    # print 'modifier: {}'.format(modifier)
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
    def __init__(
            self,
            callback=None,
            bg_color=QtGui.QColor(QtCore.Qt.darkGreen),
            icon_color=QtGui.QColor(
                QtCore.Qt.green).lighter(LIGHT_SHIFT),
            tx_color=QtGui.QColor(
                QtCore.Qt.green).lighter(LIGHT_SHIFT),
            label=False,
            *args, **kwargs):
        super(GreenButton, self).__init__(
            callback=callback,
            bg_color=bg_color,
            icon_color=icon_color,
            tx_color=tx_color,
            label=label,
            *args, **kwargs)


class YellowButton(RoundButton):
    def __init__(
            self,
            callback=None,
            bg_color=QtGui.QColor(QtCore.Qt.darkYellow),
            icon_color=QtGui.QColor(
                QtCore.Qt.yellow).lighter(LIGHT_SHIFT),
            tx_color=QtGui.QColor(
                QtCore.Qt.yellow).lighter(LIGHT_SHIFT),
            label=False,
            *args, **kwargs):
        super(YellowButton, self).__init__(
            callback=callback,
            bg_color=bg_color,
            icon_color=icon_color,
            tx_color=tx_color,
            label=label,
            *args, **kwargs)


class RedButton(RoundButton):
    def __init__(
            self,
            callback=None,
            bg_color=QtGui.QColor(QtCore.Qt.darkRed),
            icon_color=QtGui.QColor(
                QtCore.Qt.red).lighter(LIGHT_SHIFT),
            tx_color=QtGui.QColor(
                QtCore.Qt.red).lighter(LIGHT_SHIFT),
            label=False,
            *args, **kwargs):
        super(RedButton, self).__init__(
            callback=callback,
            bg_color=bg_color,
            icon_color=icon_color,
            tx_color=tx_color,
            label=label,
            *args, **kwargs)

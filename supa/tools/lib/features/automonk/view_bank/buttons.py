from qtpy import QtCore, QtGui
from supa.tools.lib.py_tools.qt import smart_widgets as sw


class RoundButton(sw.SmartButton):
    DEFAULT_TX_COLOR = QtGui.QColor(QtCore.Qt.white)
    DEFAULT_BG_COLOR = QtGui.QColor(QtCore.Qt.darkGray).darker(130)
    LIGHT_SHIFT = 150

    @classmethod
    def get_hover_color(cls, color):
        return QtGui.QColor(color.lighter(cls.LIGHT_SHIFT))

    @classmethod
    def get_pressed_color(cls, color):
        return QtGui.QColor(color.darker(cls.LIGHT_SHIFT))

    @staticmethod
    def get_disabled_bg_color(color):
        lightness = color.lightness()
        return QtGui.QColor(lightness, lightness, lightness)

    @staticmethod
    def get_disabled_tx_color(color):
        return QtGui.QColor(QtCore.Qt.darkGray)

    def __init__(
            self,
            callback,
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

        self.setStyleSheet(style_sheet)


class GreenButton(RoundButton):
    def __init__(self, callback, icon_color=None, *args, **kwargs):
        super(GreenButton, self).__init__(
            callback=callback,
            bg_color=QtGui.QColor(QtCore.Qt.darkGreen),
            icon_color=QtCore.Qt.green,
            *args, **kwargs)


class YellowButton(RoundButton):
    def __init__(self, callback, icon_color=None, *args, **kwargs):
        super(YellowButton, self).__init__(
            callback=callback,
            bg_color=QtGui.QColor(QtCore.Qt.darkYellow),
            icon_color=QtCore.Qt.yellow,
            *args, **kwargs)


class RedButton(RoundButton):
    def __init__(self, callback, icon_color=None, *args, **kwargs):
        super(RedButton, self).__init__(
            callback=callback,
            bg_color=QtGui.QColor(QtCore.Qt.darkRed),
            icon_color=QtCore.Qt.red,
            *args, **kwargs)


class AddButton(GreenButton):
    def __init__(self, callback, *args, **kwargs):
        super(AddButton, self).__init__(
            callback=callback,
            icon='create',
            label=False,
            *args, **kwargs)


class BuildButton(GreenButton):
    def __init__(self, callback, *args, **kwargs):
        super(BuildButton, self).__init__(
            callback=callback,
            icon='tool_white',
            label=True,
            *args, **kwargs)


class GuidesButton(YellowButton):
    def __init__(self, callback, *args, **kwargs):
        super(GuidesButton, self).__init__(
            callback=callback,
            icon='ref_position',
            label=True,
            *args, **kwargs)


class ParentLimbsButton(YellowButton):
    def __init__(self, callback, *args, **kwargs):
        super(ParentLimbsButton, self).__init__(
            callback=callback,
            icon='parent_limbs', icon_color=QtCore.Qt.yellow,
            label=False,
            *args, **kwargs)


class DeleteLimbsButton(RedButton):
    def __init__(self, callback, *args, **kwargs):
        super(DeleteLimbsButton, self).__init__(
            callback=callback,
            icon='delete',
            label=False,
            *args, **kwargs)

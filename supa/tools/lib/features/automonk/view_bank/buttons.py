from qtpy import QtCore, QtGui
from supa.tools.lib.py_tools.qt import smart_widgets as sw


class RoundButton(sw.SmartButton):
    DEFAULT_TX_COLOR = QtGui.QColor(QtCore.Qt.white)
    DEFAULT_BG_COLOR = QtGui.QColor(QtCore.Qt.darkGray).darker(130)

    def __init__(
            self, callback, bg_color=None, tx_color=None, *args, **kwargs):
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
        text = self._tx_color.getRgb()
        background = self._bg_color.getRgb()
        disabled = self._bg_color.lightness()
        pressed = self._bg_color.darker(150).getRgb()
        hover = self._bg_color.lighter(150).getRgb()

        self.setStyleSheet(
            'QPushButton{'
            'color: rgb(%s, %s, %s);'
            'background-color: rgb(%s, %s, %s);'
            'border-radius: 10px; padding: 4px}'
            'QPushButton:hover{background-color: rgb(%s, %s, %s)}'
            'QPushButton:pressed{background-color: rgb(%s, %s, %s)}'
            'QPushButton:disabled{background-color: rgb(%s, %s, %s)}' %
            (
                text[0],
                text[1],
                text[2],
                background[0],
                background[1],
                background[2],
                hover[0],
                hover[1],
                hover[2],
                pressed[0],
                pressed[1],
                pressed[2],
                disabled,
                disabled,
                disabled,
            )
        )


class AddButton(RoundButton):
    def __init__(self, callback, *args, **kwargs):
        super(AddButton, self).__init__(
            callback=callback,
            bg_color=QtGui.QColor(QtCore.Qt.darkGreen),
            icon=sw.SmartIcon('create'),
            label=False,
            *args, **kwargs)

from qtpy import QtCore, QtGui
from supa.tools.lib.py_tools.qt import smart_widgets as sw


class RoundButton(sw.SmartButton):
    def __init__(self, callback, color=None, *args, **kwargs):
        super(RoundButton, self).__init__(callback=callback, *args, **kwargs)
        if color:
            self._base_color = QtGui.QColor(color)
        else:
            self._base_color = QtGui.QColor(QtCore.Qt.darkGray).darker(130)
        base = self._base_color.getRgb()
        disabled = self._base_color.lightness()
        pressed = self._base_color.darker(150).getRgb()
        hover = self._base_color.lighter(150).getRgb()
        self.setStyleSheet(
            'QPushButton{'
            'background-color: rgb(%s, %s, %s);'
            'border-radius: 10px; padding: 4px}'
            'QPushButton:hover{background-color: rgb(%s, %s, %s)}'
            'QPushButton:pressed{background-color: rgb(%s, %s, %s)}'
            'QPushButton:disabled{background-color: rgb(%s, %s, %s)}' %
            (
                base[0],
                base[1],
                base[2],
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
            color=QtGui.QColor(QtCore.Qt.darkGreen),
            icon=sw.SmartIcon('create'),
            label=False,
            *args, **kwargs)

from qtpy import QtCore, QtGui
from supa.tools.lib.py_tools.qt import smart_widgets as sw


class AddButton(sw.SmartButton):
    def __init__(self, callback, *args, **kwargs):
        super(AddButton, self).__init__(
            callback=callback,
            label=False,
            icon=sw.SmartIcon('create'),
            *args, **kwargs)
        green = QtGui.QColor(QtCore.Qt.darkGreen)
        gray = green.lightness()
        pressed_green = green.darker(150)
        hover_green = green.lighter(150)
        self.setStyleSheet(
            'QPushButton{'
            'background-color: rgb(%s, %s, %s);'
            'border-radius: 10px; padding: 4px}'
            'QPushButton:hover{background-color: rgb(%s, %s, %s)}'
            'QPushButton:pressed{background-color: rgb(%s, %s, %s)}'
            'QPushButton:disabled{background-color: rgb(%s, %s, %s)}' %
            (
                green.getRgb()[0],
                green.getRgb()[1],
                green.getRgb()[2],
                hover_green.getRgb()[0],
                hover_green.getRgb()[1],
                hover_green.getRgb()[2],
                pressed_green.getRgb()[0],
                pressed_green.getRgb()[1],
                pressed_green.getRgb()[2],
                gray,
                gray,
                gray,
            )
        )

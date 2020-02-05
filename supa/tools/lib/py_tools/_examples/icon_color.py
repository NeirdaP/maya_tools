from qtpy import QtWidgets, QtCore, QtGui


class MyWidget(QtWidgets.QWidget):
    def __init__(self, *args, **kwargs):
        super(MyWidget, self). __init__(*args, **kwargs)
        layout = QtWidgets.QVBoxLayout()

        pixmap = QtGui.QPixmap(
            r'E:\system\profiles\simonk\Documents\_scripts\maya_tools\supa\tools\lib\ressources\icons\generic\head.svg')

        color = QtCore.Qt.blue

        painter = QtGui.QPainter(pixmap)
        painter.setCompositionMode(QtGui.QPainter.CompositionMode_SourceIn)
        painter.fillRect(pixmap.rect(), color)
        painter.end()

        icon = QtGui.QIcon(pixmap)
        button = QtWidgets.QPushButton(icon, '')
        layout.addWidget(button)
        self.setLayout(layout)

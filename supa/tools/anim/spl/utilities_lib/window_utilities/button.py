from qtpy import QtGui, QtCore, QtWidgets


class button:
    def add_iconToBtn(self, btn, path):
        size = btn.size()
        icon = QtGui.QIcon()
        icon.addPixmap(QtGui.QPixmap(path))
        btn.setIcon(icon)
        btn.setIconSize(size)
        return icon

    def create_button(self, label=''):
        btn = QtWidgets.QPushButton(label)
        return btn

    def create_buttonSized(self, label, width=0, height=0):
        btn = QtWidgets.QPushButton(label)
        if width:
            btn.setFixedWidth(width)
        if height:
            btn.setFixedHeight(height)
        return btn

    def create_buttonColored(self, lbl, c, lblColor):
        button = QtWidgets.QPushButton(lbl)
        color  = QtGui.QColor(c[0], c[1], c[2])
        button.setStyleSheet("QWidget { background-color: %s ; color: %s}" % (color.name(), lblColor))
        return button

    def create_toolButton(self, label, width, height):
        btn = QtWidgets.QToolButton()
        btn.setText(label)
        btn.setAutoRaise(True)
        btn.setFixedSize(width, height)
        return btn

    def create_toolIconButton(self, label, width, height, path_icon):
        btn = self.create_toolButton(label, width, height)
        self.add_iconToBtn(btn, path_icon)
        btn.setIconSize(QtCore.QSize(width, height))
        return btn
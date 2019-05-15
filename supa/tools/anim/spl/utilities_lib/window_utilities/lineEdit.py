from PySide import QtGui, QtCore

class lineEdit:
    def create_lineEdit(self, isRead):
        wid = QtGui.QLineEdit()
        if isRead:
            wid.isReadOnly(True)
        return wid
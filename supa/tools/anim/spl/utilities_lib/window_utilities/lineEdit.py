from qtpy import QtGui, QtCore, QtWidgets


class lineEdit:
    def create_lineEdit(self, isRead):
        wid = QtWidgets.QLineEdit()
        if isRead:
            wid.isReadOnly(True)
        return wid
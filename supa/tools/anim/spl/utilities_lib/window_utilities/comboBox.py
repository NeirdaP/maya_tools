from qtpy import QtGui, QtCore, QtWidgets

class comboBox:
    def create_comboBox(self):
        menu = QtWidgets.QComboBox()
        menu.setEditable(True)
        menu.lineEdit().setReadOnly(True)
        menu.lineEdit().setAlignment(QtCore.Qt.AlignCenter)
        return menu

    def set_centerComboBox(self, menu):
        for i in range(menu.count()):
            menu.setItemData(i, QtCore.Qt.AlignCenter, QtCore.Qt.TextAlignmentRole)

    def set_itemComboBox(self, menu, item):
        # Set un item defini dans un cmboBox
        if item:
            indexItem = menu.findText(item, QtCore.Qt.MatchFixedString)
            if indexItem >= 0:
                menu.setCurrentIndex(indexItem)
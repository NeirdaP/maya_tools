from qtpy import QtGui, QtWidgets


def main():
    table = QtWidgets.QTableWidget()
    # tableItem = QtWidgets.QTableWidgetItem()

    # initiate table
    table.setWindowTitle("QTableWidget Example @pythonspot.com")
    table.resize(400, 250)
    table.setRowCount(4)
    table.setColumnCount(2)

    # set label
    h_string = "H1;H2;H3".split(";")
    v_string = "V1;V2;V3;V4".split(";")
    table.setHorizontalHeaderLabels(h_string)
    table.setVerticalHeaderLabels(v_string)

    # set data
    table.setItem(0, 0, QtWidgets.QTableWidgetItem("Item (1,1)"))
    table.setItem(0, 1, QtWidgets.QTableWidgetItem("Item (1,2)"))
    table.setItem(0, 2, QtWidgets.QTableWidgetItem("Item (2,1)"))
    table.setItem(1, 1, QtWidgets.QTableWidgetItem("Item (2,2)"))
    table.setItem(2, 0, QtWidgets.QTableWidgetItem("Item (3,1)"))
    table.setItem(2, 1, QtWidgets.QTableWidgetItem("Item (3,2)"))
    table.setItem(3, 0, QtWidgets.QTableWidgetItem("Item (4,1)"))
    table.setItem(3, 1, QtWidgets.QTableWidgetItem("Item (4,2)"))

    # tooltip text
    table.horizontalHeaderItem(0).setToolTip("Column 1 ")
    table.horizontalHeaderItem(1).setToolTip("Column 2 ")
    return table

    # show table
    # table.show()
    # return app.exec_()

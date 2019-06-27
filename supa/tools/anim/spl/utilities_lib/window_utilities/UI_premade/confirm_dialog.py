from qtpy import QtGui, QtCore, QtWidgets


class confirm_dialog(QtWidgets.QDialog):
    def __init__(self, parent, label, isCentered=True):
        self.parent, self.label = parent, label
        self.isCentered = isCentered

        super(confirm_dialog, self).__init__(self.parent)
        self.setWindowTitle('Confirm')
        self.setModal(True)
        self.setFixedWidth(300)
        self.setAttribute(QtCore.Qt.WA_DeleteOnClose)

        mainLayout = QtWidgets.QVBoxLayout()
        mainLayout.setSpacing(20)
        mainLayout.setAlignment(QtCore.Qt.AlignCenter)

        self.lbl = QtWidgets.QLabel(self.label)
        if self.isCentered:
            self.lbl.setAlignment(QtCore.Qt.AlignCenter)
        self.lbl.setWordWrap(True)
        self.lbl.setFixedWidth(250)

        layout_button = QtWidgets.QHBoxLayout()
        btn_confirm   = QtWidgets.QPushButton('OK')
        btn_cancel    = QtWidgets.QPushButton('Cancel')
        layout_button.addWidget(btn_confirm)
        layout_button.addWidget(btn_cancel)

        mainLayout.addWidget(self.lbl)
        mainLayout.addLayout(layout_button)

        self.setLayout(mainLayout)


        # Commands
        btn_confirm.clicked.connect(self.accept)
        btn_cancel.clicked.connect(self.close)
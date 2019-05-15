from PySide import QtGui, QtCore

class error_dialog(QtGui.QDialog):
    def __init__(self, *args):
        self.parent, self.label = (var for var in args)

        super(error_dialog, self).__init__(self.parent)
        self.setWindowTitle('ERROR')
        self.setWindowFlags(QtCore.Qt.Popup)
        self.setAttribute(QtCore.Qt.WA_DeleteOnClose)
        self.setFixedWidth(300)

        mainLayout = QtGui.QVBoxLayout()
        mainLayout.setSpacing(20)
        mainLayout.setAlignment(QtCore.Qt.AlignCenter)

        confirmLbl = QtGui.QLabel(self.label)
        confirmLbl.setAlignment(QtCore.Qt.AlignCenter)
        confirmLbl.setWordWrap(True)
        confirmLbl.setFixedWidth(250)
        confBtn = QtGui.QPushButton('OK')

        confBtn.setFixedWidth(100)

        mainLayout.addWidget(confirmLbl)
        mainLayout.addWidget(confBtn)
        mainLayout.setAlignment(confBtn, QtCore.Qt.AlignCenter)

        self.setLayout(mainLayout)

        color = QtGui.QColor(155,28,28)
        self.setStyleSheet("QWidget { background-color: %s }" % color.name())

        # Commands
        confBtn.clicked.connect(self.close)
from qtpy import QtGui, QtCore, QtWidgets

from . import basic_forMayaDialog

class progressBar_dialog(basic_forMayaDialog.basic_forMayaDialog):
    def _build(self):
        self.setModal(True)
        self.resize(400, 100)
        self.layout_main.setContentsMargins(20, 40, 20, 40)

        self.lbl_progress = QtWidgets.QLabel()
        self.lbl_progress.setAlignment(QtCore.Qt.AlignCenter)
        font = QtGui.QFont()
        font.setPointSize(15)
        self.lbl_progress.setFont(font)

        self.btn_close = QtWidgets.QPushButton('OK')
        self.btn_close.setVisible(False)

        self.layout_main.addWidget(self.lbl_progress)
        self.layout_main.addWidget(self.btn_close)

        self.btn_close.clicked.connect(self.close)

    def update_progress(self, progress):
        barLength = 10
        status    = ""
        if isinstance(progress, int):
            progress = float(progress)
        if not isinstance(progress, float):
            progress = 0
            status = "error: progress var must be float\r\n"

        if progress < 0:
            progress = 0
            status = "Halt...\r\n"
        elif progress >= 1:
            progress = 1
            status = "Done\r\n"
        block = int(round(barLength * progress))
        text  = "Calculated: [{0}] {1}% {2}".format("#" * block + "-" * (barLength - block), progress * 100, status)

        self.lbl_progress.setText(text)
        self.lbl_progress.repaint()
        if progress == 1:
            self.btn_close.setVisible(True)
            self.close()

    def convert_to_percent(self, part, max):
        value = float(part) / float(max)
        self.update_progress(round(value, 4))
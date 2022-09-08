from qtpy import QtWidgets, QtCore


class ProgressDialog(QtWidgets.QProgressDialog):
    def __init__(self, parent=None):
        super(ProgressDialog, self).__init__(parent)
        self.setWindowTitle('working...')


class ProgressThread(QtCore.QThread):
    def __init__(self, progress_dialog, parent=None):
        super(ProgressThread, self).__init__(parent)
        self.progress_dialog = progress_dialog


class WorkThread(QtCore.QThread):
    def __init__(self, parent=None):
        super(WorkThread, self).__init__(parent)

    def run(self):
        for i in range(5000):
            print(i)
            self.emit(QtCore.SIGNAL('progress'), i)


class Ui(QtWidgets.QWidget):
    def __init__(self, parent=None):
        super(Ui, self).__init__(parent)

        self.layout = QtWidgets.QVBoxLayout()

        self.btn = QtWidgets.QPushButton("Work")
        self.btn.clicked.connect(self.button_callback)

        self.layout.addWidget(self.btn)

        self.setLayout(self.layout)

        self.progress_dialog = ProgressDialog()
        self.work_thread = WorkThread()
        self.progress_thread = ProgressThread(self.progress_dialog)

        self.connect(
            self.work_thread, QtCore.SIGNAL('progress'), self.update_progress)

    def update_progress(self, value):
        self.progress_dialog.setValue(value)

    def button_callback(self):
        self.work_thread.start()
        self.progress_thread.start()

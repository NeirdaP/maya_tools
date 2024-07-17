from qtpy.QtWidgets import QWidget, QVBoxLayout, QProgressBar, QLabel

from maya import cmds


class ProgressWidget(QWidget):
    """
    Custom QDialog with a QProgressBar widget and methods to control it such
    as:
    - start_progress
    - increment_progress
    - end_progress
    - update_progress_bar
    """
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.setLayout(QVBoxLayout())
        self.layout().setContentsMargins(0, 0, 0, 0)

        self._progress_bar = QProgressBar()
        self.status_label = QLabel()
        self.layout().addWidget(self.status_label)
        self.layout().addWidget(self.progress_bar)

    @property
    def status(self):
        return self.status_label.text()

    @status.setter
    def status(self, new_status: str):
        self.status_label.setText(new_status)
        self.progress_bar.setStatusTip(new_status)

    @property
    def progress_bar(self):
        return self._progress_bar

    @property
    def progress(self):
        return self.progress_bar.value()

    @progress.setter
    def progress(self, progress):
        self.progress_bar.setValue(progress)
        cmds.refresh()

    def start_progress(self, asset, max_progress, status='Initializing...'):
        asset.add_handler(self.increment_progress)
        progress_bar = self.progress_bar
        progress_bar.setMinimum(0)
        progress_bar.setMaximum(max_progress)
        progress_bar.setValue(0)
        # progress_bar.setStatusTip('Initializing...')
        self.status = f'{status}...'
        progress_bar.setEnabled(True)
        # self.show()

    def increment_progress(self) -> int:
        self.progress += 1
        progress_bar = self.progress_bar
        return self.progress

    def end_progress(self, status: str):
        progress_bar = self.progress_bar
        progress_bar.setMinimum(0)
        progress_bar.setMaximum(1)
        progress_bar.setValue(1)
        # progress_bar.setStatusTip(status)
        # self.status = status
        # progress_bar.setEnabled(False)
        # self.accept()

    def update_progress_bar(self, progress, max_progress, status):
        progress_bar = self.progress_bar
        progress_bar.setMinimum(0)
        progress_bar.setMaximum(max_progress)
        progress_bar.setValue(progress)
        # progress_bar.setStatusTip(status)
        self.status = status
        progress_bar.setDisabled(progress == progress_bar.minimum())

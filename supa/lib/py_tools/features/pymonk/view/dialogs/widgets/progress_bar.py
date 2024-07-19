from qtpy.QtWidgets import QProgressBar


class ProgressBar(QProgressBar):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    @property
    def progress(self):
        return self.value()

    @progress.setter
    def progress(self, progress):
        self.setValue(progress)

    def start_progress(self, max_progress):
        self.setMinimum(0)
        self.setMaximum(max_progress)
        self.setValue(0)
        self.setEnabled(True)

    def increment_progress(self) -> int:
        self.progress += 1
        return self.progress

    def update_progress_bar(self, progress, max_progress):
        self.setMinimum(0)
        self.setMaximum(max_progress)
        self.setValue(progress)
        self.setDisabled(progress == self.minimum())

    def end_progress(self):
        self.setMinimum(0)
        self.setMaximum(1)
        self.setValue(1)

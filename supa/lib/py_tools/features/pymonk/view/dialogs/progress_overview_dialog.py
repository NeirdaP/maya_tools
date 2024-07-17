from qtpy.QtWidgets import QDialog, QVBoxLayout

from supa.lib.py_tools.features.pymonk.view.dialogs.widgets.progress_widget\
    import ProgressWidget


class ProgressOverviewDialog(QDialog):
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
        self._progress_widgets = []
        self.setLayout(QVBoxLayout())

    @property
    def progress_widget(self) -> ProgressWidget:
        return self._progress_widgets[-1]

    @property
    def status(self):
        return self.progress_widget.status

    @status.setter
    def status(self, new_status: str):
        self.progress_widget.status = new_status

    @property
    def progress_bar(self):
        return self.progress_widget.progress_bar

    @property
    def progress(self):
        return self.progress_widget.progress

    @progress.setter
    def progress(self, progress):
        self.progress_widget.progress = progress

    def start_progress(self, asset, max_progress, status='Initializing...'):
        if not self._progress_widgets:
            self.show()

        self._progress_widgets.append(ProgressWidget())
        self.layout().addWidget(self.progress_widget)
        self.progress_widget.start_progress(asset, max_progress, status)

    def increment_progress(self) -> int:
        return self.progress_widget.increment_progress()

    def end_progress(self, status: str):
        self.progress_widget.end_progress(status)
        # self.accept()

    def update_progress_bar(self, progress, max_progress, status):
        self.progress_widget.update_progress_bar(progress, max_progress,
                                                 status)

    def end(self):
        return self.accept()

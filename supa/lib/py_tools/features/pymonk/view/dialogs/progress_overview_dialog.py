from maya import cmds
from qtpy.QtWidgets import (QDialog, QLabel, QHBoxLayout, QVBoxLayout,
                            QGridLayout)

from supa.lib.py_tools.features.pymonk.view.dialogs.widgets.progress_bar\
    import ProgressBar
from supa.lib.py_tools.features.pymonk.view.dialogs.widgets.job_widget\
    import JobWidget
from supa.lib.py_tools.qt.widgets.buttons.smart_button import SmartButton


class ProgressOverviewDialog(QDialog):
    """
    Custom QDialog with a QProgressBar widget and methods to control it such
    as:
    - start_progress
    - increment_progress
    - end_progress
    - update_progress_bar
    """
    def __init__(self, global_job: str, view: QDialog):
        super().__init__(parent=view)
        self._jobs_widgets = []

        self.setLayout(QGridLayout())

        # self.header_layout = QHBoxLayout()
        # self.global_job_label = QLabel()
        # self.header_layout.addWidget(self.global_job_label)
        # self.global_job_label.setText(global_job)

        self.setWindowTitle(global_job)

        self.labels_layout = QVBoxLayout()

        self.footer_layout = QVBoxLayout()
        self._progress_bar = ProgressBar()
        self.ok_button = SmartButton(label='Ok')
        self.ok_button.subscribe(self.accept)
        self.ok_button.setStyleSheet('QPushButton{background-color: lime; '
                                     'color: black; font: bold}')
        self.footer_layout.addWidget(self.progress_bar)
        self.footer_layout.addWidget(self.ok_button)

        for i, (layout, stretch) in enumerate([
            # (self.header_layout, False),
            (self.labels_layout, True),
            (self.footer_layout, False)]):
            self.layout().addLayout(layout, i, 0)
            self.layout().setRowStretch(i, stretch)

    @property
    def job_widget(self) -> JobWidget:
        return self._jobs_widgets[-1]

    @property
    def status(self):
        return self.job_widget.status

    @status.setter
    def status(self, new_status: str):
        self.job_widget.status = new_status

    @property
    def progress_bar(self) -> ProgressBar:
        return self._progress_bar

    @property
    def progress(self):
        return self.progress_bar.progress

    @progress.setter
    def progress(self, progress):
        self.progress_bar.progress = progress


    def start_progress(self, asset, max_progress, status='Initializing'):
        if not self._jobs_widgets:
            self.show()

        self._jobs_widgets.append(JobWidget())
        self.labels_layout.addWidget(self.job_widget)
        self.job_widget.start_job(f'{status}...')

        asset.add_handler(self.increment_progress)
        self.progress_bar.start_progress(max_progress)

    def increment_progress(self):
        progress = self.progress_bar.increment_progress()
        cmds.refresh()
        return progress

    def end_progress(self, status: str):
        self.progress_bar.end_progress()
        self.job_widget.end_job(status)

    def update_progress_bar(self, progress, max_progress, status):
        self.progress_bar.update_progress_bar(progress, max_progress)
        self.job_widget.status = status

    def end(self):
        return self.accept()

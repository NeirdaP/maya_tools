from qtpy.QtWidgets import QDialog

from smks_core.logging import LOGGER
from smks_core.logging.report import Report
from supa.lib.py_tools.features.pymonk.exceptions import \
    NotInitialiazedJobError
from supa.lib.py_tools.features.pymonk.view.dialogs.progress_overview_dialog import \
    ProgressOverviewDialog


class JobManager(object):
    def __init__(self, view: QDialog):
        super().__init__()
        self._view = view
        self._progress_dialog = None
        self._report = None

    @property
    def view(self):
        return self._view

    @property
    def progress_dialog(self) -> ProgressOverviewDialog:
        if not self._progress_dialog:
            raise NotInitialiazedJobError('Please use the JobManager.init() '
                                          'method first.')
        return self._progress_dialog

    @property
    def report(self) -> Report:
        return self._report

    @property
    def progress(self):
        if self.progress_dialog:
            return self.progress_dialog.progress

    def init(self, global_job):
        LOGGER.info(f'Initializing job {global_job}')
        self._progress_dialog = ProgressOverviewDialog(global_job, self.view)
        LOGGER.info(f'self.progress_dialog: {self.progress_dialog}')

    def start_progress(self, increment_observer: object, max_progress, status):
        """

        Args:
            increment_observer:
            max_progress:
            status:

        Returns:

        """
        self.progress_dialog.start_progress(increment_observer, max_progress,
                                            status)
        # self._report = Report(status, item_type)

    def increment_job(self):
        self.progress_dialog.increment_progress()

    def end_progress(self, status):
        self.progress_dialog.end_progress(status)
        # self.report.print_final_report(warnings=False)

    def increment_progress(self):
        return self.progress_dialog.increment_progress()

    def end(self):
        LOGGER.info(f'Ending job {self.progress_dialog.windowTitle()}')
        LOGGER.info(f'self.progress_dialog: {self.progress_dialog}')
        self._progress_dialog = None
        LOGGER.info(f'self._progress_dialog: {self._progress_dialog}')

from smks_core.logging import LOGGER
from smks_core.logging.report import Report
from supa.lib.py_tools.features.pymonk.view.dialogs.progress_overview_dialog import \
    ProgressOverviewDialog


class JobManager(object):
    def __init__(self, view):
        super().__init__()
        self._view = view
        self._progress_dialog = ProgressOverviewDialog(self.view)
        LOGGER.info(f'self._progress_dialog: {self._progress_dialog}')
        LOGGER.info(f'self.progress_dialog: {self.progress_dialog}')
        self._report = None

    @property
    def view(self):
        return self._view

    @property
    def progress_dialog(self) -> ProgressOverviewDialog:
        return self._progress_dialog

    @property
    def report(self) -> Report:
        return self._report

    @property
    def progress(self):
        if self.progress_dialog:
            return self.progress_dialog.progress

    def start_progress(self, increment_observer: object, max_progress,
                       status='Initializing...'):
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

    def end(self):
        return self.progress_dialog.end()

    def increment_progress(self):
        return self.progress_dialog.increment_progress()

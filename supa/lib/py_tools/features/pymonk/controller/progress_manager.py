from smks_core.logging import LOGGER


class ProgressManager(object):
    def __init__(self):
        super().__init__()
        self._progress_bar = None
        self._progress = 0

    @property
    def progress_bar(self):
        return self._progress_bar

    @property
    def progress(self):
        return self.progress_bar.value()

    @progress.setter
    def progress(self, progress):
        self._progress = progress
        progress_bar = self.progress_bar
        LOGGER.info(f'Setting progress value: {progress}...')
        progress_bar.setValue(progress)
        LOGGER.info(f'progress is now: {progress_bar.value()}.')

    def set_progress_bar(self, progress_bar):
        self._progress_bar = progress_bar

    def start_progress(self, max_progress):
        progress_bar = self.progress_bar
        progress_bar.setMinimum(0)
        progress_bar.setMaximum(max_progress)
        progress_bar.setValue(0)
        progress_bar.setStatusTip('Initializing...')
        progress_bar.setEnabled(True)

    def increment_progress(self):
        self.progress += 1
        progress_bar = self.progress_bar
        LOGGER.info(f'progress is now '
                    f'{progress_bar.value()}/{progress_bar.maximum()}')

    def end_progress(self, status):
        progress_bar = self.progress_bar
        progress_bar.setMinimum(0)
        progress_bar.setMaximum(1)
        progress_bar.setValue(0)
        progress_bar.setStatusTip(status)
        progress_bar.setEnabled(False)

    def update_progress_bar(self, progress, max_progress, status):
        progress_bar = self.progress_bar
        progress_bar.setMinimum(0)
        progress_bar.setMaximum(max_progress)
        progress_bar.setValue(progress)
        progress_bar.setStatusTip(status)
        progress_bar.setDisabled(progress == progress_bar.minimum())

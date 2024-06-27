from supa.lib.py_tools.qt.dialogs.abstract_confirm_dialog import \
    AbstractConfirmDialog
from supa.lib.py_tools.qt.styles import Style


class ErrorDialog(AbstractConfirmDialog):
    """Error Dialog."""

    def __init__(self, message):
        """Constructor."""
        super().__init__(message)
        self.setStyleSheet(Style.get_style(bg_color='red',
                                           text_color='dark grey',
                                           font='bold'))

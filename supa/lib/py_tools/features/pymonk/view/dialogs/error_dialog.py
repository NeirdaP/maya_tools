from supa.lib.py_tools.qt.smart_dialogs import ErrorDialog as BaseErrorDialog


class ErrorDialog(BaseErrorDialog):
    """Error Dialog."""

    def __init__(self, *args, **kwargs):
        """Constructor."""
        super(ErrorDialog, self).__init__(*args, **kwargs)

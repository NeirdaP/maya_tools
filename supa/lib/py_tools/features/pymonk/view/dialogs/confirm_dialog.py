from supa.lib.py_tools.qt.dialogs.confirm_dialog import \
    ConfirmDialog as BaseConfirmDialog


class ConfirmDialog(BaseConfirmDialog):
    """Confirm Dialog."""

    def __init__(self, *args, **kwargs):
        """Constructor."""
        super().__init__(*args, **kwargs)

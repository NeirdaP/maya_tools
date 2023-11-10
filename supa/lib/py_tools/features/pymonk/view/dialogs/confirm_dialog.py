from supa.lib.py_tools.qt.smart_dialogs import ConfirmDialog as \
    BaseConfirmDialog


class ConfirmDialog(BaseConfirmDialog):
    """Confirm Dialog."""

    def __init__(self, *args, **kwargs):
        """Constructor."""
        super().__init__(*args, **kwargs)

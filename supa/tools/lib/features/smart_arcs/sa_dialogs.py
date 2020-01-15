"""Sa Dialogs Module."""
from supa.tools.lib.py_tools.qt import dialogs as my_dialogs


class SidesDialog(my_dialogs.Dialog):
    def __init__(self, parent=None):
        super(SidesDialog, self).__init__(parent=parent)
        # super(SidesDialog, self).__init__(message='Salut', *args, **kwargs)
        pass

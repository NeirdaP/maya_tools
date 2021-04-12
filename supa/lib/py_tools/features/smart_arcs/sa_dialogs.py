"""Sa Dialogs Module."""
from supa.lib.py_tools.qt.dialogs._abstract_dialogs import MayaDockableDialog


class SidesDialog(smart_dialogs.Dialog):
    def __init__(self, parent=None):
        super(SidesDialog, self).__init__(parent=parent)
        # super(SidesDialog, self).__init__(message='Salut', *args, **kwargs)
        pass

"""Create From Loops Ui Module."""
from supa.lib.py_tools.qt.input_dialogs.bank import NameInputDialog


class RiggingNameInputDialog(NameInputDialog):
    def __init__(self, prefilled_name, parent, *args, **kwargs):
        super(RiggingNameInputDialog, self).__init__(
            name=prefilled_name,
            parent=parent,
            *args,
            **kwargs
        )

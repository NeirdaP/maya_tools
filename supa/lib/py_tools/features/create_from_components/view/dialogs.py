"""Create From Loops Ui Module."""
from supa.lib.py_tools.qt.input_dialogs.bank import NameInputDialog


class CreateFromComponentsNameInputDialog(NameInputDialog):
    def __init__(self, prefilled_name, parent, *args, **kwargs):
        super(CreateFromComponentsNameInputDialog, self).__init__(
            name=prefilled_name,
            parent=parent,
            *args,
            **kwargs
        )

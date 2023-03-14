from supa.lib.py_tools.qt.input_dialogs.bank import InputDialog


class NameInputDialog(InputDialog):
    """Name Input Dialog."""

    def __init__(self, name=None, *args, **kwargs):
        """Constructor."""
        super(NameInputDialog, self).__init__(*args, **kwargs)
        self.setLabelText('Please enter a base name')
        if name:
            self.setTextValue(name)
        else:
            self.setTextValue('New_Character')
            
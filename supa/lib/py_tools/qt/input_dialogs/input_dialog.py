from supa.lib.py_tools.qt.input_dialogs._abstract import _MayaInputDialog


class InputDialog(_MayaInputDialog):
    """Input Dialog."""

    def __init__(self, option_label='', parent=None):
        """Constructor."""
        super().__init__()
        self.setWindowTitle('Enter Text')
        self.setLabelText('\n'.join([option_label, 'Please enter a name']))
        self.setTextValue('pre filled text')

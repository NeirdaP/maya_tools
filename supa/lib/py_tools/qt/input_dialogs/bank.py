from smks_core.utils.python import logging_tools
from supa.lib.py_tools.qt.input_dialogs._abstract import _MayaInputDialog

SPACE = ' ' * 4
LOGGER = logging_tools.get_smks_core_logger()


class NamePatternInputDialog(_MayaInputDialog):
    """Input Dialog."""

    def __init__(self, optionnal_label='', pre_filled='', parent=None):
        """Constructor."""
        LOGGER.info('{}optionnal_label: {}'.format(SPACE, optionnal_label))
        LOGGER.info('{}pre_filled: {}'.format(SPACE, pre_filled))
        LOGGER.info('{}parent: {}'.format(SPACE, parent))
        LOGGER.info('{}parent type: {}'.format(SPACE, type(parent)))

        super(NamePatternInputDialog, self).__init__(
            parent=parent or self.maya_window)
        self.setWindowTitle('Enter Name Pattern')

        text_label_value = 'Please enter a name pattern'
        if optionnal_label:
            text_label_value = '\n'.join([optionnal_label, text_label_value])
        self.setLabelText(text_label_value)

        pre_filled_value = pre_filled if pre_filled else 'pre filled text'
        self.setTextValue(pre_filled_value)


class InputDialog(_MayaInputDialog):
    """Input Dialog."""

    def __init__(self, option_label='', parent=None):
        """Constructor."""
        LOGGER.debug('option_label: {}'.format(option_label))
        LOGGER.debug('parent: {}'.format(parent))
        LOGGER.debug('parent type: {}'.format(type(parent)))

        super(InputDialog, self).__init__(parent=parent)
        self.setWindowTitle('Enter Text')
        self.setLabelText('\n'.join([option_label, 'Please enter a name']))
        self.setTextValue('pre filled text')


class NameInputDialog(InputDialog):
    """Name Input Dialog."""

    def __init__(
            self, name='new_item', label_text='Please enter a base name',
            option_label='', parent=None):
        """Constructor."""
        LOGGER.debug('name: {}'.format(name))
        LOGGER.debug('option_label: {}'.format(option_label))
        LOGGER.debug('parent: {}'.format(parent))
        super(NameInputDialog, self).__init__(
            option_label=option_label, parent=parent)
        self.setWindowTitle('Enter Name')
        self.setLabelText(label_text)
        self.setTextValue(name)


def input_dialog_test():
    """Test."""
    my_instance = InputDialog()
    if my_instance.exec_():
        user_input = my_instance.textValue()
        print user_input

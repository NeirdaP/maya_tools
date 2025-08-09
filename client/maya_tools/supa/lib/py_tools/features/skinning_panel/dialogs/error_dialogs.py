from smks_core.src.logging.singletons import LOGGER
from maya_tools.supa.lib.py_tools.features.skinning_panel.dialogs.message_dialog import \
    MessageDialog


class ErrorDialog(MessageDialog):
    """Error Dialog."""

    def __init__(self, message, parent=None):
        """."""
        super().__init__(message=message, parent=parent)

        self.setStyleSheet("QDialog {background-color: #ff6f00}"
                           "QLabel {color: black; font: bold}"
                           "QPushButton {"
                           "background-color: springGreen; color: black; "
                           "font: bold}")
        LOGGER.error(message)

from supa.lib.py_tools.qt.colors.enums import StyleColor
from supa.lib.py_tools.qt.dialogs.abstract_confirm_dialog import (
    AbstractConfirmDialog)


class WarningDialog(AbstractConfirmDialog):
    """Warning Dialog."""
    @property
    def outline_color(self):
        return StyleColor.LIGHT_YELLOW

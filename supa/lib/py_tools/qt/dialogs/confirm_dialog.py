from supa.lib.py_tools.qt.dialogs.abstract_confirm_dialog import (
    AbstractConfirmDialog)
from supa.lib.py_tools.qt.styles import Style


class ConfirmDialog(AbstractConfirmDialog):
    """Confirm Dialog."""

    def __init__(self, message, *args, **kwargs):
        """Constructor."""
        super().__init__(message, *args, **kwargs)
        self.buttons_layout.addWidget(self.reject_button)

        self.setObjectName('ConfirmDialog')
        css_style = Style.get_style(q_class=f'QDialog#{self.objectName()}',
                                    bg_color='light yellow',
                                    text_color='dark grey',
                                    font='bold')
        self.setStyleSheet(css_style)

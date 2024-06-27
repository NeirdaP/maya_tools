from supa.lib.py_tools.qt.dialogs.abstract_confirm_dialog import (
    AbstractConfirmDialog)
from supa.lib.py_tools.qt.styles import Style


class InfoDialog(AbstractConfirmDialog):
    """Error Dialog."""

    def __init__(self, message, center=False):
        """Constructor."""
        super().__init__(message, center=center)

        self.setObjectName('InfoDialog')
        css_style = Style.get_style(q_class=f'QDialog#{self.objectName()}',
                                    bg_color='light yellow',
                                    text_color='dark grey',
                                    font='bold')
        self.setStyleSheet(css_style)

        # self.accept_button.setStyleSheet(
        #     Style.get_style(
        #         bg_color='green',
        #         text_color='dark grey', font='bold'))

from qtpy.QtCore import Qt
from qtpy.QtWidgets import QLabel

from supa.lib.py_tools.qt.colors.enums import NiceQColor
from supa.lib.py_tools.qt.dialogs.abstract_rounded_dialog import RoundedDialog
from supa.lib.py_tools.qt.styles import Style


class AbstractConfirmDialog(RoundedDialog):
    def __init__(self, message=None, center=False, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # Label
        label = QLabel(str(message))
        # label.setStyleSheet(LABEL_STYLE)

        if center:
            label.setAlignment(Qt.AlignTop | Qt.AlignCenter)

        self.layout().addWidget(label)
        self.layout().addLayout(self.buttons_layout)

    @property
    def background_color(self):
        return NiceQColor.RED


LABEL_STYLE = Style.get_style(q_class='QLabel', text_color='dark grey',
                              font='bold')

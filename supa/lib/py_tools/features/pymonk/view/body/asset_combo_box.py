from qtpy.QtWidgets import QComboBox
from qtpy.QtGui import QPainter, QFont
from qtpy.QtCore import Qt

from supa.lib.py_tools.features.pymonk.view.q_colors import QColors


class AssetComboBox(QComboBox):
    def __init__(self, *args, **kwargs):
        super(AssetComboBox, self).__init__(*args, **kwargs)
        self.setEditable(True)
        self.lineEdit().setReadOnly(True)
        self.lineEdit().setAlignment(Qt.AlignCenter)

        self.setStyleSheet("font-size: 12pt; font-weight: bold; color: lime")

    def paintEvent(self, event):
        super().paintEvent(event)

        # painter = QPainter(self)
        # # painter.setPen(Qt.black)
        # painter.setPen(QColors.GREEN.lighter(200))
        # self.font().setWeight(QFont.ExtraBold)
        # painter.setFont(self.font())
        #
        # text = self.currentText()
        # painter.drawText(self.rect(), Qt.AlignCenter, text)

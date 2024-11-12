from PySide2.QtCore import Qt
from PySide2.QtGui import QDrag
from PySide2.QtWidgets import QLabel, QFrame


class DraggableLabel(QLabel):
    """
    A draggable label that can be reordered within the scroll area.
    """

    def __init__(self, text):
        super().__init__(text)
        self.setFrameShape(QFrame.Box)
        self.setFrameShadow(QFrame.Plain)
        self.setLineWidth(1)

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            drag = QDrag(self)
            mime_data = self.createMimeDataFromSelection()
            drag.setMimeData(mime_data)
            drag.exec_(Qt.MoveAction)

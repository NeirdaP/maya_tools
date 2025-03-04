from qtpy.QtCore import Signal
from qtpy.QtWidgets import QGraphicsScene


class SmartGraphicsScene(QGraphicsScene):
    selection_changed = Signal(list)
    def __init__(self, parent=None):
        super().__init__(parent=parent)
        self.selectionChanged.connect(self._handle_selection_changed)

    def _handle_selection_changed(self):
        self.selection_changed.emit(self.selectedItems())


from qtpy.QtCore import Signal

from smks_core.src.maya.naming_conventions.constants import (
    DEFAULT_NAMING_CONVENTION)
from supa.lib.py_tools.qt.widgets.combo_boxes.abstract_combo_box import (
    AbstractComboBox)
from supa.lib.py_tools.qt.widgets.icons import SmartIcon


class SidesComboBox(AbstractComboBox):
    side_changed = Signal(str)

    @staticmethod
    def get_icon(side):
        return SmartIcon(side)

    def __init__(self, parent=None):
        super().__init__(parent=parent)
        self.sides = DEFAULT_NAMING_CONVENTION.valid_sides
        self.set_items()

        self.currentIndexChanged.connect(self.emit_side_changed)

    def emit_side_changed(self, index):
        self.side_changed.emit(self.sides[index])

    def set_items(self):
        for side in self.sides:
            if side is None:
                self.addItem(self.get_icon('None'), 'None')
            else:
                self.addItem(self.get_icon(side), side.capitalize())

    def get(self):
        if self.currentText() == 'None':
            return None
        else:
            return self.currentText().lower()

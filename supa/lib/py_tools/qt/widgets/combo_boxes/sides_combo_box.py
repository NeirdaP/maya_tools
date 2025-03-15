from qtpy.QtCore import Signal

from smks_core.src.maya.naming_conventions.constants import (
    DEFAULT_NAMING_CONVENTION)
from supa.lib.py_tools.qt.styles.style_mixin import StyleMixin
from supa.lib.py_tools.qt.widgets.combo_boxes.abstract_combo_box import (
    AbstractComboBox)
from supa.lib.py_tools.qt.widgets.icons import SmartIcon


class SidesComboBox(StyleMixin, AbstractComboBox):
    side_changed = Signal(str)

    _widget_type = 'QComboBox'

    def __init__(self, parent=None):
        super().__init__(parent=parent)
        self.sides = DEFAULT_NAMING_CONVENTION.valid_sides
        self.set_items()

        self.currentIndexChanged.connect(self._emit_side_changed)

    @property
    def main_signal(self) -> Signal:
        """Get the main signal for this widget"""
        return self.side_changed

    @staticmethod
    def get_icon(side):
        return SmartIcon(side)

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

    # region Private Methods
    def _emit_side_changed(self, index):
        self.side_changed.emit(self.sides[index])
    # endregion

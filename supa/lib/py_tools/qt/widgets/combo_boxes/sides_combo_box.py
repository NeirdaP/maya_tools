from smks_core.src.maya.naming_conventions.constants import (
    DEFAULT_NAMING_CONVENTION)
from supa.lib.py_tools.qt.widgets.combo_boxes.abstract_combo_box import (
    AbstractComboBox)
from supa.lib.py_tools.qt.widgets.icons import SmartIcon


class SidesComboBox(AbstractComboBox):
    @staticmethod
    def get_icon(side):
        return SmartIcon(side)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.sides = DEFAULT_NAMING_CONVENTION.valid_sides
        self.set_items()

    def set_items(self):
        # sides = filter(None, self.sides.keys())
        # sides.insert(0, 'None')
        # LOGGER.info('sides: {}'.format(sides))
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

from smks_core.maya.naming_conventions import (get_convention_names,
                                               get_conventions)
from supa.lib.py_tools.qt.widgets.combo_boxes.type_combo_box import \
    TypeComboBox
from supa.lib.py_tools.qt.widgets.icons import SmartIcon


class NamingConventionComboBox(TypeComboBox):
    """Naming Convention"""
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.types = get_convention_names()
        self.conventions = get_conventions()
        self.set_items()
        self.setCurrentIndex(0)

    @staticmethod
    def get_icon(_type):
        kwargs = {'color': 'yellow'} if _type == 'supamonks' else {}
        return SmartIcon(_type, **kwargs)

    def get(self):
        index = self.currentIndex()
        return_value = self.conventions[index]
        return return_value

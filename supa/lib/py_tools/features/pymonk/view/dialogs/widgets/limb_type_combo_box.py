from smks_core.logging import LOGGER
from smks_core.pymonk.assets.maya.limbs.settings.limb_settings_registry import \
    LimbSettingsRegistry
from supa.lib.py_tools.qt.widgets.combo_boxes.abstract_combo_box import (
    AbstractComboBox)
from supa.lib.py_tools.qt.widgets.icons import SmartIcon


class LimbTypeComboBox(AbstractComboBox):
    @staticmethod
    def get_icon(limb):
        return SmartIcon(limb)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.items = LimbSettingsRegistry.get_names()
        self.set_items()

    def set_items(self):
        for item in self.items:
            self.addItem(self.get_icon(item), item.capitalize())

    def get(self):
        LOGGER.info('Getting value from LimbTypeComboBox...')
        LOGGER.info(f'self.currentText().lower(): '
                    f'{self.currentText().lower()}')
        return self.currentText().lower()

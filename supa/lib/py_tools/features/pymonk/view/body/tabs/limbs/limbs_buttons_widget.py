from qtpy.QtWidgets import QHBoxLayout

from supa.lib.py_tools.features.pymonk.view.body.tabs._abstract_buttons_widget\
    import AbstractButtonsWidget
from supa.lib.py_tools.qt.widgets.buttons.smart_button import SmartButton
from supa.lib.py_tools.qt.widgets.icons import SmartIcon


class LimbsButtonsWidget(AbstractButtonsWidget):

    def __init__(self, parent=None):
        super().__init__(parent=parent)

        update_pymel_limbs_icon = SmartIcon('update2', color='yellow')
        change_limb_type_icon = SmartIcon('change_type')
        preset_icon = SmartIcon('preset')

        self.export_asset_structure_btn = self._get_button(self.export_icn)
        self.export_preset_btn = self._get_button(self.export_icn)
        self.import_asset_structure_btn = self._get_button(self.import_icn)
        self.print_asset_structure_btn = self._get_button(self.print_icn)
        self.update_pymel_limbs_btn = self._get_button(update_pymel_limbs_icon)
        self.change_limb_type_btn = SmartButton(icon=change_limb_type_icon)
        self.select_and_apply_preset_btn = self._get_button(preset_icon)
        self.limbs_mode_btn = SmartButton()

        preset_layout = QHBoxLayout()
        preset_layout.addWidget(self.select_and_apply_preset_btn)
        preset_layout.addWidget(self.export_preset_btn)

        structure_layout = QHBoxLayout()
        structure_layout.addWidget(self.import_asset_structure_btn)
        structure_layout.addWidget(self.export_asset_structure_btn)
        structure_layout.addWidget(self.print_asset_structure_btn)
        structure_layout.addWidget(self.update_pymel_limbs_btn)
        structure_layout.addWidget(self.change_limb_type_btn)
        structure_layout.addWidget(self.limbs_mode_btn)

        grid_layout = self._add_grid_layout([
            ('Preset', preset_layout), ('Structure', structure_layout)])

        self.layout().addLayout(grid_layout)

    def set_controller(self, ctrl):
        super().set_controller(ctrl)

        settings = {
            self.export_asset_structure_btn: ctrl.export_asset_structure,
            self.export_preset_btn: ctrl.export_preset_from_asset_structure,
            self.import_asset_structure_btn: ctrl.import_asset_structure,
            self.print_asset_structure_btn: ctrl.print_asset_structure,
            self.update_pymel_limbs_btn: ctrl.update_pymel_limbs,
            self.change_limb_type_btn: ctrl.change_limb_type,
            self.select_and_apply_preset_btn: ctrl.select_and_apply_preset,
            self.limbs_mode_btn: ctrl.set_limbs_mode,
        }
        for widget, callback in settings.items():
            widget.subscribe(callback)
from qtpy.QtWidgets import QWidget, QHBoxLayout, QCheckBox

from supa.lib.py_tools.features.pymonk.view._mirror_direction_radio_button_layout import \
    _MirrorDirectionRadioButtonLayout
from supa.lib.py_tools.features.pymonk.view.body.lod_slider import LodSlider
from supa.lib.py_tools.qt.widgets.buttons.smart_button import SmartButton
from supa.lib.py_tools.qt.widgets.icons import SmartIcon


class AbstractFooterWidget(QWidget):
    def __init__(self):
        super().__init__()
        self._controller = None

        self.lod_slider = LodSlider()
        self.lod_slider.setValue(3)

        lock_icon = SmartIcon('lock', color='orange')
        unlock_icon = SmartIcon('unlock', color='light green')
        refresh_icon = SmartIcon('refresh')
        fit_icon = SmartIcon('fit_view', color='yellow')
        image_icon = SmartIcon('character_image', color='yellow')
        select_icon = SmartIcon('select', color='yellow')
        update_pymel_limbs_icon = SmartIcon('update2', color='yellow')
        patch_icon = SmartIcon('patch', color='yellow')

        self.constraint_msh_grp_check_box = QCheckBox()
        self.constraint_msh_grp_check_box.setToolTip('Constrain msh_grp')

        self.lock_guides_btn = SmartButton(icon=lock_icon, label=None)
        self.unlock_guides_btn = SmartButton(icon=unlock_icon, label=None)
        self.refresh_btn = SmartButton(icon=refresh_icon, label=None)
        self.fit_view_btn = SmartButton(icon=fit_icon, label=None)
        self.set_background_btn = SmartButton(icon=image_icon, label=None)
        self.update_pymel_limbs_btn = SmartButton(icon=update_pymel_limbs_icon,
                                                  label=None)
        self.select_additional_anims_btn = SmartButton(icon=select_icon,
                                                       label=None)

        self.mirror_direction_radio_button_layout = (
            _MirrorDirectionRadioButtonLayout())

    @property
    def controller(self):
        return self._controller

    def set_controller(self, controller):
        self._controller = controller
        _ = controller
        for smart_button, callback in (
                (self.refresh_btn, _.update_current_asset_display),
                (self.fit_view_btn, _.fit_view),
                (self.set_background_btn, _.set_background_path),
                (self.select_additional_anims_btn, _.select_additional_anims),
                (self.update_pymel_limbs_btn, _.update_pymel_limbs),
                (self.lock_guides_btn, _.lock_selected_guides),
                (self.unlock_guides_btn, _.unlock_selected_guides)):
            smart_button.subscribe(callback)

        self.constraint_msh_grp_check_box.stateChanged.connect(
                controller.set_constraint_msh_grp_state)
        self.constraint_msh_grp_check_box.setChecked(False)
        self.lod_slider.valueChanged.connect(controller.set_level_of_detail)

        self.mirror_direction_radio_button_layout.set_controller(controller)

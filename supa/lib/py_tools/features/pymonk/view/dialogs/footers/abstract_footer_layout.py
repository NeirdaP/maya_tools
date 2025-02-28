from qtpy.QtWidgets import QWidget, QCheckBox

from supa.lib.py_tools.features.pymonk.view.\
    _mirror_direction_radio_button_layout import (
    _MirrorDirectionRadioButtonLayout)
from supa.lib.py_tools.qt.widgets.buttons.smart_button import SmartButton
from supa.lib.py_tools.qt.widgets.icons import SmartIcon


class AbstractFooterWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent=parent)
        self._controller = None

        refresh_icon = SmartIcon('refresh')
        fit_icon = SmartIcon('fit_view', color='yellow')
        image_icon = SmartIcon('character_image', color='yellow')
        select_icon = SmartIcon('select')
        show_log_icon = SmartIcon('chat', color='yellow')

        patch_icon = SmartIcon('patch', color='yellow')

        self.constraint_msh_grp_check_box = QCheckBox()
        self.constraint_msh_grp_check_box.setToolTip('Constrain msh_grp')

        self.refresh_btn = SmartButton(icon=refresh_icon, label=None)
        self.fit_view_btn = SmartButton(icon=fit_icon, label=None)
        self.set_background_btn = SmartButton(icon=image_icon, label=None)
        self.select_additional_anims_btn = SmartButton(icon=select_icon,
                                                       label=None)
        self.show_log_btn = SmartButton(icon=show_log_icon, label=None)

        self.mirror_direction_radio_button_layout = (
            _MirrorDirectionRadioButtonLayout())

    @property
    def controller(self):
        return self._controller

    def set_controller(self, ctrl):
        self._controller = ctrl
        subscribes = {
            self.refresh_btn: ctrl.update_current_asset_display,
            self.fit_view_btn: ctrl.fit_view,
            self.set_background_btn: ctrl.set_background_path,
            self.select_additional_anims_btn: ctrl.select_additional_anims,
            self.show_log_btn: ctrl.show_progress_dialog,
        }
        for smart_button, callback in subscribes.items():
            smart_button.subscribe(callback)

        self.constraint_msh_grp_check_box.stateChanged.connect(
                ctrl.set_constraint_msh_grp_state)
        self.constraint_msh_grp_check_box.setChecked(False)

        self.mirror_direction_radio_button_layout.set_controller(ctrl)

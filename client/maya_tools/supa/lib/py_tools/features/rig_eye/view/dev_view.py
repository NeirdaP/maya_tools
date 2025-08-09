"""Animation Ui Module."""
from qtpy.QtWidgets import QGridLayout

from maya_tools.supa.lib.py_tools.features.rig_eye.view.rig_view import EyeRigDialog
from smks_core.src.qt.widgets.buttons.smart_button import SmartButton
from smks_core.src.qt.widgets.icons.smart_icon import SmartIcon


class EyeDevDialog(EyeRigDialog):
    """Animation UI."""

    # Make this unique enough if using it to clear previous instance!
    ui_name = 'Eye Dev Dialog'

    #  __   __   __   __   ___  __  ___    ___  __
    # |__) |__) /  \ |__) |__  |__)  |  | |__  /__`
    # |    |  \ \__/ |    |___ |  \  |  | |___ .__/

    #  __   __        __  ___  __        __  ___  __   __
    # /  ` /  \ |\ | /__`  |  |__) |  | /  `  |  /  \ |__)
    # \__, \__/ | \| .__/  |  |  \ \__/ \__,  |  \__/ |  \
    def __init__(self, controller, parent=None):
        super().__init__(controller, parent=parent)

        grid_layout = QGridLayout()
        settings = [
            # ('check', self._check_naming_convention, 0, 0),
            # ('set_value', self._set_current_eye_loc, 1, 1),
            # ('set_value', self.update_core_model, 2, 0),
            # ('set_value', self.set_current_model_from_current_eye_loc, 2, 1),
            # ('print', self._print_current_model, 3, 0),
            # ('print', self._print_current_eye_loc_model, 3, 1),
            # ('export', self._export_current_model, 4, 0),
            # ('export', self._export_stored_model, 4, 1),
            # ('compare', self.compare_models, 5, 0),
        ]
        for icon_name, callback, row, column in settings:
            grid_layout.addWidget(SmartButton(callback,
                                              icon=SmartIcon(icon_name)),
                                  row, column)

        self.main_layout.addLayout(grid_layout)

    #  __   __              ___  ___           ___ ___       __   __   __
    # |__) |__) | \  /  /\   |  |__      |\/| |__   |  |__| /  \ |  \ /__`
    # |    |  \ |  \/  /~~\  |  |___     |  | |___  |  |  | \__/ |__/ .__/
    # @decorators.notify_user
    # def _check_naming_convention(self):
    #     self.controller.check_naming_convention()

    # @decorators.notify_user
    # def _set_current_eye_loc(self):
    #     """
    #     Set selected eye locator from selection
    #     """
    #     self.controller.update_current_eye_loc()

    # @decorators.notify_user
    # def _print_current_eye_loc_model(self):
    #     """
    #     Print models stored in selected eye locator
    #     """
    #     self.controller.print_current_eye_loc_model()

    # @decorators.notify_user
    # def _print_current_model(self):
    #     """
    #     Print Current models
    #     """
    #     self.controller.print_current_model()

    # @decorators.notify_user
    # def _export_current_model(self):
    #     """
    #     Export Current models
    #     """
    #     self.controller.export_current_model()

    # @decorators.notify_user
    # def _export_stored_model(self):
    #     """
    #     Export Stored models from selected eye locator
    #     """
    #     self.controller.export_stored_model()

    # @decorators.notify_user
    # def update_core_model(self):
    #     """
    #     Update eye_loc models from current_model
    #     """
    #     self.controller.update_core_model()

    # @decorators.notify_user
    # def set_current_model_from_current_eye_loc(self):
    #     """
    #     Set Current models from selected eye locaor
    #     """
    #     self.controller._set_current_model_from_current_eye_loc()

    # @decorators.notify_user
    # def compare_models(self):
    #     self.controller.compare_models()

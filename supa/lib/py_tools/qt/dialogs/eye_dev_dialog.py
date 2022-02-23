"""Animation Ui Module."""
from qtpy import QtWidgets
from smks_core.logging import LOGGER
from supa.lib.py_tools.qt import decorators
from supa.lib.py_tools.qt import smart_widgets as sw
from . import eye_rig_dialog


class EyeDevDialog(eye_rig_dialog.EyeRigDialog):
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
        super(EyeDevDialog, self).__init__(controller, parent=parent)

        grid_layout = QtWidgets.QGridLayout()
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
            grid_layout.addWidget(
                sw.SmartButton(callback, icon=sw.SmartIcon(icon_name)),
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
    #     Print model stored in selected eye locator
    #     """
    #     self.controller.print_current_eye_loc_model()

    # @decorators.notify_user
    # def _print_current_model(self):
    #     """
    #     Print Current model
    #     """
    #     self.controller.print_current_model()

    # @decorators.notify_user
    # def _export_current_model(self):
    #     """
    #     Export Current model
    #     """
    #     self.controller.export_current_model()

    # @decorators.notify_user
    # def _export_stored_model(self):
    #     """
    #     Export Stored model from selected eye locator
    #     """
    #     self.controller.export_stored_model()

    # @decorators.notify_user
    # def update_core_model(self):
    #     """
    #     Update eye_loc model from current_model
    #     """
    #     self.controller.update_core_model()

    # @decorators.notify_user
    # def set_current_model_from_current_eye_loc(self):
    #     """
    #     Set Current model from selected eye locaor
    #     """
    #     self.controller._set_current_model_from_current_eye_loc()

    # @decorators.notify_user
    # def compare_models(self):
    #     self.controller.compare_models()

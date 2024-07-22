import pprint

from smks_core.logging import LOGGER

from smks_core.maya.rigging.curve_tools import build_curve
from smks_core.maya.rigging.script_curve import get_curve_script
from smks_core.maya.rigging.shapes.presets.controller import (
    ShapePresetController)
from smks_core.maya.rigging.shapes.presets.exceptions import (
    ShapeNameAlreadyExistsError)
from smks_core.maya.controllers.scene_controller import MayaSceneController
from smks_core.python.properties import model_property

from supa.lib.py_tools.qt.dialogs.confirm_dialog import ConfirmDialog
from supa.lib.py_tools.qt.input_dialogs.name_input_dialog import \
    NameInputDialog


class ShapeToolsController(MayaSceneController):
    def __init__(self, view, model):
        super().__init__()
        self._view = view
        self._model = model
        self.shape_preset_controller = ShapePresetController()

    curve_scripts = model_property('curve_scripts', None)

    @property
    def view(self):
        return self._view

    @property
    def model(self):
        return self._model

    def set_controller(self):
        self.view.set_controller(self)

    def show_view(self):
        self.view.show()

    def script_selected_curve(self):
        selected_item = self.selected_item
        self.curve_scripts = get_curve_script(selected_item)
        LOGGER.debug(f'self.curve_scripts: {self.curve_scripts} '
                     f'(type: {type(self.curve_scripts)})')

        if self.curve_scripts:
            pprint.pprint(self.curve_scripts)

    def store_curve_script(self):
        name_dialog = NameInputDialog(parent=self)
        store_curve_script = self.shape_preset_controller.store_curve_script
        if name_dialog.exec_():
            shape_name = name_dialog.textValue()
            try:
                message = store_curve_script(shape_name, self.curve_scripts)
                self.display_hud_message(message)
            except ShapeNameAlreadyExistsError as e:
                override_dialog = ConfirmDialog(f'{e} '
                                                f'Do you want to override it?')
                if override_dialog.exec_():
                    message = store_curve_script(shape_name,
                                                 self.curve_scripts,
                                                 override=True)
                else:
                    message = 'Cancelled by user.'
        else:
            message = 'Cancelled by user.'
        self.display_hud_message(message)


    def create_curve_from_script(self):
        build_curve(self.curve_scripts)

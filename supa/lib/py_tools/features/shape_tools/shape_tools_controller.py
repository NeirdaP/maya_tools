import pprint

from smks_core.logging import LOGGER

from smks_core.maya.rigging.curve_tools import build_curve
from smks_core.maya.rigging.script_curve import get_curve_script
from smks_core.maya.rigging.shapes_lib import (clashing_shape_definition,
                                               update_shapes_lib, )
from smks_core.shared_controllers.maya_scene_controller import (
    MayaSceneController)
from smks_core.utils.python.properties import model_property

from supa.lib.py_tools.qt.smart_dialogs import ConfirmDialog
from supa.lib.py_tools.qt.input_dialogs.bank import NameInputDialog


class ShapeToolsController(MayaSceneController):
    def __init__(self, view, model):
        super(ShapeToolsController, self).__init__()
        self._view = view
        self._model = model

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
        if name_dialog.exec_():
            shape_name = name_dialog.textValue()
            update = True
            if clashing_shape_definition(shape_name):
                update = False
                override_dialog = ConfirmDialog(
                    f'A shape named {shape_name} has already been declared into'
                    ' shapes_lib. Do you want to override it?')
                if override_dialog.exec_():
                    update = True

            if update:
                update_shapes_lib(shape_name, self.curve_scripts)
                self.display_hud_message(f'A New curve scripts named '
                                         f'{shape_name} has been added to the '
                                         f'ShapePresets.')

    def create_curve_from_script(self):
        build_curve(self.curve_scripts)

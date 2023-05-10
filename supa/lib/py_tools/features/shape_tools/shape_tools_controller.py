import pprint

from smks_core.logging import LOGGER

from smks_core.rigging import script_curve
from smks_core.rigging import shapes_lib
from smks_core.rigging import curve_tools
from smks_core.rigging.curve_tools import build_curve
from smks_core.shared_controllers.maya_scene_controller import \
    MayaSceneController
from smks_core.utils.python.properties import model_property

from smks_core.utils.maya.exceptions import SelectionError

from supa.lib.py_tools.qt import smart_dialogs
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
        self.curve_scripts = script_curve.get_curve_script(selected_item)
        LOGGER.debug(f'self.curve_scripts: {self.curve_scripts} '
                     f'(type: {type(self.curve_scripts)})')

        if self.curve_scripts:
            pprint.pprint(self.curve_scripts)

    def store_curve_script(self):
        name_dialog = NameInputDialog(parent=self)
        if name_dialog.exec_():
            shape_name = name_dialog.textValue()
            update = True
            if shapes_lib.clashing_shape_definition(shape_name):
                update = False
                override_dialog = smart_dialogs.ConfirmDialog(
                    f'A shape named {shape_name} has already been declared into'
                    ' shapes_lib. Do you want to override it?')
                if override_dialog.exec_():
                    update = True

            if update:
                shapes_lib.update_shapes_lib(shape_name, self.curve_scripts)
                self.dispatch(
                    'New Curve Script Stored',
                    f'A New curve scripts named {shape_name} has been added')

    def create_curve_from_script(self):
        build_curve(self.curve_scripts)

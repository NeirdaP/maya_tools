import pprint
from typing import List, Dict, Any

from smks_core.src.logging.singletons import LOGGER
from smks_core.src.maya.facades.maya_view_facade import MayaViewFacade
from smks_core.src.maya.facades.maya_selection_order_facade import MayaSelectionOrderFacade
from smks_core.src.maya.nodes.dag.shapes.presets.facade import (
    ShapePresetFacade)
from smks_core.src.maya.nodes.dag.shapes.presets.exceptions import (
    ShapeNameAlreadyExistsError)

from smks_core.src.maya.nodes.utils import build_curve
from smks_core.src.maya.rigging.script_curve import get_curve_script
from smks_core.src.python.object_types import check_type

from smks_core.src.qt.dialogs.confirm_dialog import RoundedConfirmDialog
from smks_core.src.qt.dialogs.input_dialogs.name_input_dialog import (
    NameInputDialog)


class ShapeToolsController(MayaSelectionOrderFacade):
    @staticmethod
    def init_model_attribute(model: object, attribute_name: str):
        if not hasattr(model, attribute_name):
            model.__dict__[attribute_name] = None

    def __init__(self, view, model):
        super().__init__()
        self._view = view
        self._model = model
        self._maya_view = MayaViewFacade()
        self.shape_preset_controller = ShapePresetFacade()

        self.init_model_attribute(self.model, 'curve_script')

    @property
    def view(self):
        return self._view

    @property
    def model(self):
        return self._model

    @property
    def curve_script(self) -> Dict[str, List[Dict[str, Any]]]:
        return self.model.curve_script

    @curve_script.setter
    def curve_script(self, dict_list: Dict[str, List[Dict[str, Any]]]):
        check_type(dict_list, dict, 'dict_list')
        # print_dict(dict_list, 'dict_list')
        curve_names = list(dict_list.keys())
        shape_dict_lists = list(dict_list.values())
        check_type(curve_names[0], str, 'curve_name')
        check_type(shape_dict_lists[0], list, 'shape_dict_list')
        self.model.curve_script = dict_list

    def set_controller(self):
        self.view.set_controller(self)

    def show_view(self):
        self.view.show()

    def script_selected_curve(self):
        selected_item = self.selected_item
        curve_script = get_curve_script(selected_item)

        self.curve_script = {'curve_script': curve_script}
        LOGGER.debug(f'self.curve_scripts: {self.curve_script} '
                     f'(type: {type(self.curve_script)})')

        if self.curve_script:
            pprint.pprint(self.curve_script)

    def store_curve_script(self):
        shape_data = self.curve_script.values()  # ignore name
        name_dialog = NameInputDialog(parent=self)
        store_curve_script = self.shape_preset_controller.store_curve_script
        if name_dialog.exec_():
            shape_name = name_dialog.textValue()
            try:
                message = store_curve_script(shape_name, shape_data)
                self._maya_view.display_hud_message(message)
            except ShapeNameAlreadyExistsError as e:
                override_dialog = RoundedConfirmDialog(f'{e} '
                                                f'Do you want to override it?')
                if override_dialog.exec_():
                    message = store_curve_script(shape_name,
                                                 self.curve_script,
                                                 override=True)
                else:
                    message = 'Cancelled by user.'
        else:
            message = 'Cancelled by user.'
        self.display_hud_message(message)


    def create_curve_from_script(self):
        build_curve(self.curve_script)

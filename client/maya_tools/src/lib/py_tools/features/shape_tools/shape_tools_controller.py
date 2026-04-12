import pprint
from typing import List, Dict, Any

from smks_core.src.exceptions import SelectionError
from smks_core.src.pymel.core.build_pymel_dag_node import BuiltPymelDagNode
from smks_core.src.smks_utils.logging import LOGGER
from smks_core.src.maya.core.maya_selection_order_facade import (
    MayaSelectionOrderFacade)
from smks_core.src.maya.ui import MayaViewFacade
from smks_core.src.pymel.core.nodes.dag.shapes.utils import (
    get_items_ghost_shapes)
from smks_core.src.maya.core.nodes.dag.shapes.nurbs_curves.presets.exceptions\
    import ShapeNameAlreadyExistsError
from smks_core.src.maya.core.nodes.dag.shapes.nurbs_curves.presets.utils\
    import store_curve_script

from smks_core.src.pymel.core.utils import build_curve_from_script
from smks_core.src.pymel.core.nodes.selection import (select_items,
                                                      get_selected_items)
from smks_core.src.maya.rigging.script_curve import get_curve_script
from smks_core.src.qt.observer_pattern import connect_signals_to_slots
from smks_core.src.qt.decorators import show_error_dialog

from maya_tools.src.lib.py_tools.features.shape_tools.shape_tools_model import(
    ShapeToolsModel)
from maya_tools.src.lib.py_tools.features.shape_tools.shape_tools_widget\
    import ShapeToolsWidget


class ShapeToolsController(MayaSelectionOrderFacade):
    def __init__(self, view: ShapeToolsWidget, model: ShapeToolsModel):
        super().__init__()
        self._view = view
        self._model = model
        self._maya_view = MayaViewFacade()

        connect_signals_to_slots({
            view.select_ghost_shapes_clicked: self._select_ghost_shapes,
            view.script_selected_curve_clicked: self._script_selected_curve,
            view.store_curve_script_clicked: self._store_curve_script,
            view.create_curve_from_script_clicked:
                self._create_curve_from_script,
        })

    # region Properties
    @property
    def view(self):
        return self._view

    @property
    def model(self):
        return self._model

    @property
    def curve_script(self) -> Dict[str, List[Dict[str, Any]]]:
        return self.model.curve_script

    @property
    def selected_items(self):
        return get_selected_items()

    @property
    def selected_item(self):
        return self.selected_items[0]
    # endregion

    # region Public Methods
    def run(self):
        self.view.show()
    # endregion

    # region Private Methods
    def _script_selected_curve(self):
        selected_item = self.selected_item
        curve_script = get_curve_script(selected_item)

        self.model.set_curve_script({'curve_script': curve_script})
        LOGGER.debug(f'self.curve_scripts: {self.curve_script} '
                     f'(type: {type(self.curve_script)})')

        curve_script = self.curve_script
        if curve_script:
            pprint.pprint(curve_script)
        self.view.update_curve_scripts_line(str(curve_script))

    @show_error_dialog
    def _store_curve_script(self):
        curve_script = self.curve_script
        if not curve_script:
            raise ValueError(f'Expected a curve script, got: {curve_script}')
        shape_data = list(self.curve_script.values())[0]  # ignore name
        shape_name = self.view.get_name_from_user()
        message = 'Unable to store curve script.'
        try:
            message = store_curve_script(shape_name, shape_data)
        except ShapeNameAlreadyExistsError as e:
            override = self.view.confirm_override(e)
            message = store_curve_script(shape_name, shape_data,
                                         override=override)
        finally:
            self._maya_view.display_hud_message(message)

    def _create_curve_from_script(self) -> BuiltPymelDagNode:
        return build_curve_from_script(self.curve_script)

    def _select_ghost_shapes(self):
        selected_items = self.selected_items
        if not selected_items:
            raise SelectionError('Please select items')
        ghost_shapes = get_items_ghost_shapes(selected_items)
        amount = len(ghost_shapes)
        LOGGER.info(f'Found {amount} ghost shapes.')
        if ghost_shapes:
            LOGGER.info(f'Selecting the {amount} found ghost shapes.')
            select_items(ghost_shapes)
    # endregion

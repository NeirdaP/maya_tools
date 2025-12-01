from smks_core.src.smks_utils.logging.utils import get_
from smks_core.src.smks_utils.logging import LOGGER
from smks_core.src.maya.decorators import undoable
from smks_core.src.pymel.ui.rigging_facade import MayaRiggingFacade
from smks_core.src.maya.naming_conventions.naming_convention_controller import (
    NamingConventionController)
from smks_core.src.pymel.core.utils import update_with_nurbs
from smks_core.src.maya.core.nodes.xforms.joints.joints import set_draw_style
from smks_core.src.pymel.core.nodes.selection import (get_selected_edges,
                                            get_selected_transforms,
                                            get_selected_items,
                                            get_selected_joints, select_items)
from smks_core.src.pymel.core.rivet_utils import (create_rivet,
                                                  link_to_rivet_on_plane)
from smks_core.src.pymel.core.riveted_controllers import (
    create_riveted_controllers)
from smks_core.src.pymel.core.nodes.dag.utils import snap_items
from smks_core.src.pipe import retrieve_root_data_directory_from_pipe
from smks_core.src.qt.decorators import show_error_dialog
from smks_core.src.qt.dialogs.input_dialogs.name_input_dialog import (
    NameInputDialog)
from maya_tools.src.lib.py_tools.features.rigging_dialog.controller.\
    model_controller import ModelController


class RigBuilderController(ModelController):
    def __init__(self, model):
        super().__init__(model)

        self._naming_convention_controller = NamingConventionController(model)
        self._rigging_controller = MayaRiggingFacade()

        self.confirm_dialog = None
        self._view = None


    # region Properties
    @property
    def naming_convention_controller(self) -> NamingConventionController:
        return self._naming_convention_controller

    @property
    def ui_naming_convention(self):
        return self.naming_convention_controller.ui_naming_convention

    @property
    def rigging_controller(self) -> MayaRiggingFacade:
        return self._rigging_controller

    @property
    def view(self):
        return self._view

    @property
    def asset_data_directory(self):
        return retrieve_root_data_directory_from_pipe()
    # endregion

    def create_rivet(self):
        """Create an item that will stick between two given edges."""
        self.model.set_edges(get_selected_edges())
        LOGGER.debug(f'{get_(1)}self.edges: {self.edges}')
        LOGGER.debug(f'{get_(1)}self.item_ref_position: '
                     f'{self.ref_position_item}')
        LOGGER.debug(f'{get_(1)}self.shape_type: {self.shape_type}')

        name_dialog = NameInputDialog(parent=self.view)
        if not name_dialog.exec_():
            raise RuntimeError('Aborted by user.')
        LOGGER.debug('Creating rivet...')
        LOGGER.debug(f'{self.ref_position_item_name=}')
        create_rivet(edges=self.edges,
                     transform_type=self.transform_type,
                     shape_type=self.shape_type,
                     shape_preset=self.shape_preset,
                     shape_direction=self.aim_axis,
                     ref_position_item=self.ref_position_item_name,
                     check_twist=self.check_twist,
                     name=name_dialog.textValue(),
                     delete_tmp_curves=self.delete_tmp_curves,
                     rivet_suffix=self.rivet_suffix)

    def create_riveted_controller(self):
        """
        Riveted Controller.

        Create a simple hierarchy (with an optional cancel null) that will
        stick between two given edges.
        """
        self.model.set_edges(get_selected_edges())
        LOGGER.debug('Creating riveted controller...')
        name_dialog = NameInputDialog(parent=self.view)

        if not name_dialog.exec_():
            raise RuntimeError('Aborted by user.')
        create_riveted_controllers(edges=self.edges,
                                   transform_type=self.transform_type,
                                   shape_type=self.shape_type,
                                   shape_preset=self.shape_preset,
                                   shape_direction=self.aim_axis,
                                   ref_position_item=self.ref_position_item_name,
                                   core_name=name_dialog.textValue(),
                                   cancel_null=self.cancel_null)

    def link_to_rivet_on_plane(self):
        """
        Parent selected transforms to rivets on plane.
        Returns:

        """
        xforms = [str(_) for _ in get_selected_transforms()]
        return link_to_rivet_on_plane(self.aim_axis, xforms,
                                      self.model.rig_mode)

    def snap_items(self):
        selected = get_selected_items()
        targets = self.snap_targets
        assert selected, (f'Expected at least one selected item got: '
                          f'{selected}.')
        assert targets, f'Expected at least one snap_target, got: {targets}.'
        snap_items(items_to_snap=selected, target_items=targets)

    @staticmethod
    def set_draw_style(index):
        """Set Selected Joints' Draw Style."""
        LOGGER.debug(f'index: {index}')
        set_draw_style(get_selected_joints(), index)

    @show_error_dialog
    @undoable
    def update_shape_from_shape_preset(self):
        """Use selected shape preset to update selected transforms' shape."""
        selected_items = get_selected_items()
        results = update_with_nurbs(
            selected_items,
            replace=self.replace_shape,
            naming_convention=self.ui_naming_convention,
            scale=self.scale_vec,
            shape_direction=self.aim_axis,
            shape_preset=self.shape_preset
        )
        select_items(selected_items, replace=True)
        return results

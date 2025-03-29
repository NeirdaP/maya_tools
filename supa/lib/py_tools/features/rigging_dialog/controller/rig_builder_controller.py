from smks_core.src.logging import LOGGER, SPACE, get_
from smks_core.src.maya.decorators import undoable
from smks_core.src.maya.facades.rigging_facade import (MayaRiggingFacade)
from smks_core.src.maya.naming_conventions.naming_convention_controller import (
    NamingConventionController)
from smks_core.src.maya.nodes.create import update_with_nurbs
from smks_core.src.maya.nodes.naming.utils import filter_name
from smks_core.src.maya.nodes.dag.shapes.colors.utils import set_color
from smks_core.src.maya.nodes.xforms.joints.joints import set_draw_style
from smks_core.src.maya.rigging.create_placed_item import create_placed_items
from smks_core.src.maya.rigging.display import set_auto_color
from smks_core.src.maya.rigging.rivet import create_rivet
from smks_core.src.maya.rigging.rivet_on_plane import parent_to_rivet_on_plane
from smks_core.src.maya.rigging.riveted_controllers import (
    create_riveted_controllers)
from smks_core.src.maya.rigging.utils import rig_items
from smks_core.src.maya.rigging.xforms import snap_items
from smks_core.src.maya.selection.pymel import (select_items,
                                                get_selected_items,
                                                get_selected_transforms,
                                                get_selected_joints,
                                                get_selected_edges)
from smks_core.src.pipe.directories import get_asset_data_directory
from smks_core.src.qt.decorators import show_error_dialog
from smks_core.src.qt.dialogs.input_dialogs.name_input_dialog import (
    NameInputDialog)
from supa.lib.py_tools.features.rigging_dialog.controller.model_controller\
    import ModelController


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
        return get_asset_data_directory()
    # endregion

    def create_rivet(self):
        """Create an item that will stick between two given edges."""
        self.set_edges(get_selected_edges())
        LOGGER.debug(f'{get_(1)}self.edges: {self.edges}')
        LOGGER.debug(f'{get_(1)}self.item_ref_position: '
                     f'{self.item_ref_position}')

        name_dialog = NameInputDialog(parent=self)
        if not name_dialog.exec_():
            raise RuntimeError('Aborted by user.')
        LOGGER.debug('Creating rivet...')
        create_rivet(edges=self.edges, transform_type=self.transform_type,
                     shape_type=self.shape_type,
                     shape_preset=self.shape_preset,
                     shape_direction=self.aim_axis,
                     item_ref_position=self.item_ref_position,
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
        self.set_edges(get_selected_edges())
        LOGGER.debug('Creating riveted controller...')
        name_dialog = NameInputDialog(parent=self)

        if not name_dialog.exec_():
            raise RuntimeError('Aborted by user.')
        create_riveted_controllers(edges=self.edges,
                                   transform_type=self.transform_type,
                                   shape_type=self.shape_type,
                                   shape_preset=self.shape_preset,
                                   shape_direction=self.aim_axis,
                                   item_ref_position=self.ref_item,
                                   core_name=name_dialog.textValue(),
                                   cancel_null=self.cancel_null)

    def parent_to_rivet_on_plane(self):
        """
        Parent selected transforms to rivets on plane.
        Returns:

        """
        xforms = [str(_) for _ in get_selected_transforms()]
        return parent_to_rivet_on_plane(self.aim_axis, xforms)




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
        LOGGER.debug('index: {}'.format(index))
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

    @staticmethod
    def set_color(color_name):
        LOGGER.info(f'color_name: {color_name}')
        for item in get_selected_transforms():
            set_color(str(item), color_name)

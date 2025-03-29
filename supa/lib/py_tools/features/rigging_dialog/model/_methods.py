from typing import List, Optional

from pymel.core.nodetypes import Transform

from smks_core.src.logging import LOGGER

from smks_core.src.maya.decorators import undoable

from smks_core.src.maya.naming_conventions.enums import NamingConventionName

from smks_core.src.maya.nodes.create import update_with_nurbs
from smks_core.src.maya.nodes.deformers.tools import MirrorFfd
from smks_core.src.maya.nodes.dag.shapes.enums import MayaShapeType
from smks_core.src.maya.nodes.dag.shapes.presets.enums import ShapePreset
from smks_core.src.maya.nodes.xforms.enums import MayaXform
from smks_core.src.maya.rigging.enums import RigModeName
from smks_core.src.maya.rigging.orient import reorient_items
from smks_core.src.maya.rigging.rig_ffd import rig_ffd
from smks_core.src.maya.rigging.rig_ik_chain import create_ik_chain_from_curve

from smks_core.src.maya.rigging.smart_create import smart_create_items, Mode
from smks_core.src.maya.rigging.update_item_shape import update_items_shape
from smks_core.src.maya.rigging.utils import rig_items, rig_curve

from smks_core.src.python.maths.vectors.data_formats import Vector3
from smks_core.src.python.object_types import check_type

from supa.lib.py_tools.features.rigging_dialog.model._properties import (
    _RiggingDialogModelProperties)


class _RiggingDialogModelMethods(_RiggingDialogModelProperties):

    def __init__(self):
        super().__init__()

    def set_transform_type(self, transform_type: Optional[MayaXform]):
        self._transform_type = transform_type

    def set_shape_type(self, shape_type: Optional[MayaShapeType]):
        self._shape_type = shape_type

    def set_shape_preset(self, shape_preset: ShapePreset):
        self._shape_preset = shape_preset

    def set_aim_axis(self, aim_axis: Vector3):
        self._aim_axis = aim_axis

    def set_up_axis(self, up_axis: Vector3):
        self._up_axis = up_axis

    def set_rig_mode(self, rig_mode: RigModeName):
        LOGGER.info(f'Setting rig_mode: {rig_mode}')
        check_type(rig_mode, RigModeName)
        LOGGER.info(f'rig_mode: {rig_mode}')
        self._rig_mode = rig_mode

    def set_joints_amount(self, joints_amount: str):
        check_type(joints_amount, str, 'joints_amount')
        self._joints_amount = int(joints_amount)

    def set_ref_item(self, ref_item: str):
        LOGGER.info(f'Setting ref_item: {ref_item}')
        self._item_ref_position = ref_item

    def set_edges(self, edges):
        if not edges:
            raise ValueError(f'Expected edges, got: {edges}')
        if not len(edges) == 2:
            raise ValueError(f'Expected exactly 2 edges, got: {edges}')
        self._edges = edges

    def set_ui_naming_convention_name(
            self, ui_naming_convention_name: NamingConventionName):
        self._ui_naming_convention_name = ui_naming_convention_name

    def set_scale(self, value: float):
        self._scale = -1 if self._auto_scale else value

    def set_auto_scale(self, state: bool):
        self._auto_scale = state

    def set_right_to_left_axis(self, right_to_left_axis: Vector3):
        self._right_to_left_axis = right_to_left_axis

    def set_reverse_axis_combo_box(self, axis: str):
        """
        Unused (To Remove or use later?)
        Args:
            axis:
        """
        if axis == 'X':
            self._shape_scale = (-1, 1, 1)
        elif axis == 'Y':
            self._shape_scale = (1, -1, 1)
        elif axis == 'Z':
            self._shape_scale = (1, 1, -1)
        else:
            self._shape_scale = (1, 1, 1)

    def set_auto_up_axis(self, auto_up_axis: Vector3):
        self._auto_up_axis = auto_up_axis

    def set_replace_shape(self, state):
        self._replace_shape = state

    def set_snap_targets(self, snap_targets: List):
        self._snap_targets = snap_targets

    def set_show_local_axes(self, state):
        self._show_local_axes = state

    def set_auto_parent(self, state):
        self._auto_parent = state

    def set_auto_orient(self, state):
        self._auto_orient = state

    def set_auto_rig(self, state):
        self._auto_rig = state

    def set_auto_color(self, state):
        self._auto_color = state

    def set_auto_skin_ffd(self, value):
        self._auto_skin_ffd = value

    def set_ffd_right_to_left_axis(self, value):
        self._ffd_right_to_left_axis = value

    def create_items(self, mode, items, ref_transforms):
        """
        Triggers a smart items creation depending on selected parameters
        and current selection
        """
        smart_create_items(transform_type=self._transform_type,
                           shape_type=self._shape_type,
                           shape_preset=self._shape_preset,
                           shape_direction=self._aim_axis,
                           ref_transforms=ref_transforms,
                           selected_items=items,
                           mode=mode)

    def create_multiple_items(self,
                              mode: Mode,
                              selected_items: List,
                              ref_transforms: List):
        """
        Triggers a smart items creation depending on selected parameters
        and current selection
        """
        for item in selected_items:
            smart_create_items(transform_type=self._transform_type,
                               shape_type=self._shape_type,
                               shape_preset=self._shape_preset,
                               shape_direction=self._aim_axis,
                               ref_transforms=ref_transforms,
                               selected_items=[item], mode=mode)

    @undoable
    def update_shape_from_shape_preset(self, items):
        """Use selected shape preset to update selected transforms' shape."""
        return update_with_nurbs(items, replace=self._replace_shape,
                                 naming_convention=self.ui_naming_convention,
                                 scale=self.scale_vec,
                                 shape_direction=self._aim_axis,
                                 shape_preset=self._shape_preset)

    @undoable
    def update_shape_with_locator_shape(self, transforms):
        """
        TODO - Fix
        Returns:
        """
        raise NotImplementedError(
            'Please use a different function than deprecated '
            'smks_core.rigging.create.create_items()')
        # ref_shape_item = create.create_items(
        #     transform_type=DEFAULT_TRANSFORM_TYPE,
        #     shape_type='locator',
        #     shape_preset=None,
        #     shape_direction=None,
        # )

        # ref_shape_item = None
        # LOGGER.debug('Created item: {}'.format(ref_shape_item))
        #
        # try:
        #     add_shape_to_items(selected_items, ref_shape_item,
        #                        replace_shape=self.replace_shape)
        #     select_items(selected_items, replace=True)
        # except Exception as e:
        #     traceback.print_exc()
        #     LOGGER.error(e)

    def update_shape_from_last_selected(self, transforms: List):
        """Update Selected items' shapes from the last item's shape."""
        LOGGER.debug('Updating shapes...')

        if not transforms:
            LOGGER.error('Select at least one item first.')
            return False
        items = transforms
        shape_ref_item = transforms[-1]
        if len(transforms) > 1:
            items = transforms[:-1]

        LOGGER.debug(f'items: {items}')
        LOGGER.debug(f'shape_ref_item: {shape_ref_item}')
        update_items_shape(items, shape_ref_item,
                           replace_shape=self._replace_shape,
                           scale=self.scale_vec)

    def update_shape_from_selected_vertices(self):
        """
        Update shape from selected vertices (Selection Order Sensitive).
        TODO - Debug statiblity Issue.
        """
        raise RuntimeError('Temporarily disabled for stability issue.')
        # curve_from_vertices(transform_ref=self.controller_holder.get(),
        #                     components_selection=get_ordered_selected_items(),
        #                     delete_original_shapes=self.replace_shape)

    def rig_transforms(self, transforms):
        """Rig Select transforms."""
        rig_items(transforms,
                  shape_preset=self._shape_preset,
                  add_nulls=True,
                  direction=self._aim_axis,
                  scale=None,
                  rig_mode=self.rig_mode,
                  auto_color=self._auto_color)

    def orient_transforms(self, transforms):
        """
        aim first selected item toward second selected item with an optional
        third item as an up object
        """
        reorient_items(transforms,
                       aim_axis=self._aim_axis,
                       up_axis=self._up_axis,
                       auto_up_axis=self._auto_up_axis)

    @undoable
    def rig_curves(self, curves: List[Transform], base_name: str):
        if not curves:
            raise ValueError(f'Expected curves, got: {curves}')
        LOGGER.info(f'Rigging {len(curves)} curves...')
        for curve in curves:
            rig_curve(curve,
                      shape_preset=self._shape_preset,
                      add_nulls=self._add_nulls,
                      base_name=base_name,
                      direction=self._aim_axis,
                      scale=self._scale,
                      rig_mode=self.rig_mode,
                      auto_color=self._auto_color,
                      naming_convention=self.ui_naming_convention)

    def create_ik_chain_from_curve(self, curves):
        """
        Create Ik Chain From Curve.

        Creates a complete ik spline rig from a single curve,
        using any given amount of joints.
        """
        joints_amount = self._joints_amount
        up_object = self._up_object
        joints_radius = self._joints_radius

        if joints_amount < 1:
            raise ValueError('Please provide a positive amount.')

        if not curves:
            raise ValueError(f'Expected curves, got: {curves}')

        LOGGER.debug(f'creating a {joints_amount} joints chain')
        create_ik_chain_from_curve(int(joints_amount),
                                   curve=curves[0],
                                   up_object=up_object,
                                   radius=joints_radius)

    def mirror_ffd(self, lattices):
        if lattices:
            if not len(lattices) > 1:
                LOGGER.error("Please select at least 2 lattices")
                return False

            source_lattice = lattices[0]
            for dest_lattice in lattices[1:]:
                MirrorFfd(source_lattice, dest_lattice,
                          mirror_axis=self._aim_axis)

    def generate_items_from_ffd(self, ffd, base_name: str):
        created_items = rig_ffd(ffd,
                                axis=self._right_to_left_axis,
                                shape_aspect=self._shape_preset,
                                add_nulls=self._add_nulls,
                                auto_skin=self._auto_skin,
                                auto_rig=self._auto_rig,
                                auto_color=self._auto_color,
                                rig_mode=self._rig_mode,
                                base_name=base_name)
        if not created_items:
            raise RuntimeError('No items created during rig_ffd!')

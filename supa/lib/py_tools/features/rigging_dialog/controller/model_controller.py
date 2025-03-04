from typing import Optional, List

from smks_core.src.logging import LOGGER
from smks_core.src.maya.naming_conventions.enums import NamingConventionName
from smks_core.src.maya.nodes.shapes.enums import MayaShapeType
from smks_core.src.maya.nodes.shapes.presets.enums import ShapePreset
from smks_core.src.maya.nodes.xforms.enums import MayaXform
from smks_core.src.python.maths.vectors.data_formats import Vector3D
from smks_core.src.python.object_types import check_type
from supa.lib.py_tools.features.rigging_dialog.model import Model


class ModelController(object):

    def __init__(self, model: Model):
        super().__init__()
        self._model = model

    @property
    def model(self):
        return self._model

    @property
    def auto_parent(self):
        return self.model.auto_parent

    @property
    def auto_orient(self):
        return self.model.auto_orient

    @property
    def auto_rig(self):
        return self.model.auto_rig

    @property
    def auto_color(self):
        return self.model.auto_color

    @property
    def auto_scale(self):
        return self.model.auto_scale

    @property
    def auto_skin(self):
        return self.model.auto_skin

    @property
    def add_nulls(self):
        return self.model.add_nulls

    @property
    def cancel_null(self):
        return self.model.cancel_null

    @property
    def show_local_axes(self):
        return self.model.show_local_axes

    @property
    def replace_shape(self):
        return self.model.replace_shape

    @property
    def check_twist(self):
        return self.model.check_twist

    @property
    def delete_tmp_curves(self):
        return self.model.delete_tmp_curves

    @property
    def mirror_plane_index(self):
        return self.model.mirror_plane_index

    @property
    def joints_amount(self):
        return self.model.joints_amount

    @property
    def joints_radius(self):
        return self.model.joints_radius

    @property
    def up_object(self):
        return self.model.up_object

    @property
    def scale(self):
        return self.model.scale

    @property
    def aim_axis(self):
        return self.model.aim_axis

    @property
    def up_axis(self):
        return self.model.up_axis

    @property
    def auto_up_axis(self):
        return self.model.auto_up_axis

    @property
    def right_to_left_axis(self):
        return self.model.right_to_left_axis

    @property
    def edges(self):
        return self.model.edges

    @property
    def ref_item(self):
        return self.model.ref_item

    @property
    def scale_vec(self):
        return self.model.scale_vec

    @property
    def shape_type(self):
        return self.model.shape_type

    @property
    def shape_preset(self):
        return self.model.shape_preset

    @property
    def shape_scale(self):
        return self.model.shape_scale

    @property
    def transform_type(self):
        return self.model.transform_type

    @property
    def item_ref_position(self):
        return self.model.item_ref_position

    @property
    def rivet_suffix(self):
        return self.model.rivet_suffix

    @property
    def rig_mode(self):
        return self.model.rig_mode

    @property
    def ui_naming_convention_name(self):
        return self.model.ui_naming_convention_name

    @property
    def center_selection_seq(self):
        return self.model.center_selection_seq

    @property
    def ups_selection_seq(self):
        return self.model.ups_selection_seq

    @property
    def snap_targets(self):
        return self.model.snap_targets

    def set_transform_type(self, transform_type: Optional[MayaXform]):
        self.model.transform_type = transform_type

    def set_shape_type(self, shape_type: Optional[MayaShapeType]):
        self.model.shape_type = shape_type

    def set_shape_preset(self, shape_preset: ShapePreset):
        self.model.shape_preset = shape_preset

    def set_aim_axis(self, aim_axis: Vector3D):
        self.model.aim_axis = aim_axis

    def set_up_axis(self, up_axis: Vector3D):
        self.model.up_axis = up_axis

    def set_rig_mode(self, rig_mode: str):
        LOGGER.info(f'Setting rig_mode: {rig_mode}')
        self.model.rig_mode = rig_mode

    def set_joints_amount(self, joints_amount: str):
        check_type(joints_amount, str, 'joints_amount')
        self.model.joints_amount = int(joints_amount)

    def set_ref_item(self, ref_item: str):
        LOGGER.info(f'ref_item: {ref_item}')
        self.model.item_ref_position = ref_item

    def set_edges(self, edges):
        if not edges:
            raise ValueError(f'Expected edges, got: {edges}')
        if not len(edges) == 2:
            raise ValueError(f'Expected exactly 2 edges, got: {edges}')
        self.model.edges = edges

    def set_ui_naming_convention_name(
            self, ui_naming_convention_name: NamingConventionName):
        self.model.ui_naming_convention_name = ui_naming_convention_name

    def set_scale(self, value: float):
        self.model.scale = -1 if self.auto_scale else value

    def set_auto_scale(self, state: bool):
        self.model.auto_scale = state

    def set_right_to_left_axis(self, right_to_left_axis: Vector3D):
        self.model.right_to_left_axis = right_to_left_axis

    def set_reverse_axis_combo_box(self, axis: str):
        """
        Unused (To Remove or use later?)
        Args:
            axis:
        """
        if axis == 'X':
            self.model.shape_scale = (-1, 1, 1)
        elif axis == 'Y':
            self.model.shape_scale = (1, -1, 1)
        elif axis == 'Z':
            self.model.shape_scale = (1, 1, -1)
        else:
            self.model.shape_scale = (1, 1, 1)

    def set_auto_up_axis(self, auto_up_axis: Vector3D):
        self.model.auto_up_axis = auto_up_axis

    def set_replace_shape(self, state):
        self.model.replace_shape = state

    def set_snap_targets(self, snap_targets: List):
        self.model.snap_targets = snap_targets

    def set_show_local_axes(self, state):
        self.model.show_local_axes = state

    def set_auto_parent(self, state):
        self.model.auto_parent = state

    def set_auto_orient(self, state):
        self.model.auto_orient = state

    def set_auto_rig(self, state):
        self.model.auto_rig = state

    def set_auto_color(self, state):
        self.model.auto_color = state

    def set_auto_skin_ffd(self, value):
        self.model.auto_skin_ffd = value

    def set_ffd_right_to_left_axis(self, value):
        self.model.ffd_right_to_left_axis = value


from typing import List

from smks_core.src.logging import LOGGER
from smks_core.src.maya.naming_conventions.enums import NamingConventionName
from smks_core.src.maya.nodes.shapes.enums import MayaShapeType
from smks_core.src.maya.nodes.shapes.presets.enums import ShapePreset
from smks_core.src.maya.nodes.xforms.enums import MayaXform
from smks_core.src.maya.rigging.enums import RigModeName
from smks_core.src.python.maths.vectors.data_formats import Vector3D
from smks_core.src.python.object_types import check_type


class Model(object):

    def __init__(self):
        super().__init__()
        self.auto_parent: bool = True
        self.auto_orient: bool = True
        self.auto_rig: bool = True
        self.auto_color: bool = True
        self.auto_scale: bool = True
        self.auto_skin: bool = True
        self.add_nulls: bool = True
        self.cancel_null: bool = False
        self.show_local_axes: bool = True
        self.replace_shape: bool = True
        # rivet settings
        self.check_twist: bool = True
        self.delete_tmp_curves: bool = True

        self.mirror_plane_index: int = 0
        self.joints_amount: int = 0

        self.scale: float = 1.0
        self.joints_radius: float = 1.0

        self.aim_axis: Vector3D = Vector3D(0, 1, 0)
        self.up_axis: Vector3D = Vector3D(0, 0, 1)
        self.mirror_plane: Vector3D = Vector3D(0, 0, 0)
        self.auto_up_axis: Vector3D = Vector3D(0, 0, 1)
        self.right_to_left_axis: Vector3D = Vector3D(1, 0, 0)
        self.shape_scale: Vector3D = Vector3D(1, 1, 1)

        self.transform_type: MayaXform = MayaXform.TRANSFORM
        self.shape_type: MayaShapeType = None
        self.shape_preset: ShapePreset = ShapePreset.CIRCLE

        self._rig_mode: RigModeName = RigModeName.HIERARCHY
        self.rivet_suffix: str = 'rivet'
        self.base_name: str = ''
        self.item_ref_position: str = None
        self.ref_item: str = None
        self.up_object: str = None

        self.ui_naming_convention_name: NamingConventionName = (
            NamingConventionName.SUPAMONKS)

        self.center_selection_seq: List = []
        self.ups_selection_seq: List = []
        self.snap_targets: List = []
        self.edges: List = []

    @property
    def rig_mode(self):
        return self._rig_mode

    @rig_mode.setter
    def rig_mode(self, rig_mode: RigModeName):
        check_type(rig_mode, RigModeName)
        LOGGER.info(f'rig_mode: {rig_mode}')
        self._rig_mode = rig_mode

    @property
    def scale_vec(self) -> Vector3D:
        return Vector3D(*(self.scale, ) * 3)

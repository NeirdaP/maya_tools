from pymel.core.nodetypes import Transform

from smks_core.src.maya.models.rigging_dialog_model import RiggingDialogModel


class ModelController(object):

    def __init__(self, model: RiggingDialogModel):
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
        return self.model.auto_show_local_axes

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
        return self.model.ref_position_item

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
    def ref_position_item(self) -> Transform | None:
        return self.model.ref_position_item

    @property
    def ref_position_item_name(self) -> str | None:
        ref_position_item = self.ref_position_item
        if not ref_position_item:
            return None
        return str(self.ref_position_item)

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
        return self.model.items_to_snap




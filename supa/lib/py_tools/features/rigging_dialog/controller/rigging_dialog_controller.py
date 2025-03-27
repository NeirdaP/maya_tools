from smks_core.src.maya.rigging.utils import (
    add_cancel_null_parents_to_selected_transforms,
    add_null_parents_to_selected_transforms)
from smks_core.src.python.observer_pattern import connect_signals_to_slots

from supa.lib.py_tools.features.rigging_dialog.controller.\
    rig_builder_controller import RigBuilderController
from supa.lib.py_tools.features.rigging_dialog.view.rigging_dialog import (
    RiggingDialog)


class RiggingDialogController(RigBuilderController):

    def __init__(self, model, view: RiggingDialog):
        super().__init__(model)
        self._view = view

        self._signal_to_slot_dict = {
            # MenusLayout
            view.transform_type_changed: self.set_transform_type,
            view.shape_type_changed: self.set_shape_type,
            view.shape_preset_changed: self.set_shape_preset,
            view.aim_axis_changed: self.set_aim_axis,
            view.up_axis_changed: self.set_up_axis,
            view.rig_mode_changed: self.set_rig_mode,
            view.naming_convention_changed: self.set_ui_naming_convention_name,

            # ButtonsLayout
            view.create_dag_node_clicked: self.create_items,
            view.create_multiple_dag_nodes_clicked: self.create_multiple_items,

            # ScaleAndMirrorPlaneLayout
            view.set_shapes_color_clicked: self.set_shapes_color,
            view.set_shapes_scale_clicked: self.set_shapes_scale,

            # UpdateShapeWidget
            view.update_shape_from_preset_clicked:
                self.update_shape_from_shape_preset,
            view.update_shape_with_locator_clicked:
                self.update_shape_with_locator_shape,
            view.update_shape_from_last_selected_clicked:
                self.update_shape_from_last_selected,
            view.update_shape_from_vertices_clicked:
                self.update_shape_from_selected_vertices,
            view.select_cvs_clicked: self.select_cvs,
            view.export_shape_data_clicked: self.export_shape_data,
            view.import_shape_data_clicked: self.import_shape_data,
            view.replace_shape_changed: self.set_replace_shape,

            # RigSelectedWidget
            view.rig_selected_transforms_clicked: self.rig_selected_transforms,
            view.orient_selected_items_clicked: self.orient_selected_items,
            view.auto_up_axis_vec_changed: self.set_auto_up_axis,
            view.create_nulls_clicked: add_null_parents_to_selected_transforms,
            view.create_cancel_nulls_clicked:
                add_cancel_null_parents_to_selected_transforms,
            view.add_squash_clicked: self.add_squash,

            # SnapItemsWidget
            view.snap_items_clicked: self.set_snap_targets,

            # DisplayWidget
            view.show_local_axes_changed: self.set_show_local_axes,
            view.auto_parent_changed: self.set_auto_parent,
            view.auto_orient_changed: self.set_auto_orient,
            view.auto_rig_changed: self.set_auto_rig,
            view.auto_color_changed: self.set_auto_color,
            view.show_joint_orient_clicked: self.show_jo,
            view.hide_joint_orient_clicked: self.hide_jo,
            view.show_local_rotation_axes_clicked: self.show_laxis,
            view.hide_local_rotation_axes_clicked: self.hide_laxis,
            view.show_rotate_order_clicked: self.show_ro,
            view.normal_display_clicked: self.set_normal_display,
            view.template_display_clicked: self.set_template_display,
            view.reference_display_clicked: self.set_reference_display,

            # CurveToolsWidget
            view.create_curve_from_rings_clicked: self.create_curve,
            view.create_joints_from_rings_clicked: self.create_joints,
            view.create_curve_and_joints_from_rings_clicked: self.create_both,
            view.rig_curve_clicked: self._rig_curve,

            # GenerateFromCurveWidget
            view.create_chain_from_curve_clicked:
                self._create_ik_chain_from_curve,
            view.create_curve_from_chain_clicked:
                self._create_curve_from_chain,
            view.joints_amount_changed: self.set_joints_amount,

            # GenerateFromFfdWidget
            view.auto_skin_ffd_changed: self.set_auto_skin_ffd,
            view.ffd_right_to_left_axis_changed:
                self.set_ffd_right_to_left_axis,
            view.mirror_ffd_clicked: self.mirror_ffd,
            view.generate_items_from_ffd_clicked: self.generate_items_from_ffd,
        }
        connect_signals_to_slots(self._signal_to_slot_dict)
        view.show()

        view.set_transform_type(model.transform_type)
        view.set_shape_type(model.shape_type)
        view.set_shape_preset(model.shape_preset)
        view.set_aim_axis(model.aim_axis)
        view.set_up_axis(model.up_axis)
        view.set_rig_mode(model.rig_mode)
        view.set_naming_convention(model.ui_naming_convention_name)

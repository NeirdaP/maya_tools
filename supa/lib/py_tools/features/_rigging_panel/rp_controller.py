from smks_core.logging import LOGGER
from smks_core.utils.python.properties import model_property
from smks_core.utils.python.properties import view_property
from smks_core.utils.maya import selection
from smks_core.utils.maya import naming
from smks_core.rigging import smart_create
from smks_core.rigging import shapes as rigging_shapes
from supa.lib.py_tools.qt.input_dialogs.bank import NameInputDialog
from supa.lib.py_tools.qt.dialogs import color_dialog
from supa.lib.py_tools.features.rigging_panel import rp_dialogs
from supa.lib.py_tools.features.rigging_panel import rp_view as view
from smks_core.utils.maya import decorators
from smks_core.rigging import DEFAULT_MAIN_AXIS_INDEX, DEFAULT_UP_AXIS_INDEX
from smks_core.rigging import DEFAULT_SHAPE_TYPE_INDEX
from smks_core.utils.maya.exceptions import SelectionError


class Controller(object):
    @staticmethod
    def _get_creation_mode(selected_items):
        new_dialog = rp_dialogs.SelectionDialog(len(selected_items))
        user_choice = new_dialog.exec_()
        if not user_choice:
            LOGGER.warning('Aborted by user')
            return False
        else:
            return user_choice

    def __init__(self, model):
        super(Controller, self).__init__()
        self.model = model
        self.view = view.View(self)
        self.view.initialize_shape_type(DEFAULT_SHAPE_TYPE_INDEX)
        self.view.initialize_main_axis(DEFAULT_MAIN_AXIS_INDEX)
        self.view.initialize_up_axis(DEFAULT_UP_AXIS_INDEX)
        self.resize_dialog = rp_dialogs.ResizeDialog(self.view)
        self.color_dialog = color_dialog.ColorDialog(self.view)

    # Read Only properties
    default_scale = model_property('default_scale')
    add_controllers_state = model_property(
        'add_controllers_state')
    default_show_local_axis_state = model_property(
        'default_show_local_axis_state', True)
    add_mult_state = model_property('add_mult_state')
    add_nulls_state = model_property('add_nulls_state')
    auto_rig_state = model_property('auto_rig_state')
    auto_skin_state = model_property('auto_skin_state')
    bend_splits = model_property('bend_splits')
    blend_attr_name = model_property('blend_attr_name')
    center_item = model_property('center_item')
    joints_amount = model_property('joints_amount')
    joints_radius = model_property('joints_radius')
    leader_objects = model_property('leader_objects')
    orient_items = model_property('orient_items')
    ref_frame = model_property('ref_frame')
    root_item = model_property('root_item')
    scaled_frame = model_property('scaled_frame')
    up_object = model_property('up_object')
    wheel_blend_ctrl = model_property('wheel_blend_ctrl')
    wheel_radius = model_property('wheel_radius')
    wheel_rot_attr = model_property('wheel_rot_attr')
    wheel_translate_attr = model_property('wheel_translate_attr')
    parent_constraint_state = model_property('parent_constraint_state')
    orient_constraint_state = model_property('orient_constraint_state')
    point_constraint_state = model_property('point_constraint_state')
    scale_constraint_state = model_property('scale_constraint_state')
    world_leader_state = model_property('world_leader_state')
    maintain_offset_state = model_property('maintain_offset_state')
    constrained_objects = model_property('constrained_objects')
    control_object = model_property('control_object')
    leader_items = model_property('leader_items')

    # Read/Write properties
    default_mirror_plane_index = model_property('mirror_plane_index', 0)
    default_parent_items_state = model_property(
        'default_parent_items_state', True)
    default_orient_items_state = model_property(
        'default_orient_items_state', True)


    snap_targets = model_property('snap_targets', [])
    get_value = model_property('get_value', '')
    cancel_null = model_property('cancel_null', False)
    item_ref_position = model_property('item_ref_position', '')

    loops_selection_seq = model_property('loops_selection_seq', [])
    reselect_loop_idx = model_property('reselect_loop_idx', 0)
    ups_selection_seq = model_property('ups_selection_seq', [])
    reselect_up_idx = model_property('reselect_up_idx', 0)

    # base_name = ctrl_property('base_name')
    # transform_type = ctrl_property('transform_type')
    # shape_type = ctrl_property('shape_type')
    # shape_preset = ctrl_property('shape_preset')
    # auto_rig = ctrl_property('auto_rig')
    # naming_convention = ctrl_property('naming_convention')
    # item_type = ctrl_property('item_type')
    # orient = ctrl_property('orient')
    # show_local_axis = ctrl_property('show_local_axis')
    # suffix = ctrl_property('suffix')

    #  ____       _           _   _
    # / ___|  ___| | ___  ___| |_(_) ___  _ __
    # \___ \ / _ \ |/ _ \/ __| __| |/ _ \| '_ \
    #  ___) |  __/ |  __/ (__| |_| | (_) | | | |
    # |____/ \___|_|\___|\___|\__|_|\___/|_| |_|
    @property
    def selected_items(self):
        selected_items = selection.get_selected_items()
        if not selected_items:
            raise SelectionError('Please selected at least one item node.')
        return selected_items

    @property
    def selected_transforms(self):
        selected_transforms = selection.get_selected_transforms()
        if not selected_transforms:
            raise SelectionError('Please selected at least one transform node.')
        return selected_transforms

    @property
    def selected_joints(self):
        selected_joints = selection.get_selected_joints()
        if not selected_joints:
            raise SelectionError('Please selected at least one joint node.')

        return selected_joints

    @property
    def selected_vertices(self):
        selected_vertices = selection.get_selected_vertices()
        if not selected_vertices:
            raise SelectionError('Please select at least one vertex component.')
        return selected_vertices

    # __     ___
    # \ \   / (_) _____      __
    #  \ \ / /| |/ _ \ \ /\ / /
    #   \ V / | |  __/\ V  V /
    #    \_/  |_|\___| \_/\_/
    transform_type = view_property('transform_type')

    # @property
    # def transform_type(self):
    #     return self.view.transform_type

    shape_type = view_property('shape_type')
    # @property
    # def shape_type(self):
    #     return self.view.shape_type

    shape_preset = view_property('shape_preset')
    # @property
    # def shape_preset(self):
    #     return self.view.shape_preset

    @property
    def aim_axis(self):
        return self.view.main_axis

    @property
    def up_axis(self):
        return self.view.up_axis

    @property
    def naming_convention(self):
        return self.view.naming_convention

    @property
    def rig_mode(self):
        return self.view.rig_mode

    @property
    def auto_color(self):
        return self.view.auto_color

    @property
    def auto_item_type(self):
        return self.view.auto_item_type

    @property
    def replace_shape(self):
        return self.view.replace_shape

    @property
    def item_type(self):
        return self.get_item_type()

    @property
    def parent_items(self):
        return self.view.parent_items

    @property
    def show_local_axis(self):
        return self.view.show_local_axis

    @property
    def scale(self):
        return self.view.scale

    @property
    def scale_vec(self):
        return (self.view.scale, ) * 3

    # @property
    # def add_nulls(self):
    #     return self._add_nulls

    # @property
    # def auto_skin(self):
    #     return False

    @property
    def auto_rig(self):
        return False

    @property
    def base_name(self):
        name_dialog = NameInputDialog(
            name=self.get_pre_filled_base_name(), parent=self.view)
        if name_dialog.exec_():
            return name_dialog.textValue()
        raise RuntimeError('Aborted by user.')

    @property
    def optionnal_base_name(self):
        name_dialog = NameInputDialog(
            name='',
            label_text='(optionnal)',
            parent=self.view)
        if name_dialog.exec_():
            return name_dialog.textValue()
        raise RuntimeError('Aborted by user.')

    def get_pre_filled_base_name(self):
        """Get pre filled base name."""
        # Get base_name from first selected item
        base_name = 'new_{}'.format(self.transform_type)
        try:
            if self.selected_transforms:
                base_name = self.selected_transforms[0]
        except Exception as e:
            LOGGER.warning(str(e))
        base_name = naming.filter_name(
            base_name,
            show_namespace=False,
            search_replace={'_msh': '', '_geo': ''})
        return base_name

    def create_items(self):
        """
        Triggers a smart items creation depending on selected parameters
        and current selection
        """
        selected_items = []
        selected_transforms = []
        mode = 0
        try:
            selected_items = self.selected_items
            if selected_items:
                mode = self._get_creation_mode(selected_items)
        except Exception as e:
            LOGGER.warning(str(e))

        try:
            selected_transforms = self.selected_transforms
        except Exception as e:
            LOGGER.warning(str(e))

        smart_create.smart_create_items(
            transform_type=self.transform_type,
            shape_type=self.shape_type,
            shape_preset=self.shape_preset,
            shape_direction=self.aim_axis,
            ref_transforms=selected_transforms,
            selected_items=selected_items,
            mode=mode,
        )

    def create_multiple_items(self):
        """
        Triggers a smart items creation depending on selected paramaters
        and current selection
        """
        mode = 0
        if self.selected_items:
            mode = self._get_creation_mode(self.selected_items)

        for item in self.selected_items:
            smart_create.smart_create_items(
                transform_type=self.transform_type,
                shape_type=self.shape_type,
                shape_preset=self.shape_preset,
                shape_direction=self.aim_axis,
                ref_transforms=self.selected_transforms,
                selected_items=[item],
                mode=mode,
            )

    @decorators.undoable
    def replace_shapes(self):
        selected_items = self.selected_items
        results = rigging_shapes.update_with_nurbs(
            selected_items,
            replace=self.replace_shape,
            naming_convention=self.naming_convention,
            scale=self.scale_vec,
            shape_direction=self.aim_axis,
            shape_preset=self.shape_preset
        )
        selection.select_items(selected_items, replace=True)
        return results

    def insert_parent(
            self,
            # transform_type, shape_type, shape_preset, shape_direction
    ):
        """
        Insert a new parent item of type 'transform_type', as new parent
        of each selected item, and reparent it to the item's previous
        parent.
        """

        LOGGER.debug('-' * 80)
        LOGGER.debug('self.transform_type: {}'.format(self.transform_type))
        LOGGER.debug('self.shape_type: {}'.format(self.shape_type))
        LOGGER.debug('self.shape_preset: {}'.format(self.shape_preset))
        LOGGER.debug('self.main_axis: {}'.format(self.aim_axis))
        LOGGER.debug('-' * 80)

        # matrices, ref_transforms = self.get_matrices_and_ref_transforms()

        raise NotImplementedError('Not Implemented yet')

    @staticmethod
    def ignore_selection():
        # get_ignore_selection_matrices take an argument, let's set an empty
        # list since it's not used
        return smart_create.get_ignore_selection_matrices([])

    @staticmethod
    def create_at_center():
        return smart_create.get_create_at_center_matrices([])

    @staticmethod
    def create_for_each():
        return smart_create.get_create_for_each_matrices([])

    def set_color(self):
        """Set selected items' color."""
        if not self.selected_items:
            raise RuntimeError('Please select items first')

        self.color_dialog.exec_()

    def resize(self):
        """Resize selected items' shape size."""
        self.resize_dialog.show()

    def get_item_type(self):
        if self.transform_type and not self.shape_type:
            return self.transform_type
        elif self.shape_type:
            if self.shape_type == 'nurbsCurve':
                return 'controller'
            else:
                return self.shape_type
        else:
            return None

    def get_item_type_particle(self):
        """
        Return a item_type string depending on current naming convention
        and selected transform and shape types Return 'item' if both types are
        0
        """
        LOGGER.info('Current naming_convention is: {}'.format(
            self.naming_convention))
        LOGGER.info(
            'Looking for item_type {} in naming_convention_item_types...'
            .format(self.get_item_type()))
        try:
            return self.naming_convention.get_item_type_particle(
                self.get_item_type())
        except Exception:
            return ''

    def show(self):
        self.view.show()

    def extend_model(self, model_instance):
        # self.model.extend_model(model_instance)
        for key, value in iter(list(model_instance.__dict__.items())):
            if key not in iter(self.model.__dict__):
                self.model.__dict__[key] = value
                # LOGGER.info('Adding property...')
                # self.key = lambda a=key, b=value : eye_loc_property(a, b)
                # self.key = property(lambda self: eye_loc_property)
                # LOGGER.info('property: {}'.format(property))

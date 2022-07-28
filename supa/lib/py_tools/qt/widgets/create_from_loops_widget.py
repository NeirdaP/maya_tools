"""Create From Loops Ui Module."""
from smks_core.logging import LOGGER, SPACE
from qtpy import QtWidgets
from smks_core.utils.python.properties import ctrl_property
from smks_core.utils.maya import display
from smks_core.utils.maya import maya_qt
from smks_core.utils.maya import selection
from smks_core.rigging import create_placed_item
from smks_core.rigging import rig_tools
from supa.lib.py_tools.qt import combo_boxes
from supa.lib.py_tools.qt import decorators
from supa.lib.py_tools.qt import extendable_model
from supa.lib.py_tools.qt import smart_widgets as sw
from supa.lib.py_tools.qt import utils


class GenerateFromLoopsModel(extendable_model.ExtendableModel):
    """Attributes holder model."""

    def __init__(self):
        """Initialize constructor."""
        super(GenerateFromLoopsModel, self).__init__()


class CreateFromLoopsWidget(QtWidgets.QWidget):
    """Create From Loops."""

    # Read/wright properties
    # default value is defined in this class.
    loops_selection_seq = ctrl_property('loops_selection_seq', [])
    reselect_loop_idx = ctrl_property('reselect_loop_idx', 0)
    ups_selection_seq = ctrl_property('ups_selection_seq', [])
    reselect_up_idx = ctrl_property('reselect_up_idx', 0)
    selected_items = ctrl_property('selected_items')
    # Read Only properties
    default_parent_items = ctrl_property('default_parent_items')
    default_orient_items = ctrl_property('default_orient_items')
    default_show_local_axis = ctrl_property('default_show_local_axis')
    default_mirror_plane_index = ctrl_property('default_mirror_plane_index')
    base_name = ctrl_property('base_name')
    transform_type = ctrl_property('transform_type')
    shape_type = ctrl_property('shape_type')
    shape_preset = ctrl_property('shape_preset')
    auto_rig = ctrl_property('auto_rig')
    naming_convention = ctrl_property('naming_convention')
    item_type = ctrl_property('item_type')
    orient = ctrl_property('orient')
    suffix = ctrl_property('suffix')

    def __init__(self, controller, *args, **kwargs):
        """Initialize Constructor."""
        super(CreateFromLoopsWidget, self).__init__(*args, **kwargs)
        self.controller = controller

        self.setLayout(QtWidgets.QVBoxLayout())

        grid_layout = QtWidgets.QGridLayout()
        layout_settings = (
            (
                'Loop',
                {
                    'buttons':
                    (
                        self._add_loop_selection,
                        self._remove_last_loop_selection,
                        self._reset_loop_selection,
                        self._reselect_loop_selection,
                    ),
                    'lines':
                    (
                        self.loops_selection_seq,
                        self.reselect_loop_idx
                    )
                }
            ),
            (
                'Up',
                {
                    'buttons':
                    (
                        self._add_up_selection,
                        self._remove_last_up_selection,
                        self._reset_up_selection,
                        self._reselect_up_selection,
                    ),
                    'lines':
                    (
                        self.ups_selection_seq,
                        self.reselect_up_idx
                    )
                }
            )
        )
        line_edits = []
        for row, (label_str, settings) in enumerate(layout_settings):
            column = 0
            label = QtWidgets.QLabel(label_str)
            grid_layout.addWidget(label, row, column)
            for callback, column in zip(
                    settings.get('buttons'),
                    (column + 1, column + 2, column + 3, column + 5)
            ):
                key = callback.__name__.split('_')[1]
                icon = sw.SmartIcon(key)
                button = sw.SmartButton(callback, icon, label=False)
                grid_layout.addWidget(button, row, column)

            for variable, column in zip(
                    settings.get('lines'), (column + 4, column + 6)
            ):
                line_edit = QtWidgets.QLineEdit()
                line_edit.setEnabled(False)
                grid_layout.addWidget(line_edit, row, column)
                line_edits.append(line_edit)

        LOGGER.debug(
            'line_edits: {}'.format(
                ['{}- {}'.format(SPACE, _) for _ in line_edits]))

        self.loops_selection_line = line_edits[0]
        self.ups_selection_line = line_edits[2]
        self.reselect_loop_line = line_edits[1]
        self.reselect_up_line = line_edits[3]

        # Option check boxes
        options_layout = QtWidgets.QHBoxLayout()

        settings = (
            ('Parent items', self.default_parent_items),
            ('Orient items', self.default_orient_items),
            ('Show local axis', self.default_show_local_axis),
        )
        check_boxes = []
        for callback, model_var in settings:
            sub_layout = QtWidgets.QHBoxLayout()
            check_box = QtWidgets.QCheckBox()
            check_box.setChecked(model_var)
            check_boxes.append(check_box)
            label = QtWidgets.QLabel(label)
            sub_layout.addWidget(check_box)
            sub_layout.addWidget(label)
            sub_layout.addStretch()
            options_layout.addLayout(sub_layout)
        self.parent_items_cb = check_boxes[0]
        self.orient_items_cb = check_boxes[1]
        self.show_local_axis_cb = check_boxes[2]

        label = QtWidgets.QLabel('Mirror Plane')
        self.mirror_plane_combo_box = combo_boxes.MirrorPlaneComboBox()
        self.mirror_plane_combo_box.currentIndexChanged.connect(
            self._set_mirror_plane)
        self.mirror_plane_combo_box.setCurrentIndex(
            self.default_mirror_plane_index)
        options_layout.addWidget(self.mirror_plane_combo_box)

        # Create Placed Items button ------------------------------------------
        self.generate_items_from_loops_button = sw.SmartButton(
            self._create_from_loops, icon=sw.SmartIcon('loops'))
        # ---------------------------------------------------------------------

        self.layout().addLayout(grid_layout)
        self.layout().addLayout(options_layout)
        self.layout().addWidget(self.generate_items_from_loops_button)
        self.layout().addStretch()

        self._initialize()

    # Local View Properties
    @property
    def mirror_plane(self):
        return self.mirror_plane_combo_box.get()

    @property
    def parent_items(self):
        return self.parent_items_cb.isChecked()

    @property
    def orient_items(self):
        return self.orient_items_cb.isChecked()

    @property
    def show_local_axis(self):
        return self.show_local_axis_cb.isChecked()

    # Private Methods
    def _set_mirror_plane(self, index):
        self.mirror_plane_index = index
        LOGGER.debug('self.mirror_plane_index: {}'.format(
            self.mirror_plane_index))
        LOGGER.debug('self.mirror_plane: {}'.format(self.mirror_plane))

    def _initialize(self):
        self.controller.reselect_loop_idx = 0
        self.controller.reselect_up_idx = 0

        self._update_loops()
        self._update_reselect_loop_line()

        self._update_ups()
        self._update_reselect_up_line()

    # QCheckBoox stateChanged callbacks
    def _orient_items(self, state):
        LOGGER.debug('State changed: {}'.format(state))
        self.orient_items = state
        LOGGER.info('self.controller.orient_items: {}'.format(
            self.orient_items))

    def _parent_items(self, state):
        LOGGER.debug('State changed: {}'.format(state))
        self.controller.parent_items = state
        LOGGER.info('self.controller.parent_items: {}'.format(
            self.controller.parent_items))

    def _show_local_axis(self, state):
        LOGGER.debug('State changed: {}'.format(state))
        self.controller.show_local_axis = state
        LOGGER.debug(
            'self.controller.show_local_axis: {}'.format(
                self.controller.show_local_axis))

    # Center Selection
    def _update_loops(self):
        LOGGER.debug(
            'self.loops_selection_line: {}'.format(self.loops_selection_line))
        self.loops_selection_line.setText(
            str(len(self.controller.loops_selection_seq)))

    @maya_qt.warn_symmetry
    def _add_loop_selection(self):
        """
        Add a new selection group.

        Which center will be the center of the created items.
        """
        self.controller.loops_selection_seq.append(self.selected_items)
        self._update_loops()

    def _update_reselect_loop_line(self):
        self.reselect_loop_line.setText(str(self.controller.reselect_loop_idx + 1))

    def _reselect_loop_selection(self):
        """Reselect each loop selection group from the stored selections."""
        i = self.controller.reselect_loop_idx
        selection.select_items(self.controller.loops_selection_seq[i])
        self._update_reselect_loop_line()
        if i < len(self.controller.loops_selection_seq) - 1:
            self.controller.reselect_loop_idx += 1
        else:
            self.controller.reselect_loop_idx = 0

    def _remove_last_loop_selection(self):
        """Remove last selection group from the stored selections."""
        del self.controller.loops_selection_seq[-1]
        self._update_loops()

    def _reset_loop_selection(self):
        """Reset all previously made selections."""
        self.controller.loops_selection_seq = []
        self._update_loops()

    # Up Selection
    def _update_ups(self):
        LOGGER.debug(
            'self.ups_selection_line: {}'.format(self.ups_selection_line))
        self.ups_selection_line.setText(str(len(self.controller.ups_selection_seq)))

    @maya_qt.warn_symmetry
    def _add_up_selection(self):
        """
        Add a new selection group which center will be the up of the
        created items.
        """
        selected_items = selection.get_selected_items()
        LOGGER.debug(selected_items)
        self.controller.ups_selection_seq.append(selected_items)
        self._update_ups()

    def _update_reselect_up_line(self):
        self.reselect_up_line.setText(str(self.controller.reselect_up_idx + 1))

    def _reselect_up_selection(self):
        """Reselect each up selection group from the stored selections."""
        i = self.controller.reselect_up_idx
        selection.select_items(self.controller.ups_selection_seq[i])
        self._update_reselect_up_line()
        if i < len(self.controller.ups_selection_seq) - 1:
            self.controller.reselect_up_idx += 1
        else:
            self.controller.reselect_up_idx = 0

    def _remove_last_up_selection(self):
        """Remove last selection group from the stored selections."""
        selected_items = selection.get_selected_items()
        LOGGER.debug('selected_items: {}'.format(selected_items))
        del self.controller.ups_selection_seq[-1]
        self._update_ups()

    def _reset_up_selection(self):
        """Reset all previously made selections."""
        self.controller.ups_selection_seq = []
        self._update_ups()

    def _check_inputs(self):
        LOGGER.debug('self.transform_type: {}'.format(self.transform_type))
        if not self.transform_type:
            raise RuntimeError("Please specify a transform_type first")

    @decorators.notify_user
    def _create_from_loops(self):
        """Create multiple items at the loop of each provided selection."""
        self._check_inputs()
        base_name = self.base_name
        LOGGER.debug('base_name: {}'.format(base_name))
        if base_name:
            loops = self.loops_selection_seq
            ups = self.ups_selection_seq
            if len(loops) != len(ups):
                LOGGER.warning('More Centers than Ups provided.')
            max_amount = len(loops)
            if len(ups) > len(loops):
                max_amount = len(ups)

            for i in range(max_amount):
                if i in range(len(loops)):
                    loop = loops[i]
                up = ''
                if ups:
                    if i in range(len(ups)):
                        up = ups[i]
                LOGGER.debug('Center: {} || Up: {}'.format(loop, up))

            placed_items = create_placed_item.create_placed_items(
                items=self.loops_selection_seq,
                transform_type=self.transform_type,
                shape_type=self.shape_type,
                shape_preset=self.shape_preset,
                ups=self.ups_selection_seq,
                orient=self.orient,
                auto_parent=self.parent_items,
                local_axis=self.show_local_axis,
                name=base_name,
                naming_convention=self.naming_convention,
                item_type=self.item_type,
                # suffix=self.suffix,
                mirror_plane=self.mirror_plane)

            LOGGER.debug('self.controller.auto_rig: {}'.format(self.auto_rig))
            if self.auto_rig:
                LOGGER.debug(
                    "{}Auto_rigging {} placed_items...".format(
                        SPACE, len(placed_items)))
                controllers = rig_tools.rig_items(
                    placed_items,
                    shape_preset=self.selected_shape,
                    add_nulls=self.add_nulls,
                    base_name=base_name,
                    direction=self.shape_direction,
                    scale=(1, 1, 1),
                    rig_mode=self.rig_mode)

                LOGGER.debug('controllers:')
                for controller in controllers:
                    LOGGER.debug('{}- {}'.format(SPACE, controller))

                if controllers:
                    if self.auto_color:
                        LOGGER.debug('Applying auto_color ...')
                        display.set_auto_color(controllers)
                    return True

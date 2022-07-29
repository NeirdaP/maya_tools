"""Create From Loops Ui Module."""
from smks_core.logging import LOGGER, SPACE
from qtpy import QtWidgets
from smks_core.utils.python.properties import ctrl_property
from smks_core.utils.maya import maya_qt
from smks_core.utils.maya import selection
from supa.lib.py_tools.qt import combo_boxes
from supa.lib.py_tools.qt import decorators
from supa.lib.py_tools.qt import smart_widgets as sw
from .dialogs import CreateFromComponentsNameInputDialog


class CreateFromComponentsWidget(QtWidgets.QWidget):
    """Create From Loops."""

    # Read/wright properties
    # default value is defined in this class.
    center_selection_seq = ctrl_property('center_selection_seq', [])
    reselect_loop_idx = ctrl_property('reselect_loop_idx', 0)
    ups_selection_seq = ctrl_property('ups_selection_seq', [])
    reselect_up_idx = ctrl_property('reselect_up_idx', 0)
    selected_items = ctrl_property('selected_items')
    base_name = ctrl_property('base_name')

    # Read Only properties

    default_parent_items_state = ctrl_property(
        'default_parent_items_state', True)
    default_orient_items_state = ctrl_property(
        'default_orient_items_state', True)
    default_show_local_axis_state = ctrl_property(
        'default_show_local_axis_state', True)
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

    def __init__(self, *args, **kwargs):
        """Initialize Constructor."""
        super(CreateFromComponentsWidget, self).__init__(*args, **kwargs)
        self._controller = None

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
                    )
                }
            )
        )
        line_edits = []
        for row, (label_str, settings) in enumerate(layout_settings):
            column = 0
            label = QtWidgets.QLabel(label_str)
            grid_layout.addWidget(label, row, column)
            buttons = settings.get('buttons')
            for callback, column in zip(
                    buttons, [_ + column for _ in (1, 2, 3, 5)]):
                icon_name = callback.__name__.split('_')[1]
                button = sw.SmartButton(
                    callback, sw.SmartIcon(icon_name), label=False)
                grid_layout.addWidget(button, row, column)

            for column in (column + 4, column + 6):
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

        check_boxes = []
        for label in ('Parent items', 'Orient items', 'Show local axis'):
            sub_layout = QtWidgets.QHBoxLayout()
            check_box = QtWidgets.QCheckBox()
            check_boxes.append(check_box)
            label = QtWidgets.QLabel(label)
            sub_layout.addWidget(check_box)
            sub_layout.addWidget(label)
            sub_layout.addStretch()
            options_layout.addLayout(sub_layout)
        self.parent_items_cb = check_boxes[0]
        self.orient_items_cb = check_boxes[1]
        self.show_local_axis_cb = check_boxes[2]

        # label = QtWidgets.QLabel('Mirror Plane')
        self.mirror_plane_combo_box = combo_boxes.MirrorPlaneComboBox()
        self.mirror_plane_combo_box.currentIndexChanged.connect(
            self._set_mirror_plane)
        options_layout.addWidget(self.mirror_plane_combo_box)

        # Create Placed Items button ------------------------------------------
        self.generate_items_from_loops_button = sw.SmartButton(
            self._create_from_loops, icon=sw.SmartIcon('loops'))
        # ---------------------------------------------------------------------

        self.layout().addLayout(grid_layout)
        self.layout().addLayout(options_layout)
        self.layout().addWidget(self.generate_items_from_loops_button)
        self.layout().addStretch()

    def set_controller(self, controller):
        self._controller = controller
        # self._initialize()

    @property
    def controller(self):
        return self._controller

    # Local View Properties
    # @property
    # def mirror_plane(self):
    #     return self.mirror_plane_combo_box.get()

    # @property
    # def parent_items(self):
    #     return self.parent_items_cb.isChecked()
    #
    # @property
    # def orient_items(self):
    #     return self.orient_items_cb.isChecked()
    #
    # @property
    # def show_local_axis(self):
    #     return self.show_local_axis_cb.isChecked()

    # Private Methods
    def _set_mirror_plane(self, index):
        self.mirror_plane_index = index
        LOGGER.debug('self.mirror_plane_index: {}'.format(
            self.mirror_plane_index))
        LOGGER.debug('self.mirror_plane: {}'.format(self.mirror_plane))

    def _initialize(self):
        self.parent_items_cb.setChecked(self.default_parent_items_state)
        self.orient_items_cb.setChecked(self.default_orient_items_state)
        self.show_local_axis_cb.setChecked(self.default_show_local_axis_state)
        self.mirror_plane_combo_box.setCurrentIndex(
            self.default_mirror_plane_index)
        self.reselect_loop_idx = 0
        self.reselect_up_idx = 0

        self._update_loops()
        self._update_reselect_loop_line()

        self._update_ups()
        self._update_reselect_up_line()

    # QCheckBox stateChanged callbacks
    def _orient_items(self, state):
        LOGGER.debug('State changed: {}'.format(state))
        self.orient_items = state
        LOGGER.info('self.controller.orient_items: {}'.format(
            self.orient_items))

    def _parent_items(self, state):
        LOGGER.debug('State changed: {}'.format(state))
        self.parent_items = state
        LOGGER.info('self.controller.parent_items: {}'.format(
            self.parent_items))

    def _show_local_axis(self, state):
        LOGGER.debug('State changed: {}'.format(state))
        self.controller.show_local_axis = state
        LOGGER.debug(
            'self.controller.show_local_axis: {}'.format(
                self.show_local_axis))

    # Center Selection
    def _update_loops(self):
        LOGGER.debug(
            'self.loops_selection_line: {}'.format(self.loops_selection_line))
        self.loops_selection_line.setText(
            str(len(self.center_selection_seq)))

    @maya_qt.warn_symmetry
    def _add_loop_selection(self):
        """
        Add a new selection group.

        Which center will be the center of the created items.
        """
        self.center_selection_seq.append(self.selected_items)
        self._update_loops()

    def _update_reselect_loop_line(self):
        self.reselect_loop_line.setText(str(self.reselect_loop_idx + 1))

    def _reselect_loop_selection(self):
        """Reselect each loop selection group from the stored selections."""
        i = self.reselect_loop_idx
        selection.select_items(self.center_selection_seq[i])
        self._update_reselect_loop_line()
        if i < len(self.center_selection_seq) - 1:
            self.reselect_loop_idx += 1
        else:
            self.reselect_loop_idx = 0

    def _remove_last_loop_selection(self):
        """Remove last selection group from the stored selections."""
        del self.center_selection_seq[-1]
        self._update_loops()

    def _reset_loop_selection(self):
        """Reset all previously made selections."""
        self.center_selection_seq = []
        self._update_loops()

    # Up Selection
    def _update_ups(self):
        LOGGER.debug(
            'self.ups_selection_line: {}'.format(self.ups_selection_line))
        self.ups_selection_line.setText(str(len(self.ups_selection_seq)))

    @maya_qt.warn_symmetry
    def _add_up_selection(self):
        """
        Add a new selection group which center will be the up of the
        created items.
        """
        selected_items = selection.get_selected_items()
        LOGGER.debug(selected_items)
        self.ups_selection_seq.append(selected_items)
        self._update_ups()

    def _update_reselect_up_line(self):
        self.reselect_up_line.setText(str(self.reselect_up_idx + 1))

    def _reselect_up_selection(self):
        """Reselect each up selection group from the stored selections."""
        i = self.reselect_up_idx
        selection.select_items(self.ups_selection_seq[i])
        self._update_reselect_up_line()
        if i < len(self.ups_selection_seq) - 1:
            self.reselect_up_idx += 1
        else:
            self.reselect_up_idx = 0

    def _remove_last_up_selection(self):
        """Remove last selection group from the stored selections."""
        selected_items = selection.get_selected_items()
        LOGGER.debug('selected_items: {}'.format(selected_items))
        del self.ups_selection_seq[-1]
        self._update_ups()

    def _reset_up_selection(self):
        """Reset all previously made selections."""
        self.ups_selection_seq = []
        self._update_ups()

    def _check_inputs(self):
        LOGGER.debug('self.transform_type: {}'.format(self.transform_type))
        if not self.transform_type:
            raise RuntimeError("Please specify a transform_type first")

    @decorators.notify_user
    def _create_from_loops(self):
        """Create multiple items at the loop of each provided selection."""
        self.controller.create_from_components()

    def get_base_name(self, prefilled_name):
        """
        Create a NameInputDialog instance to ask user a name input and
        returns it.
        :param prefilled_name: prefilled name to put in the text line
        :type prefilled_name: str, unicode
        :return: name
        :rtype: str, unicode
        """
        name_dialog = CreateFromComponentsNameInputDialog(prefilled_name, self)
        if name_dialog.exec_():
            return name_dialog.textValue()
        raise RuntimeError('Cancelled by user.')

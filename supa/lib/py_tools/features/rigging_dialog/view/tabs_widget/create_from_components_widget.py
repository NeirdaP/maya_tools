"""Create From Loops Ui Module."""
from smks_core.logging import LOGGER, SPACE
from qtpy import QtWidgets
from smks_core.utils.python.properties import ctrl_property
from smks_core.utils.maya import maya_qt
from smks_core.utils.maya import selection
from supa.lib.py_tools.qt import combo_boxes
from supa.lib.py_tools.qt import decorators
from supa.lib.py_tools.qt import smart_widgets as sw


class CreateFromComponentsWidget(QtWidgets.QWidget):
    """Create From Loops."""
    @staticmethod
    def get_button(callback):
        return sw.SmartButton(
            callback,
            sw.SmartIcon(callback.__name__.split('_')[1]),
            label=False)

    # Read/wright properties
    # default value is defined in this class.
    center_selection_seq = ctrl_property('center_selection_seq', [])
    reselect_loop_idx = ctrl_property('reselect_loop_idx', 0)
    ups_selection_seq = ctrl_property('ups_selection_seq', [])
    reselect_up_idx = ctrl_property('reselect_up_idx', 0)
    auto_parent = ctrl_property('auto_parent', True)
    auto_orient = ctrl_property('auto_orient', True)
    show_local_axis = ctrl_property('show_local_axis', True)
    mirror_plane_index = ctrl_property('mirror_plane_index', 0)
    mirror_plane = ctrl_property('mirror_plane', None)

    # Read Only properties
    selected_items = ctrl_property('selected_items')
    base_name = ctrl_property('base_name')
    transform_type = ctrl_property('transform_type')
    shape_type = ctrl_property('shape_type')
    shape_preset = ctrl_property('shape_preset')
    auto_rig = ctrl_property('auto_rig')
    naming_convention = ctrl_property('naming_convention')
    item_type = ctrl_property('item_type')
    # orient = ctrl_property('orient')
    suffix = ctrl_property('suffix')

    def __init__(self, *args, **kwargs):
        """Initialize Constructor."""
        super(CreateFromComponentsWidget, self).__init__(*args, **kwargs)
        self._controller = None

        self.setLayout(QtWidgets.QVBoxLayout())
        # self.layout().setContentsMargins(0, 0, 0, 0)

        self.loops_selection_line = QtWidgets.QLineEdit()
        self.ups_selection_line = QtWidgets.QLineEdit()
        self.reselect_loop_line = QtWidgets.QLineEdit()
        self.reselect_up_line = QtWidgets.QLineEdit()

        grid_layout = QtWidgets.QGridLayout()

        grid_layout.addWidget(QtWidgets.QLabel('Loop'), 0, 0)
        grid_layout.addWidget(self.get_button(self._add_loop_selection),
                              0, 1)
        grid_layout.addWidget(self.loops_selection_line, 0, 2)
        grid_layout.addWidget(self.get_button(self._remove_last_loop_selection),
                              0, 3)
        grid_layout.addWidget(self.get_button(self._reset_loop_selection),
                              0, 4)
        grid_layout.addWidget(self.reselect_loop_line, 0, 5)
        grid_layout.addWidget(self.get_button(self._reselect_loop_selection),
                              0, 6)

        grid_layout.addWidget(self.get_button(self._add_up_selection),
                              1, 1)
        grid_layout.addWidget(self.ups_selection_line, 1, 2)
        grid_layout.addWidget(self.get_button(self._remove_last_up_selection),
                              1, 3)
        grid_layout.addWidget(self.get_button(self._reset_up_selection),
                              1, 4)
        grid_layout.addWidget(self.reselect_up_line, 1, 5)
        grid_layout.addWidget(self.get_button(self._reselect_up_selection),
                              1, 6)
        grid_layout.addWidget(QtWidgets.QLabel('Up'), 1, 0)

        for line_edit in (
                self.loops_selection_line,
                self.ups_selection_line,
                self.reselect_loop_line,
                self.reselect_up_line):
            line_edit.setEnabled(False)

        # layout_settings = (
        #     (
        #         'Loop',
        #         {
        #             'buttons':
        #             (
        #                 self._add_loop_selection,
        #                 self._remove_last_loop_selection,
        #                 self._reset_loop_selection,
        #                 self._reselect_loop_selection,
        #             )
        #         }
        #     ),
        #     (
        #         'Up',
        #         {
        #             'buttons':
        #             (
        #                 self._add_up_selection,
        #                 self._remove_last_up_selection,
        #                 self._reset_up_selection,
        #                 self._reselect_up_selection,
        #             )
        #         }
        #     )
        # )
        # line_edits = []
        # for row, (label_str, settings) in enumerate(layout_settings):
        #     column = 0
        #     label = QtWidgets.QLabel(label_str)
        #     grid_layout.addWidget(label, row, column)
        #     buttons = settings.get('buttons')
        #     for callback, column in zip(
        #             buttons, [_ + column for _ in (1, 2, 3, 5)]):
        #         icon_name = callback.__name__.split('_')[1]
        #         button = sw.SmartButton(
        #             callback, sw.SmartIcon(icon_name), label=False)
        #         grid_layout.addWidget(button, row, column)
        #
        #     for column in (column + 4, column + 6):
        #         line_edit = QtWidgets.QLineEdit()
        #         line_edit.setEnabled(False)
        #         grid_layout.addWidget(line_edit, row, column)
        #         line_edits.append(line_edit)
        #
        # LOGGER.debug(
        #     'line_edits: {}'.format(
        #         ['{}- {}'.format(SPACE, _) for _ in line_edits]))
        #
        # self.loops_selection_line = line_edits[0]
        # self.ups_selection_line = line_edits[2]
        # self.reselect_loop_line = line_edits[1]
        # self.reselect_up_line = line_edits[3]

        # Option check boxes
        options_layout = QtWidgets.QHBoxLayout()

        tooltip = 'Auto Mirror accross plane'
        options_layout.addWidget(QtWidgets.QLabel('Auto Mirror Plane'))
        self.mirror_plane_combo_box = combo_boxes.MirrorPlaneComboBox()
        self.mirror_plane_combo_box.currentIndexChanged.connect(
            self._set_mirror_plane)
        self.mirror_plane_combo_box.setToolTip(tooltip)
        options_layout.addWidget(self.mirror_plane_combo_box)

        # Create Placed Items button ------------------------------------------
        self.generate_items_from_loops_button = sw.SmartButton(
            self._create_from_loops, icon=sw.SmartIcon('loops'))
        # ---------------------------------------------------------------------

        self.layout().addLayout(grid_layout)
        self.layout().addLayout(options_layout)
        self.layout().addWidget(self.generate_items_from_loops_button)
        self.layout().addStretch()

    @property
    def controller(self):
        return self._controller

    # Private Methods
    def _set_mirror_plane(self, index):
        self.mirror_plane_index = index
        LOGGER.debug('self.mirror_plane_index: {}'.format(
            self.mirror_plane_index))
        axis_vec = self.mirror_plane_combo_box.get_axis_vec()
        LOGGER.info('mirror_plane axis_vec: {}'.format(axis_vec))
        self.mirror_plane = axis_vec
        LOGGER.debug('self.mirror_plane: {}'.format(self.mirror_plane))

    def _initialize(self):
        # self.show_local_axis_cb.setChecked(self.show_local_axis)
        self.mirror_plane_combo_box.setCurrentIndex(self.mirror_plane_index)
        self.reselect_loop_idx = 0
        self.reselect_up_idx = 0

        self._update_loops()
        self._update_reselect_loop_line()

        self._update_ups()
        self._update_reselect_up_line()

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

    def set_controller(self, controller):
        self._controller = controller
        self._initialize()
